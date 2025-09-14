from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from models.base import get_db
from models.scam_attempts import ScamAttempt
from schemas.video_schema import (
    VideoAnalysisRequest,
    VideoAnalysisResponse,
    VideoFrameAnalysisRequest,
    VideoFrameAnalysisResponse,
    VideoAnalysisHistory
)
from services.video_service import VideoAnalysisService
from utils.file_handler import save_uploaded_file, validate_file_type, get_supported_formats
from typing import List, Optional

router = APIRouter()

# Initialize video analysis service
video_service = VideoAnalysisService()

@router.post("/analyze", response_model=VideoAnalysisResponse)
async def analyze_video(
    file: UploadFile = File(...),
    sender: Optional[str] = Form(None),
    context: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Analyze video file for deepfake detection
    
    - **file**: Video file to analyze (MP4, AVI, MOV, MKV, WEBM)
    - **sender**: Optional sender information
    - **context**: Optional additional context
    """
    try:
        # Validate file type
        supported_formats = get_supported_formats()["video"]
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
        
        # Perform video analysis
        analysis_result = video_service.analyze_video(
            video_file_path=file_path,
            sender=sender
        )
        
        # Save to database
        scam_attempt = ScamAttempt(
            type="video",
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
        
        return VideoAnalysisResponse(**analysis_result)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error analyzing video: {str(e)}")

@router.post("/analyze-frames", response_model=VideoFrameAnalysisResponse)
async def analyze_video_frames(
    file: UploadFile = File(...),
    frame_timestamps: str = Form(...),  # JSON string of timestamps
    analysis_type: str = Form("deepfake"),
    db: Session = Depends(get_db)
):
    """
    Analyze specific video frames for manipulation
    
    - **file**: Video file to analyze
    - **frame_timestamps**: JSON string of timestamps to analyze
    - **analysis_type**: Type of analysis (deepfake, lip_sync, blink_pattern)
    """
    try:
        import json
        
        # Parse timestamps
        try:
            timestamps = json.loads(frame_timestamps)
            if not isinstance(timestamps, list):
                raise ValueError("frame_timestamps must be a list")
        except (json.JSONDecodeError, ValueError) as e:
            raise HTTPException(status_code=400, detail=f"Invalid frame_timestamps format: {str(e)}")
        
        # Validate file type
        supported_formats = get_supported_formats()["video"]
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
        
        # Analyze frames
        frame_analysis_result = video_service.analyze_frames(
            video_file_path=file_path,
            frame_timestamps=timestamps,
            analysis_type=analysis_type
        )
        
        return VideoFrameAnalysisResponse(**frame_analysis_result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing video frames: {str(e)}")

@router.get("/history", response_model=List[VideoAnalysisHistory])
async def get_video_analysis_history(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get history of video analysis results
    
    - **limit**: Maximum number of results to return (default: 50)
    """
    try:
        attempts = db.query(ScamAttempt).filter(
            ScamAttempt.type == "video"
        ).order_by(
            ScamAttempt.created_at.desc()
        ).limit(limit).all()
        
        return [
            VideoAnalysisHistory(
                id=attempt.id,
                type=attempt.type,
                sender=attempt.sender,
                content=attempt.content,  # This will be the file path
                risk_score=attempt.risk_score,
                risk_level=attempt.risk_level,
                deepfake_detected=attempt.analysis_details and "deepfake_detected" in str(attempt.analysis_details),
                created_at=attempt.created_at
            )
            for attempt in attempts
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")

@router.get("/supported-formats")
async def get_supported_formats():
    """
    Get list of supported video formats
    """
    try:
        formats = get_supported_formats()["video"]
        return {
            "extensions": formats["extensions"],
            "mime_types": formats["mime_types"],
            "max_size_mb": formats["max_size_mb"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving formats: {str(e)}")

@router.get("/stats")
async def get_video_stats(db: Session = Depends(get_db)):
    """
    Get statistics for video analysis
    """
    try:
        total_attempts = db.query(ScamAttempt).filter(ScamAttempt.type == "video").count()
        
        high_risk = db.query(ScamAttempt).filter(
            ScamAttempt.type == "video",
            ScamAttempt.risk_level == "High"
        ).count()
        
        medium_risk = db.query(ScamAttempt).filter(
            ScamAttempt.type == "video",
            ScamAttempt.risk_level == "Medium"
        ).count()
        
        low_risk = db.query(ScamAttempt).filter(
            ScamAttempt.type == "video",
            ScamAttempt.risk_level == "Low"
        ).count()
        
        # Count deepfake detections
        deepfake_detected = 0
        attempts = db.query(ScamAttempt).filter(ScamAttempt.type == "video").all()
        for attempt in attempts:
            if attempt.analysis_details and "deepfake_detected" in str(attempt.analysis_details):
                deepfake_detected += 1
        
        avg_risk_score = db.query(ScamAttempt.risk_score).filter(
            ScamAttempt.type == "video"
        ).all()
        
        avg_score = sum(score[0] for score in avg_risk_score) / len(avg_risk_score) if avg_risk_score else 0
        
        return {
            "total_attempts": total_attempts,
            "risk_distribution": {
                "high": high_risk,
                "medium": medium_risk,
                "low": low_risk
            },
            "deepfake_detected": deepfake_detected,
            "deepfake_percentage": round((deepfake_detected / total_attempts * 100), 2) if total_attempts > 0 else 0,
            "average_risk_score": round(avg_score, 2),
            "high_risk_percentage": round((high_risk / total_attempts * 100), 2) if total_attempts > 0 else 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving stats: {str(e)}")

@router.get("/analysis-types")
async def get_analysis_types():
    """
    Get available video analysis types
    """
    return {
        "analysis_types": [
            {
                "type": "deepfake",
                "description": "Detect deepfake video manipulation",
                "indicators": ["facial inconsistencies", "unnatural movements", "synthetic generation"]
            },
            {
                "type": "lip_sync",
                "description": "Analyze lip synchronization",
                "indicators": ["lip sync mismatch", "audio-video desync", "unnatural mouth movements"]
            },
            {
                "type": "blink_pattern",
                "description": "Analyze blink patterns for authenticity",
                "indicators": ["unnatural blink rate", "missing blinks", "synthetic eye movements"]
            }
        ]
    }

@router.get("/quality-check")
async def check_video_quality(file: UploadFile = File(...)):
    """
    Check video file quality without full analysis
    
    - **file**: Video file to check
    """
    try:
        # Validate file type
        supported_formats = get_supported_formats()["video"]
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
        features = video_service._extract_video_features(file_path)
        
        # Basic quality assessment
        if len(features) >= 10:
            frame_features = features[:10]  # First 10 features
            quality_score = sum(frame_features) / len(frame_features)
            quality = "Good" if quality_score > 0.5 else "Fair" if quality_score > 0.2 else "Poor"
        else:
            quality = "Poor"
        
        return {
            "filename": file.filename,
            "quality": quality,
            "features_extracted": len(features),
            "recommendation": "Good quality for analysis" if quality == "Good" else "Consider using higher quality video for better results"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking video quality: {str(e)}")
