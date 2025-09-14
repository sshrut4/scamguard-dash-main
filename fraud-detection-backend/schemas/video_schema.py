from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class VideoAnalysisRequest(BaseModel):
    sender: Optional[str] = Field(None, description="Sender information")
    context: Optional[str] = Field(None, description="Additional context about the video")

class VideoAnalysisResponse(BaseModel):
    risk_score: int = Field(..., ge=0, le=100, description="Risk score from 0-100")
    risk_level: str = Field(..., description="Risk level: Low, Medium, or High")
    highlighted_indicators: List[str] = Field(..., description="List of suspicious patterns found")
    recommendation: str = Field(..., description="Recommended action for the user")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model confidence score")
    analysis_details: Dict[str, Any] = Field(..., description="Detailed analysis results")
    deepfake_detected: bool = Field(..., description="Whether deepfake manipulation was detected")
    manipulation_indicators: List[str] = Field(..., description="Specific manipulation indicators found")
    face_analysis: Dict[str, Any] = Field(..., description="Facial analysis results")
    processing_time: float = Field(..., description="Time taken to process the request in seconds")

class VideoFrameAnalysisRequest(BaseModel):
    frame_timestamps: List[float] = Field(..., description="Timestamps of frames to analyze")
    analysis_type: str = Field("deepfake", description="Type of analysis: deepfake, lip_sync, blink_pattern")

class VideoFrameAnalysisResponse(BaseModel):
    frame_results: List[Dict[str, Any]] = Field(..., description="Analysis results for each frame")
    overall_risk_score: int = Field(..., ge=0, le=100, description="Overall risk score across frames")
    suspicious_frames: List[int] = Field(..., description="Indices of suspicious frames")
    processing_time: float = Field(..., description="Time taken to process the request in seconds")

class VideoAnalysisHistory(BaseModel):
    id: int
    type: str
    sender: Optional[str]
    content: str
    risk_score: float
    risk_level: str
    deepfake_detected: bool
    created_at: datetime

    class Config:
        from_attributes = True
