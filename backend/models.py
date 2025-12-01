"""
Pydantic models for Protocol: Zero
"""
from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class WorkflowStep(str, Enum):
    """Workflow step enumeration"""
    IDLE = "idle"
    PARSING = "parsing"
    SIMULATION = "simulation"
    ANALYSIS = "analysis"
    AMENDMENT = "amendment"
    SCHEDULING = "scheduling"
    COMPLETE = "complete"
    ERROR = "error"


class ClinicalCriteria(BaseModel):
    """Structured clinical trial eligibility criteria"""
    age_min: Optional[int] = None
    age_max: Optional[int] = None
    required_conditions: List[str] = Field(default_factory=list)
    excluded_conditions: List[str] = Field(default_factory=list)
    required_medications: List[str] = Field(default_factory=list)
    excluded_medications: List[str] = Field(default_factory=list)
    additional_criteria: Dict[str, Any] = Field(default_factory=dict)


class SyntheticPatient(BaseModel):
    """Synthetic patient record"""
    id: str
    age: int
    sex: str
    comorbidities: List[str] = Field(default_factory=list)
    medications: List[str] = Field(default_factory=list)
    lab_values: Dict[str, float] = Field(default_factory=dict)
    risk_score: float = 0.0
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SafetyViolation(BaseModel):
    """Safety or eligibility violation"""
    patient_id: str
    rule: str
    severity: str = "high"  # high, medium, low
    description: str
    violated_criteria: Optional[str] = None


class AmendmentDraft(BaseModel):
    """Protocol amendment document"""
    title: str
    sections: Dict[str, str]
    recommended_changes: List[str]
    generated_at: str


class WorkflowState(BaseModel):
    """Current state of the workflow"""
    current_step: WorkflowStep
    artifacts: Dict[str, Any] = Field(default_factory=dict)
    status: str = "idle"
    error: Optional[str] = None
