"""
Patient Simulation MCP Server
Generates synthetic patient cohorts for protocol stress-testing
Uses Modal for serverless execution with Faker/SDV fallback
"""
import os
import json
from typing import Optional, List
from datetime import datetime
import random

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from faker import Faker
import pandas as pd
from pydantic import BaseModel, Field


# Pydantic models
class SyntheticPatient(BaseModel):
    """Synthetic patient record for clinical trial simulation"""
    id: str
    age: int
    sex: str
    comorbidities: List[str] = Field(default_factory=list)
    medications: List[str] = Field(default_factory=list)
    lab_values: dict = Field(default_factory=dict)
    risk_score: float = Field(default=0.0, description="Computed risk score")
    metadata: dict = Field(default_factory=dict)


class CohortConfig(BaseModel):
    """Configuration for synthetic cohort generation"""
    n_patients: int = Field(100, description="Number of patients to generate")
    target_population: str = Field("cardiac", description="Target patient population")
    stress_test_params: dict = Field(default_factory=dict, description="Stress-test parameters")


# Initialize Faker
fake = Faker()

# Common medical conditions and medications
CARDIAC_CONDITIONS = [
    "heart failure",
    "atrial fibrillation",
    "coronary artery disease",
    "hypertension",
    "diabetes mellitus",
    "chronic kidney disease",
    "hyperlipidemia"
]

CARDIAC_MEDICATIONS = [
    "aspirin",
    "atorvastatin",
    "metoprolol",
    "lisinopril",
    "furosemide",
    "warfarin",
    "apixaban",
    "metformin",
    "insulin"
]


def generate_patient_cohort(
    n_patients: int = 100,
    target_population: str = "cardiac",
    stress_test_params: Optional[dict] = None
) -> str:
    """
    Generate synthetic patient cohort
    
    Args:
        n_patients: Number of patients to generate
        target_population: Target population type (cardiac, oncology, etc.)
        stress_test_params: Parameters for stress-testing (e.g., {"warfarin_pct": 0.2})
    
    Returns:
        JSON string of patient cohort
    """
    if stress_test_params is None:
        stress_test_params = {}
    
    patients = []
    
    # Parse stress-test parameters
    warfarin_pct = stress_test_params.get("warfarin_pct", 0.15)
    ckd_pct = stress_test_params.get("ckd_pct", 0.2)
    age_skew = stress_test_params.get("age_skew", None)  # e.g., "young" or "old"
    
    for i in range(n_patients):
        patient_id = f"SIM-{i+1:05d}"
        
        # Age distribution
        if age_skew == "young":
            age = random.randint(45, 60)
        elif age_skew == "old":
            age = random.randint(65, 85)
        else:
            # Normal distribution around typical trial population
            age = int(random.gauss(62, 8))
            age = max(45, min(85, age))
        
        # Sex
        sex = random.choice(["M", "F"])
        
        # Comorbidities (target population specific)
        comorbidities = []
        if target_population == "cardiac":
            # Always have heart failure for cardiac trials
            comorbidities.append("heart failure")
            
            # Add other conditions probabilistically
            if random.random() < 0.6:
                comorbidities.append("hypertension")
            if random.random() < 0.4:
                comorbidities.append("diabetes mellitus")
            if random.random() < 0.3:
                comorbidities.append("hyperlipidemia")
            if random.random() < ckd_pct:
                comorbidities.append("chronic kidney disease")
            if random.random() < 0.2:
                comorbidities.append("atrial fibrillation")
        
        # Medications
        medications = []
        if target_population == "cardiac":
            # Common cardiac meds
            if random.random() < 0.7:
                medications.append("aspirin")
            if random.random() < 0.6:
                medications.append("atorvastatin")
            if random.random() < 0.5:
                medications.append("metoprolol")
            if random.random() < 0.5:
                medications.append("lisinopril")
            
            # Stress-test: warfarin (safety-critical exclusion)
            if random.random() < warfarin_pct:
                medications.append("warfarin")
            else:
                # Alternative anticoagulants
                if random.random() < 0.1:
                    medications.append("apixaban")
            
            # Diabetes meds
            if "diabetes mellitus" in comorbidities:
                if random.random() < 0.6:
                    medications.append("metformin")
                if random.random() < 0.3:
                    medications.append("insulin")
        
        # Lab values
        lab_values = {
            "egfr": round(random.gauss(65, 20), 1),  # kidney function
            "lvef": round(random.gauss(35, 8), 1),   # heart function
            "bnp": round(random.gauss(450, 200), 0),  # heart failure marker
            "creatinine": round(random.gauss(1.2, 0.4), 2)
        }
        
        # Ensure realistic ranges
        lab_values["egfr"] = max(15, min(120, lab_values["egfr"]))
        lab_values["lvef"] = max(15, min(55, lab_values["lvef"]))
        lab_values["bnp"] = max(50, lab_values["bnp"])
        
        # Compute risk score (higher = more contraindications)
        risk_score = 0.0
        if "warfarin" in medications:
            risk_score += 0.5
        if "chronic kidney disease" in comorbidities:
            risk_score += 0.3
        if age > 75:
            risk_score += 0.2
        if lab_values["egfr"] < 30:
            risk_score += 0.4
        
        patient = SyntheticPatient(
            id=patient_id,
            age=age,
            sex=sex,
            comorbidities=comorbidities,
            medications=medications,
            lab_values=lab_values,
            risk_score=risk_score,
            metadata={
                "generated_at": datetime.now().isoformat(),
                "population": target_population,
                "stress_test": stress_test_params
            }
        )
        
        patients.append(patient.model_dump())
    
    # Return as JSON
    cohort_data = {
        "cohort_size": n_patients,
        "generated_at": datetime.now().isoformat(),
        "config": {
            "target_population": target_population,
            "stress_test_params": stress_test_params
        },
        "patients": patients,
        "summary_stats": {
            "age_mean": sum(p["age"] for p in patients) / len(patients),
            "age_range": [min(p["age"] for p in patients), max(p["age"] for p in patients)],
            "warfarin_count": sum(1 for p in patients if "warfarin" in p["medications"]),
            "ckd_count": sum(1 for p in patients if "chronic kidney disease" in p["comorbidities"]),
            "high_risk_count": sum(1 for p in patients if p["risk_score"] > 0.5)
        }
    }
    
    return json.dumps(cohort_data, indent=2)


# MCP Server setup
app = Server("patient-sim-mcp")


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="generate_patient_cohort",
            description="Generate a synthetic patient cohort for clinical trial simulation",
            inputSchema={
                "type": "object",
                "properties": {
                    "n_patients": {
                        "type": "integer",
                        "description": "Number of patients to generate",
                        "default": 100
                    },
                    "target_population": {
                        "type": "string",
                        "description": "Target patient population (cardiac, oncology, etc.)",
                        "default": "cardiac"
                    },
                    "stress_test_params": {
                        "type": "object",
                        "description": "Stress-test parameters (e.g., {'warfarin_pct': 0.2, 'ckd_pct': 0.25})",
                        "default": {}
                    }
                }
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "generate_patient_cohort":
        result = generate_patient_cohort(
            n_patients=arguments.get("n_patients", 100),
            target_population=arguments.get("target_population", "cardiac"),
            stress_test_params=arguments.get("stress_test_params", {})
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
