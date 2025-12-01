"""
Protocol: Zero Agent - Core Orchestration Logic
Coordinates the 5-step workflow across all MCP servers
"""
import json
import asyncio
from typing import Optional, Dict, Any, Generator
from pathlib import Path
from datetime import datetime

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from models import WorkflowState, WorkflowStep, SafetyViolation


class ProtocolZeroAgent:
    """
    Main agent orchestrating the 5-step clinical trial safety workflow
    """
    
    def __init__(self):
        self.protocol_rag_session: Optional[ClientSession] = None
        self.patient_sim_session: Optional[ClientSession] = None
        self.safety_ops_session: Optional[ClientSession] = None
        
        self.state = WorkflowState(
            current_step=WorkflowStep.IDLE,
            artifacts={},
            status="initialized"
        )
    
    async def connect_mcp_servers(self):
        """Initialize connections to all three MCP servers"""
        # Protocol RAG server
        protocol_rag_params = StdioServerParameters(
            command="python",
            args=["mcp-servers/protocol_rag/server.py"]
        )
        
        # Patient Sim server
        patient_sim_params = StdioServerParameters(
            command="python",
            args=["mcp-servers/patient_sim/server.py"]
        )
        
        # Safety Ops server
        safety_ops_params = StdioServerParameters(
            command="python",
            args=["mcp-servers/safety_ops/server.py"]
        )
        
        # Connect to servers
        self.protocol_rag_session = await stdio_client(protocol_rag_params).__aenter__()
        self.patient_sim_session = await stdio_client(patient_sim_params).__aenter__()
        self.safety_ops_session = await stdio_client(safety_ops_params).__aenter__()
    
    async def disconnect_mcp_servers(self):
        """Close all MCP server connections"""
        if self.protocol_rag_session:
            await self.protocol_rag_session.__aexit__(None, None, None)
        if self.patient_sim_session:
            await self.patient_sim_session.__aexit__(None, None, None)
        if self.safety_ops_session:
            await self.safety_ops_session.__aexit__(None, None, None)
    
    async def execute_workflow(
        self,
        protocol_path: str,
        config: Optional[Dict[str, Any]] = None
    ) -> Generator[Dict[str, Any], None, None]:
        """
        Execute the complete 5-step workflow
        
        Yields progress updates for real-time streaming in Gradio UI
        """
        if config is None:
            config = {
                "n_patients": 1000,
                "stress_test_params": {"warfarin_pct": 0.2, "ckd_pct": 0.2},
                "schedule_scans": True,
                "trial_id": "CARDIAC-001"
            }
        
        try:
            # Connect to MCP servers
            yield {"step": "init", "status": "connecting", "message": "Connecting to MCP servers..."}
            await self.connect_mcp_servers()
            yield {"step": "init", "status": "connected", "message": "All MCP servers connected"}
            
            # Step 1: Parse Protocol
            yield {"step": 1, "status": "running", "message": "Parsing protocol and extracting criteria..."}
            criteria = await self.step_1_parse_protocol(protocol_path)
            self.state.artifacts["criteria"] = criteria
            yield {
                "step": 1,
                "status": "complete",
                "message": f"Extracted {len(criteria.get('excluded_medications', []))} exclusion criteria",
                "artifact": criteria
            }
            
            # Step 2: Generate Cohort
            yield {"step": 2, "status": "running", "message": f"Generating {config['n_patients']} synthetic patients..."}
            cohort = await self.step_2_generate_cohort(
                n_patients=config["n_patients"],
                stress_test_params=config["stress_test_params"]
            )
            self.state.artifacts["cohort"] = cohort
            patients = cohort.get("patients", [])
            yield {
                "step": 2,
                "status": "complete",
                "message": f"Generated {len(patients)} patients (warfarin: {cohort['summary_stats']['warfarin_count']})",
                "artifact": cohort["summary_stats"]
            }
            
            # Step 3: Safety Analysis
            yield {"step": 3, "status": "running", "message": "Analyzing patient cohort for safety violations..."}
            violations = await self.step_3_safety_analysis(patients, criteria)
            self.state.artifacts["violations"] = violations
            yield {
                "step": 3,
                "status": "complete",
                "message": f"Found {len(violations)} violations in {len(set(v['patient_id'] for v in violations))} patients",
                "artifact": {"total_violations": len(violations), "unique_patients": len(set(v["patient_id"] for v in violations))}
            }
            
            # Step 4: Draft Amendment
            yield {"step": 4, "status": "running", "message": "Generating protocol amendment document..."}
            amendment = await self.step_4_draft_amendment(violations, criteria, config)
            self.state.artifacts["amendment"] = amendment
            yield {
                "step": 4,
                "status": "complete",
                "message": "Amendment draft generated",
                "artifact": {"preview": amendment[:200] + "..."}
            }
            
            # Step 5: Schedule Scans
            if config.get("schedule_scans", False):
                yield {"step": 5, "status": "running", "message": "Scheduling recurring safety scans..."}
                schedule = await self.step_5_schedule_scan(config["trial_id"])
                self.state.artifacts["schedule"] = schedule
                yield {
                    "step": 5,
                    "status": "complete",
                    "message": f"Scheduled weekly scans (Job ID: {schedule.get('job_id', 'N/A')})",
                    "artifact": schedule
                }
            else:
                yield {"step": 5, "status": "skipped", "message": "Recurring scans not requested"}
            
            # Final summary
            yield {
                "step": "complete",
                "status": "success",
                "message": "Workflow completed successfully",
                "summary": {
                    "patients_analyzed": len(patients),
                    "violations_found": len(violations),
                    "amendment_generated": True,
                    "scans_scheduled": config.get("schedule_scans", False)
                }
            }
        
        except Exception as e:
            yield {
                "step": "error",
                "status": "failed",
                "message": f"Workflow failed: {str(e)}",
                "error": str(e)
            }
        
        finally:
            await self.disconnect_mcp_servers()
    
    async def step_1_parse_protocol(self, protocol_path: str) -> Dict:
        """Step 1: Parse protocol using Protocol RAG MCP server"""
        result = await self.protocol_rag_session.call_tool(
            "extract_criteria_from_protocol",
            arguments={"protocol_path": protocol_path}
        )
        return json.loads(result.content[0].text)
    
    async def step_2_generate_cohort(self, n_patients: int, stress_test_params: Dict) -> Dict:
        """Step 2: Generate synthetic cohort using Patient Sim MCP server"""
        result = await self.patient_sim_session.call_tool(
            "generate_patient_cohort",
            arguments={
                "n_patients": n_patients,
                "target_population": "cardiac",
                "stress_test_params": stress_test_params
            }
        )
        return json.loads(result.content[0].text)
    
    async def step_3_safety_analysis(self, patients: list, criteria: Dict) -> list:
        """Step 3: Check each patient against criteria"""
        violations = []
        
        for patient in patients:
            result = await self.protocol_rag_session.call_tool(
                "check_patient_against_criteria",
                arguments={
                    "patient_json": json.dumps(patient),
                    "criteria_json": json.dumps(criteria)
                }
            )
            
            check_result = json.loads(result.content[0].text)
            if not check_result["passed"]:
                violations.append(check_result)
        
        return violations
    
    async def step_4_draft_amendment(self, violations: list, criteria: Dict, config: Dict) -> str:
        """Step 4: Generate amendment using Protocol RAG MCP server"""
        findings_summary = f"""
        Safety Analysis Results:
        - Total violations: {len(violations)}
        - Unique patients affected: {len(set(v['patient_id'] for v in violations))}
        - Common violations: {', '.join(set(v['violations'][0] for v in violations if v['violations']))}
        
        Trial: {config.get('trial_id', 'Unknown')}
        Cohort size analyzed: {config.get('n_patients', 0)}
        """
        
        protocol_info = f"""
        Protocol: {config.get('trial_id', 'Unknown')}
        Eligibility Criteria: {json.dumps(criteria, indent=2)}
        """
        
        result = await self.protocol_rag_session.call_tool(
            "generate_amendment_draft",
            arguments={
                "findings": findings_summary,
                "protocol_info": protocol_info
            }
        )
        
        return result.content[0].text
    
    async def step_5_schedule_scan(self, trial_id: str) -> Dict:
        """Step 5: Schedule recurring scans using Safety Ops MCP server"""
        result = await self.safety_ops_session.call_tool(
            "schedule_recurring_safety_scan",
            arguments={
                "trial_id": trial_id,
                "interval_days": 7,
                "config": {"auto_notify": True}
            }
        )
        
        return json.loads(result.content[0].text)
