from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class FraudReportSubmission(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    scam_type: str
    description: str
    evidence_path: Optional[str] = None
    date: Optional[str] = None
    location: Optional[str] = None
    amount_lost: Optional[float] = None
    fraudster_contact: Optional[str] = None

class FraudReportResponse(BaseModel):
    message: str
    case_id: str
    pdf_report: str
    docx_report: str
    ai_risk_score: int

class FraudReportMetadata(BaseModel):
    case_id: str
    name: Optional[str]
    email: Optional[str]
    scam_type: str
    description: str
    evidence_path: Optional[str]
    date_reported: str
    ai_risk_score: int
    status: str = "submitted"
    created_at: datetime = Field(default_factory=datetime.now)
    location: Optional[str] = None
    amount_lost: Optional[float] = None
    fraudster_contact: Optional[str] = None

class ErrorResponse(BaseModel):
    error: str
    message: str
