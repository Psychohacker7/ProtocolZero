"""
Tests for Patient Simulation MCP Server
"""
import pytest
import json
from pathlib import Path
import sys

# Add the patient_sim server directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "mcp-servers" / "patient_sim"))

from server import generate_patient_cohort


def test_generate_cohort_basic():
    """Test basic cohort generation"""
    result = generate_patient_cohort(n_patients=10, target_population="cardiac")
    cohort = json.loads(result)
    
    assert "patients" in cohort
    assert len(cohort["patients"]) == 10
    assert "summary_stats" in cohort
    

def test_cohort_stress_test_warfarin():
    """Test warfarin stress-test parameter"""
    result = generate_patient_cohort(
        n_patients=100,
        target_population="cardiac",
        stress_test_params={"warfarin_pct": 0.5}  # 50%
    )
    cohort = json.loads(result)
    
    warfarin_count = cohort["summary_stats"]["warfarin_count"]
    
    # Should be approximately 50% (allow some variance)
    assert 40 <= warfarin_count <= 60


def test_patient_structure():
    """Test that generated patients have required fields"""
    result = generate_patient_cohort(n_patients=1, target_population="cardiac")
    cohort = json.loads(result)
    patient = cohort["patients"][0]
    
    assert "id" in patient
    assert "age" in patient
    assert "sex" in patient
    assert "medications" in patient
    assert "comorbidities" in patient
    assert "lab_values" in patient
    assert "risk_score" in patient


def test_cardiac_population():
    """Test cardiac-specific characteristics"""
    result = generate_patient_cohort(n_patients=10, target_population="cardiac")
    cohort = json.loads(result)
    
    # All cardiac patients should have heart failure
    for patient in cohort["patients"]:
        assert "heart failure" in patient["comorbidities"]
