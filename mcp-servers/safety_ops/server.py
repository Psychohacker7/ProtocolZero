"""
Safety Operations MCP Server
Powered by Blaxel SDK for workflow orchestration and recurring safety scans
"""
import os
import json
from typing import Optional, Dict
from datetime import datetime, timedelta

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from pydantic import BaseModel, Field

# Note: Blaxel SDK integration
# For now, simulating Blaxel functionality
# In production, import: from blaxel import Blaxel, Sandbox

BLAXEL_WORKSPACE = os.getenv("BL_WORKSPACE", "")
BLAXEL_API_KEY = os.getenv("BL_API_KEY", "")

if not BLAXEL_WORKSPACE or not BLAXEL_API_KEY:
    print("WARNING: BL_WORKSPACE or BL_API_KEY not set. Using simulation mode.")


class SafetyScanJob(BaseModel):
    """Safety scan job configuration"""
    job_id: str
    trial_id: str
    interval_days: int
    config: Dict
    created_at: str
    next_run: str
    status: str = "scheduled"


class ScanResult(BaseModel):
    """Safety scan execution result"""
    scan_id: str
    trial_id: str
    executed_at: str
    violations_found: int
    high_risk_patients: int
    summary: str


# In-memory job storage (replace with database in production)
scheduled_jobs: Dict[str, SafetyScanJob] = {}
scan_history: Dict[str, list[ScanResult]] = {}


def schedule_recurring_safety_scan(
    trial_id: str,
    interval_days: int = 7,
    config: Optional[Dict] = None
) -> str:
    """
    Schedule a recurring safety scan using Blaxel sandboxes
    
    Args:
        trial_id: Clinical trial identifier
        interval_days: Interval between scans (default: 7 days)
        config: Scan configuration parameters
    
    Returns:
        JSON string with job details
    """
    if config is None:
        config = {}
    
    job_id = f"JOB-{trial_id}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    # In production, create Blaxel sandbox job:
    # sandbox = Blaxel.create_sandbox(
    #     name=f"safety-scan-{trial_id}",
    #     env_vars={"TRIAL_ID": trial_id, "CONFIG": json.dumps(config)}
    # )
    # job = sandbox.schedule_recurring(interval_days=interval_days)
    
    # For now, simulate
    created_at = datetime.now()
    next_run = created_at + timedelta(days=interval_days)
    
    job = SafetyScanJob(
        job_id=job_id,
        trial_id=trial_id,
        interval_days=interval_days,
        config=config,
        created_at=created_at.isoformat(),
        next_run=next_run.isoformat(),
        status="scheduled"
    )
    
    scheduled_jobs[job_id] = job
    
    result = {
        "success": True,
        "job_id": job_id,
        "trial_id": trial_id,
        "schedule": {
            "interval_days": interval_days,
            "next_run": next_run.isoformat(),
            "created_at": created_at.isoformat()
        },
        "blaxel_sandbox": {
            "enabled": bool(BLAXEL_WORKSPACE and BLAXEL_API_KEY),
            "workspace": BLAXEL_WORKSPACE if BLAXEL_WORKSPACE else "simulation_mode"
        },
        "config": config
    }
    
    return json.dumps(result, indent=2)


def get_last_scan_summary(trial_id: str) -> str:
    """
    Fetch the most recent safety scan results from Blaxel telemetry
    
    Args:
        trial_id: Clinical trial identifier
    
    Returns:
        JSON string with scan summary
    """
    # In production, query Blaxel telemetry:
    # telemetry = Blaxel.get_telemetry(trial_id=trial_id, limit=1)
    # result = telemetry.latest_scan
    
    # For now, simulate or return mock data
    if trial_id in scan_history and scan_history[trial_id]:
        latest_scan = scan_history[trial_id][-1]
        result = {
            "success": True,
            "trial_id": trial_id,
            "latest_scan": latest_scan.model_dump()
        }
    else:
        # Mock result
        result = {
            "success": True,
            "trial_id": trial_id,
            "latest_scan": {
                "scan_id": f"SCAN-{trial_id}-MOCK",
                "executed_at": datetime.now().isoformat(),
                "violations_found": 0,
                "high_risk_patients": 0,
                "summary": "No previous scans found. This is a simulated response."
            },
            "note": "Simulated response - no actual scan history available"
        }
    
    return json.dumps(result, indent=2)


def trigger_manual_scan(trial_id: str, config: Optional[Dict] = None) -> str:
    """
    Immediately execute a safety scan in a Blaxel sandbox
    
    Args:
        trial_id: Clinical trial identifier
        config: Scan configuration
    
    Returns:
        JSON string with scan execution result
    """
    if config is None:
        config = {}
    
    scan_id = f"SCAN-{trial_id}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    # In production, execute in Blaxel sandbox:
    # sandbox = Blaxel.create_sandbox(name=f"manual-scan-{scan_id}")
    # result = sandbox.run_safety_analysis(trial_id=trial_id, config=config)
    
    # For now, simulate execution
    scan_result = ScanResult(
        scan_id=scan_id,
        trial_id=trial_id,
        executed_at=datetime.now().isoformat(),
        violations_found=0,  # Would be computed by actual scan
        high_risk_patients=0,
        summary="Manual scan triggered successfully (simulated)"
    )
    
    # Store in history
    if trial_id not in scan_history:
        scan_history[trial_id] = []
    scan_history[trial_id].append(scan_result)
    
    result = {
        "success": True,
        "scan_id": scan_id,
        "trial_id": trial_id,
        "executed_at": scan_result.executed_at,
        "status": "completed",
        "blaxel_sandbox": {
            "enabled": bool(BLAXEL_WORKSPACE and BLAXEL_API_KEY),
            "telemetry_available": True
        }
    }
    
    return json.dumps(result, indent=2)


# MCP Server setup
app = Server("safety-ops-mcp")


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="schedule_recurring_safety_scan",
            description="Schedule a recurring safety scan job using Blaxel sandboxes",
            inputSchema={
                "type": "object",
                "properties": {
                    "trial_id": {
                        "type": "string",
                        "description": "Clinical trial identifier"
                    },
                    "interval_days": {
                        "type": "integer",
                        "description": "Days between scans (default: 7)",
                        "default": 7
                    },
                    "config": {
                        "type": "object",
                        "description": "Scan configuration parameters",
                        "default": {}
                    }
                },
                "required": ["trial_id"]
            }
        ),
        Tool(
            name="get_last_scan_summary",
            description="Fetch the most recent safety scan results from Blaxel telemetry",
            inputSchema={
                "type": "object",
                "properties": {
                    "trial_id": {
                        "type": "string",
                        "description": "Clinical trial identifier"
                    }
                },
                "required": ["trial_id"]
            }
        ),
        Tool(
            name="trigger_manual_scan",
            description="Immediately execute a safety scan in a Blaxel sandbox",
            inputSchema={
                "type": "object",
                "properties": {
                    "trial_id": {
                        "type": "string",
                        "description": "Clinical trial identifier"
                    },
                    "config": {
                        "type": "object",
                        "description": "Scan configuration",
                        "default": {}
                    }
                },
                "required": ["trial_id"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "schedule_recurring_safety_scan":
        result = schedule_recurring_safety_scan(
            trial_id=arguments["trial_id"],
            interval_days=arguments.get("interval_days", 7),
            config=arguments.get("config", {})
        )
        return [TextContent(type="text", text=result)]
    
    elif name == "get_last_scan_summary":
        result = get_last_scan_summary(arguments["trial_id"])
        return [TextContent(type="text", text=result)]
    
    elif name == "trigger_manual_scan":
        result = trigger_manual_scan(
            trial_id=arguments["trial_id"],
            config=arguments.get("config", {})
        )
        return [TextContent(type="text", text=result)]
    
    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
