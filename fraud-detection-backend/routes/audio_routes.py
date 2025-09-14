from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from models.base import get_db
from models.scam_attempts import ScamAttempt
from schemas.audio_schema import (
    AudioAnalysisRequest,
    AudioAnalysisResponse,
    AudioTranscriptionRequest,
    AudioTranscriptionResponse,
    AudioAnalysisHistory
)
from services.audio_service import AudioAnalysisService
from utils.file_handler import save_uploaded_file, validate_file_type, get_supported_formats
from typing import List, Optional

router = APIRouter()

# Initialize audio analysis service
audio_service = AudioAnalysisService()

@router.post("/analyze", response_model=AudioAnalysisResponse)
async def analyze_audio(
    file: UploadFile = File(...),
    sender: Optional[str] = Form(None),
    context: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Analyze audio file for voice spoofing and scam indicators
    
    - **file**: Audio file to analyze (WAV, MP3, M4A, FLAC, OGG)
    - **sender**: Optional sender information
    - **context**: Optional additional context
    """
    try:
        # Validate file type
        supported_formats = get_supported_formats()["audio"]
        if not validate_file_type(file.filename, supported_formats["mime_types"]):
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Supported formats: {supported_formats['extensions']}"
            )
        
        # Save uploaded file
        file_content = await file.read()
        file_path, unique_filename = save_uploaded_file(
            file_content, 
            file.filename, 
            file.content_type
        )
        
        # Perform audio analysis
        analysis_result = audio_service.analyze_audio(
            audio_file_path=file_path,
            sender=sender
        )
        
        # Save to database
        scam_attempt = ScamAttempt(
            type="audio",
            sender=sender,
            content=file_path,  # Store file path instead of content
            risk_score=analysis_result["risk_score"],
            risk_level=analysis_result["risk_level"],
            highlighted_indicators=str(analysis_result["highlighted_indicators"]),
            recommendation=analysis_result["recommendation"],
            confidence=analysis_result["confidence"],
            analysis_details=str(analysis_result["analysis_details"])
        )
        
        db.add(scam_attempt)
        db.commit()
        db.refresh(scam_attempt)
        
        return AudioAnalysisResponse(**analysis_result)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error analyzing audio: {str(e)}")

@router.post("/transcribe", response_model=AudioTranscriptionResponse)
async def transcribe_audio(
    file: UploadFile = File(...),
    language: str = Form("en")
):
    """
    Transcribe audio file to text
    
    - **file**: Audio file to transcribe
    - **language**: Language code for transcription (default: en)
    """
    try:
        # Validate file type
        supported_formats = get_supported_formats()["audio"]
        if not validate_file_type(file.filename, supported_formats["mime_types"]):
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Supported formats: {supported_formats['extensions']}"
            )
        
        # Save uploaded file
        file_content = await file.read()
        file_path, unique_filename = save_uploaded_file(
            file_content, 
            file.filename, 
            file.content_type
        )
        
        # Transcribe audio
        transcription_result = audio_service.transcribe_audio(
            audio_file_path=file_path,
            language=language
        )
        
        return AudioTranscriptionResponse(**transcription_result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error transcribing audio: {str(e)}")

@router.get("/history", response_model=List[AudioAnalysisHistory])
async def get_audio_analysis_history(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get history of audio analysis results
    
    - **limit**: Maximum number of results to return (default: 50)
    """
    try:
        attempts = db.query(ScamAttempt).filter(
            ScamAttempt.type == "audio"
        ).order_by(
            ScamAttempt.created_at.desc()
        ).limit(limit).all()
        
        return [
            AudioAnalysisHistory(
                id=attempt.id,
                type=attempt.type,
                sender=attempt.sender,
                content=attempt.content,  # This will be the file path
                risk_score=attempt.risk_score,
                risk_level=attempt.risk_level,
                spoofing_detected=attempt.analysis_details and "spoofing_detected" in str(attempt.analysis_details),
                created_at=attempt.created_at
            )
            for attempt in attempts
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")

@router.get("/supported-formats")
async def get_supported_formats():
    """
    Get list of supported audio formats
    """
    try:
        formats = get_supported_formats()["audio"]
        return {
            "extensions": formats["extensions"],
            "mime_types": formats["mime_types"],
            "max_size_mb": formats["max_size_mb"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving formats: {str(e)}")

@router.get("/stats")
async def get_audio_stats(db: Session = Depends(get_db)):
    """
    Get statistics for audio analysis
    """
    try:
        total_attempts = db.query(ScamAttempt).filter(ScamAttempt.type == "audio").count()
        
        high_risk = db.query(ScamAttempt).filter(
            ScamAttempt.type == "audio",
            ScamAttempt.risk_level == "High"
        ).count()
        
        medium_risk = db.query(ScamAttempt).filter(
            ScamAttempt.type == "audio",
            ScamAttempt.risk_level == "Medium"
        ).count()
        
        low_risk = db.query(ScamAttempt).filter(
            ScamAttempt.type == "audio",
            ScamAttempt.risk_level == "Low"
        ).count()
        
        # Count spoofing detections
        spoofing_detected = 0
        attempts = db.query(ScamAttempt).filter(ScamAttempt.type == "audio").all()
        for attempt in attempts:
            if attempt.analysis_details and "spoofing_detected" in str(attempt.analysis_details):
                spoofing_detected += 1
        
        avg_risk_score = db.query(ScamAttempt.risk_score).filter(
            ScamAttempt.type == "audio"
        ).all()
        
        avg_score = sum(score[0] for score in avg_risk_score) / len(avg_risk_score) if avg_risk_score else 0
        
        return {
            "total_attempts": total_attempts,
            "risk_distribution": {
                "high": high_risk,
                "medium": medium_risk,
                "low": low_risk
            },
            "spoofing_detected": spoofing_detected,
            "spoofing_percentage": round((spoofing_detected / total_attempts * 100), 2) if total_attempts > 0 else 0,
            "average_risk_score": round(avg_score, 2),
            "high_risk_percentage": round((high_risk / total_attempts * 100), 2) if total_attempts > 0 else 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving stats: {str(e)}")

@router.get("/quality-check")
async def check_audio_quality(file: UploadFile = File(...)):
    """
    Check audio file quality without full analysis
    
    - **file**: Audio file to check
    """
    try:
        # Validate file type
        supported_formats = get_supported_formats()["audio"]
        if not validate_file_type(file.filename, supported_formats["mime_types"]):
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Supported formats: {supported_formats['extensions']}"
            )
        
        # Save uploaded file
        file_content = await file.read()
        file_path, unique_filename = save_uploaded_file(
            file_content, 
            file.filename, 
            file.content_type
        )
        
        # Extract features for quality check
        features = audio_service._extract_audio_features(file_path)
        quality = audio_service._assess_audio_quality(features)
        
        return {
            "filename": file.filename,
            "quality": quality,
            "features": {
                "spectral_centroid": float(features[0]) if len(features) > 0 else 0,
                "zero_crossing_rate": float(features[1]) if len(features) > 1 else 0,
                "mfcc_features": [float(f) for f in features[2:5]] if len(features) > 2 else []
            },
            "recommendation": "Good quality for analysis" if quality == "Good" else "Consider using higher quality audio for better results"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking audio quality: {str(e)}")
