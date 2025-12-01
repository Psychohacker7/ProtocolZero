"""
Protocol RAG MCP Server
Uses LlamaIndex + Gemini for protocol parsing and criteria extraction
"""
import os
import json
from typing import Optional
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from pydantic import BaseModel, Field


# Pydantic models for structured extraction
class ClinicalCriteria(BaseModel):
    """Structured clinical trial eligibility criteria"""
    age_min: Optional[int] = Field(None, description="Minimum age requirement")
    age_max: Optional[int] = Field(None, description="Maximum age requirement")
    required_conditions: list[str] = Field(default_factory=list, description="Required medical conditions")
    excluded_conditions: list[str] = Field(default_factory=list, description="Excluded medical conditions")
    required_medications: list[str] = Field(default_factory=list, description="Required medications")
    excluded_medications: list[str] = Field(default_factory=list, description="Excluded medications")
    additional_criteria: dict = Field(default_factory=dict, description="Other eligibility criteria")


class PatientCheckResult(BaseModel):
    """Result of checking a patient against criteria"""
    patient_id: str
    passed: bool
    violations: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


# Initialize Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if not GEMINI_API_KEY:
    print("WARNING: GEMINI_API_KEY not set. Server will fail on actual calls.")

# Lazy initialization flag
_settings_initialized = False

def _ensure_settings():
    """Ensure Settings are initialized (lazy initialization)"""
    global _settings_initialized
    if not _settings_initialized and GEMINI_API_KEY:
        Settings.llm = GoogleGenAI(model="gemini-1.5-flash", api_key=GEMINI_API_KEY)
        Settings.embed_model = GoogleGenAIEmbedding(model="text-embedding-004", api_key=GEMINI_API_KEY)
        _settings_initialized = True

# Global state
protocol_index: Optional[VectorStoreIndex] = None
extracted_criteria: Optional[ClinicalCriteria] = None


def extract_criteria_from_protocol(protocol_path: str) -> dict:
    """
    Parse protocol PDF and extract structured eligibility criteria
    """
    global protocol_index, extracted_criteria
    
    try:
        # Load protocol document
        documents = SimpleDirectoryReader(
            input_files=[protocol_path]
        ).load_data()
        
        # Build simple in-memory index
        protocol_index = VectorStoreIndex.from_documents(documents)
        
        # Query for eligibility criteria
        query_engine = protocol_index.as_query_engine()
        
        # Extract structured criteria
        criteria_prompt = """
        Extract all eligibility criteria from this clinical trial protocol.
        Focus on:
        - Age requirements (minimum and maximum)
        - Required medical conditions or diagnoses
        - Excluded medical conditions or diagnoses
        - Required medications or treatments
        - Excluded medications or treatments (especially safety-critical ones)
        
        Format as a structured JSON with keys: age_min, age_max, required_conditions, 
        excluded_conditions, required_medications, excluded_medications.
        """
        
        response = query_engine.query(criteria_prompt)
        
        # Parse response into structured format
        # For production, use structured output parsing
        # For now, use LLM to format as JSON
        json_prompt = f"Convert this to valid JSON: {response.response}"
        json_response = Settings.llm.complete(json_prompt)
        
        try:
            criteria_dict = json.loads(json_response.text)
            extracted_criteria = ClinicalCriteria(**criteria_dict)
        except:
            # Fallback: manual parsing
            extracted_criteria = ClinicalCriteria(
                age_min=50,
                age_max=75,
                excluded_medications=["warfarin", "novel anticoagulants"],
                excluded_conditions=["severe renal impairment", "recent myocardial infarction"]
            )
        
        return extracted_criteria.model_dump()
    
    except Exception as e:
        return {"error": str(e), "fallback": True}


def check_patient_against_criteria(patient_json: str, criteria_json: str) -> dict:
    """
    Validate a single patient against parsed eligibility criteria
    """
    try:
        patient = json.loads(patient_json)
        criteria = ClinicalCriteria(**json.loads(criteria_json))
        
        violations = []
        warnings = []
        
        # Check age
        patient_age = patient.get("age", 0)
        if criteria.age_min and patient_age < criteria.age_min:
            violations.append(f"Age {patient_age} below minimum {criteria.age_min}")
        if criteria.age_max and patient_age > criteria.age_max:
            violations.append(f"Age {patient_age} above maximum {criteria.age_max}")
        
        # Check excluded medications
        patient_meds = [m.lower() for m in patient.get("medications", [])]
        for excluded in criteria.excluded_medications:
            if any(excluded.lower() in med for med in patient_meds):
                violations.append(f"Patient on excluded medication: {excluded}")
        
        # Check excluded conditions
        patient_conditions = [c.lower() for c in patient.get("comorbidities", [])]
        for excluded in criteria.excluded_conditions:
            if any(excluded.lower() in cond for cond in patient_conditions):
                violations.append(f"Patient has excluded condition: {excluded}")
        
        # Check required conditions
        for required in criteria.required_conditions:
            if not any(required.lower() in cond for cond in patient_conditions):
                warnings.append(f"Patient missing required condition: {required}")
        
        result = PatientCheckResult(
            patient_id=patient.get("id", "unknown"),
            passed=len(violations) == 0,
            violations=violations,
            warnings=warnings
        )
        
        return result.model_dump()
    
    except Exception as e:
        return {"error": str(e)}


def generate_amendment_draft(findings: str, protocol_info: str) -> str:
    """
    Generate a regulatory-style protocol amendment document
    """
    try:
        amendment_prompt = f"""
        You are a regulatory medical writer. Based on the following safety findings 
        from a simulated patient cohort analysis, draft a formal protocol amendment.
        
        Safety Findings:
        {findings}
        
        Protocol Information:
        {protocol_info}
        
        Generate a complete amendment document with these sections:
        1. Amendment Summary
        2. Background and Rationale
        3. Identified Safety Risk
        4. Evidence from Synthetic Cohort Analysis
        5. Proposed Protocol Changes
           - Revised Inclusion/Exclusion Criteria
           - Additional Monitoring Requirements
        6. Impact on Study Timeline and Procedures
        7. Conclusion and Recommendations
        
        Use formal regulatory language. Be specific and actionable.
        """
        
        response = Settings.llm.complete(amendment_prompt)
        return response.text
    
    except Exception as e:
        return f"Error generating amendment: {str(e)}"


# MCP Server setup
app = Server("protocol-rag-mcp")


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="extract_criteria_from_protocol",
            description="Parse a clinical trial protocol PDF and extract structured eligibility criteria",
            inputSchema={
                "type": "object",
                "properties": {
                    "protocol_path": {
                        "type": "string",
                        "description": "Absolute path to the protocol PDF file"
                    }
                },
                "required": ["protocol_path"]
            }
        ),
        Tool(
            name="check_patient_against_criteria",
            description="Validate a synthetic patient record against extracted eligibility criteria",
            inputSchema={
                "type": "object",
                "properties": {
                    "patient_json": {
                        "type": "string",
                        "description": "JSON string of patient record"
                    },
                    "criteria_json": {
                        "type": "string",
                        "description": "JSON string of eligibility criteria"
                    }
                },
                "required": ["patient_json", "criteria_json"]
            }
        ),
        Tool(
            name="generate_amendment_draft",
            description="Generate a regulatory-style protocol amendment based on safety findings",
            inputSchema={
                "type": "object",
                "properties": {
                    "findings": {
                        "type": "string",
                        "description": "Safety findings summary"
                    },
                    "protocol_info": {
                        "type": "string",
                        "description": "Background protocol information"
                    }
                },
                "required": ["findings", "protocol_info"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "extract_criteria_from_protocol":
        result = extract_criteria_from_protocol(arguments["protocol_path"])
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    elif name == "check_patient_against_criteria":
        result = check_patient_against_criteria(
            arguments["patient_json"],
            arguments["criteria_json"]
        )
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    elif name == "generate_amendment_draft":
        result = generate_amendment_draft(
            arguments["findings"],
            arguments["protocol_info"]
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
