from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field

class ClaimCreate(BaseModel):
    claimant_name: str = Field(min_length=2, max_length=120)
    claimant_email: str = Field(min_length=5, max_length=200)
    vehicle_make: str = Field(min_length=1, max_length=80)
    vehicle_model: str = Field(min_length=1, max_length=80)
    vehicle_year: int = Field(ge=1980, le=2035)
    registration_number: str = Field(min_length=3, max_length=30)
    incident_date: str
    incident_location: str
    incident_description: str = Field(min_length=10, max_length=3000)
    policy_number: str = Field(min_length=3, max_length=80)
    image_paths: list[str] = []

class HumanDecision(BaseModel):
    decision: str
    reviewer: str = "Demo Adjuster"
    notes: str = ""

class ClaimOut(BaseModel):
    id: str
    status: str
    created_at: str
    claim: dict[str, Any]
    assessment: Optional[dict[str, Any]] = None
    human_review: Optional[dict[str, Any]] = None
