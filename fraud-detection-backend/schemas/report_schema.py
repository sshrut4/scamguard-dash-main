from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ManualReportRequest(BaseModel):
    user_input: str = Field(..., description="User's description of the incident", min_length=10, max_length=5000)
    channel: str = Field(..., description="Communication channel: text, audio, video, email, phone")
    sender_info: Optional[str] = Field(None, description="Information about the sender")
    incident_type: Optional[str] = Field(None, description="Type of incident: phishing, voice_spoofing, deepfake, etc.")
    severity: str = Field("Medium", description="Severity level: Low, Medium, High, Critical")
    file_path: Optional[str] = Field(None, description="Path to uploaded file if any")

class ManualReportResponse(BaseModel):
    report_id: int = Field(..., description="Unique report identifier")
    status: str = Field(..., description="Report status: pending, reviewed, resolved, dismissed")
    message: str = Field(..., description="Confirmation message")
    created_at: datetime = Field(..., description="Report creation timestamp")

class ReportHistoryResponse(BaseModel):
    reports: List[Dict[str, Any]] = Field(..., description="List of user's reports")
    total_count: int = Field(..., description="Total number of reports")
    pending_count: int = Field(..., description="Number of pending reports")
    resolved_count: int = Field(..., description="Number of resolved reports")

class ReportDetails(BaseModel):
    id: int
    user_input: str
    channel: str
    sender_info: Optional[str]
    incident_type: Optional[str]
    severity: str
    status: str
    admin_notes: Optional[str]
    is_resolved: bool
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class ReportUpdateRequest(BaseModel):
    status: Optional[str] = Field(None, description="New status for the report")
    admin_notes: Optional[str] = Field(None, description="Admin notes about the report")
    is_resolved: Optional[bool] = Field(None, description="Whether the report is resolved")

class ReportStatsResponse(BaseModel):
    total_reports: int = Field(..., description="Total number of reports")
    reports_by_channel: Dict[str, int] = Field(..., description="Reports grouped by channel")
    reports_by_severity: Dict[str, int] = Field(..., description="Reports grouped by severity")
    reports_by_status: Dict[str, int] = Field(..., description="Reports grouped by status")
    recent_reports: List[ReportDetails] = Field(..., description="Most recent reports")
