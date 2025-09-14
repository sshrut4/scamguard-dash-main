from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class TextAnalysisRequest(BaseModel):
    text: str = Field(..., description="Text content to analyze", min_length=1, max_length=10000)
    sender: Optional[str] = Field(None, description="Sender information (email, phone, etc.)")
    context: Optional[str] = Field(None, description="Additional context about the message")

class TextAnalysisResponse(BaseModel):
    risk_score: int = Field(..., ge=0, le=100, description="Risk score from 0-100")
    risk_level: str = Field(..., description="Risk level: Low, Medium, or High")
    highlighted_indicators: List[str] = Field(..., description="List of suspicious keywords/phrases found")
    recommendation: str = Field(..., description="Recommended action for the user")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model confidence score")
    analysis_details: Dict[str, Any] = Field(..., description="Detailed analysis results")
    processing_time: float = Field(..., description="Time taken to process the request in seconds")

class KeywordListResponse(BaseModel):
    keywords: List[str] = Field(..., description="List of scam-related keywords")
    categories: Dict[str, List[str]] = Field(..., description="Keywords grouped by category")
    total_count: int = Field(..., description="Total number of keywords")

class TextAnalysisHistory(BaseModel):
    id: int
    type: str
    sender: Optional[str]
    content: str
    risk_score: float
    risk_level: str
    created_at: datetime

    class Config:
        from_attributes = True
