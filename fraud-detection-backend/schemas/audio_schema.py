from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class AudioAnalysisRequest(BaseModel):
    sender: Optional[str] = Field(None, description="Sender information (phone number, etc.)")
    context: Optional[str] = Field(None, description="Additional context about the audio")

class AudioAnalysisResponse(BaseModel):
    risk_score: int = Field(..., ge=0, le=100, description="Risk score from 0-100")
    risk_level: str = Field(..., description="Risk level: Low, Medium, or High")
    highlighted_indicators: List[str] = Field(..., description="List of suspicious patterns found")
    recommendation: str = Field(..., description="Recommended action for the user")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model confidence score")
    analysis_details: Dict[str, Any] = Field(..., description="Detailed analysis results")
    transcription: Optional[str] = Field(None, description="Transcribed text from audio")
    spoofing_detected: bool = Field(..., description="Whether voice spoofing was detected")
    audio_quality: str = Field(..., description="Audio quality assessment")
    processing_time: float = Field(..., description="Time taken to process the request in seconds")

class AudioTranscriptionRequest(BaseModel):
    language: Optional[str] = Field("en", description="Language code for transcription")

class AudioTranscriptionResponse(BaseModel):
    transcription: str = Field(..., description="Transcribed text from audio")
    confidence: float = Field(..., description="Transcription confidence score")
    language_detected: str = Field(..., description="Detected language")
    processing_time: float = Field(..., description="Time taken to transcribe in seconds")

class AudioAnalysisHistory(BaseModel):
    id: int
    type: str
    sender: Optional[str]
    content: str
    risk_score: float
    risk_level: str
    spoofing_detected: bool
    created_at: datetime

    class Config:
        from_attributes = True
