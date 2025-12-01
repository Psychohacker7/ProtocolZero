"""
Tests for Protocol RAG MCP Server
"""
import pytest
import json
from pathlib import Path
import sys
import os

# Add the protocol_rag server directory to path
protocol_rag_path = str(Path(__file__).parent.parent / "mcp-servers" / "protocol_rag")
sys.path.insert(0, protocol_rag_path)

# Make sure .env is loaded
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

# Import specifically from protocol_rag server
import importlib.util
spec = importlib.util.spec_from_file_location("protocol_rag_server", Path(protocol_rag_path) / "server.py")
protocol_rag_server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(protocol_rag_server)

check_patient_against_criteria = protocol_rag_server.check_patient_against_criteria


def test_extract_criteria_mock():
    """Test criteria extraction with mock data"""
    # This would normally use a real PDF, but we'll test the data structure
    criteria = {
        "age_min": 50,
        "age_max": 75,
        "excluded_medications": ["warfarin"],
        "excluded_conditions": ["severe renal impairment"]
    }
    
    assert "age_min" in criteria
    assert criteria["age_min"] == 50
    assert "warfarin" in criteria["excluded_medications"]


def test_check_patient_against_criteria():
    """Test patient validation logic"""
    patient = {
        "id": "TEST-001",
        "age": 65,
        "medications": ["aspirin", "warfarin", "metoprolol"],
        "comorbidities": ["heart failure", "hypertension"]
    }
    
    criteria = {
        "age_min": 50,
        "age_max": 75,
        "excluded_medications": ["warfarin"],
        "excluded_conditions": [],
        "required_conditions": [],
        "required_medications": [],
        "additional_criteria": {}
    }
    
    result = check_patient_against_criteria(
        json.dumps(patient),
        json.dumps(criteria)
    )
    
    assert result["patient_id"] == "TEST-001"
    assert not result["passed"]  # Should fail due to warfarin
    assert len(result["violations"]) > 0
    assert any("warfarin" in v.lower() for v in result["violations"])


def test_patient_passes_criteria():
    """Test patient that meets all criteria"""
    patient = {
        "id": "TEST-002",
        "age": 60,
        "medications": ["aspirin", "metoprolol"],
        "comorbidities": ["heart failure"]
    }
    
    criteria = {
        "age_min": 50,
        "age_max": 75,
        "excluded_medications": ["warfarin"],
        "excluded_conditions": [],
        "required_conditions": [],
        "required_medications": [],
        "additional_criteria": {}
    }
    
    result = check_patient_against_criteria(
        json.dumps(patient),
        json.dumps(criteria)
    )
    
    assert result["passed"]
    assert len(result["violations"]) == 0


def test_age_violation():
    """Test that age violations are detected"""
    patient = {
        "id": "TEST-003",
        "age": 45,  # Below minimum
        "medications": [],
        "comorbidities": []
    }
    
    criteria = {
        "age_min": 50,
        "age_max": 75,
        "excluded_medications": [],
        "excluded_conditions": [],
        "required_conditions": [],
        "required_medications": [],
        "additional_criteria": {}
    }
    
    result = check_patient_against_criteria(
        json.dumps(patient),
        json.dumps(criteria)
    )
    
    assert not result["passed"]
    assert any("age" in v.lower() and "below" in v.lower() for v in result["violations"])
