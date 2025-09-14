from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.base import get_db
from models.scam_attempts import ScamAttempt
from schemas.text_schema import (
    TextAnalysisRequest, 
    TextAnalysisResponse, 
    KeywordListResponse,
    TextAnalysisHistory
)
from services.text_service import TextAnalysisService
from typing import List

router = APIRouter()

# Initialize text analysis service
text_service = TextAnalysisService()

@router.post("/analyze", response_model=TextAnalysisResponse)
async def analyze_text(
    request: TextAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze text content for scam indicators
    
    - **text**: Text content to analyze (1-10000 characters)
    - **sender**: Optional sender information
    - **context**: Optional additional context
    """
    try:
        # Perform text analysis
        analysis_result = text_service.analyze_text(
            text=request.text,
            sender=request.sender
        )
        
        # Save to database
        scam_attempt = ScamAttempt(
            type="text",
            sender=request.sender,
            content=request.text,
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
        
        return TextAnalysisResponse(**analysis_result)
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error analyzing text: {str(e)}")

@router.get("/keywords", response_model=KeywordListResponse)
async def get_keywords():
    """
    Get list of scam-related keywords used for analysis
    
    Returns categorized keywords and their counts
    """
    try:
        keywords_data = text_service.get_keywords()
        
        return KeywordListResponse(
            keywords=keywords_data["high_risk"] + keywords_data["medium_risk"] + keywords_data["low_risk"],
            categories={
                "high_risk": keywords_data["high_risk"],
                "medium_risk": keywords_data["medium_risk"],
                "low_risk": keywords_data["low_risk"]
            },
            total_count=keywords_data["total_count"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving keywords: {str(e)}")

@router.get("/history", response_model=List[TextAnalysisHistory])
async def get_text_analysis_history(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get history of text analysis results
    
    - **limit**: Maximum number of results to return (default: 50)
    """
    try:
        attempts = db.query(ScamAttempt).filter(
            ScamAttempt.type == "text"
        ).order_by(
            ScamAttempt.created_at.desc()
        ).limit(limit).all()
        
        return [
            TextAnalysisHistory(
                id=attempt.id,
                type=attempt.type,
                sender=attempt.sender,
                content=attempt.content[:100] + "..." if len(attempt.content) > 100 else attempt.content,
                risk_score=attempt.risk_score,
                risk_level=attempt.risk_level,
                created_at=attempt.created_at
            )
            for attempt in attempts
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")

@router.post("/highlight")
async def highlight_text(request: TextAnalysisRequest):
    """
    Highlight suspicious keywords in text with context
    
    - **text**: Text content to highlight
    - **sender**: Optional sender information
    - **context**: Optional additional context
    """
    try:
        highlights = text_service.highlight_text(request.text)
        
        return {
            "text": request.text,
            "highlights": highlights,
            "total_matches": len(highlights)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error highlighting text: {str(e)}")

@router.get("/explain")
async def explain_analysis(text: str):
    """
    Get detailed explanation of text analysis
    
    - **text**: Text content to explain
    """
    try:
        explanation = text_service.get_analysis_explanation(text)
        
        return {
            "text": text,
            "explanation": explanation,
            "analysis": text_service.analyze_text(text)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error explaining analysis: {str(e)}")

@router.get("/stats")
async def get_text_stats(db: Session = Depends(get_db)):
    """
    Get statistics for text analysis
    """
    try:
        total_attempts = db.query(ScamAttempt).filter(ScamAttempt.type == "text").count()
        
        high_risk = db.query(ScamAttempt).filter(
            ScamAttempt.type == "text",
            ScamAttempt.risk_level == "High"
        ).count()
        
        medium_risk = db.query(ScamAttempt).filter(
            ScamAttempt.type == "text",
            ScamAttempt.risk_level == "Medium"
        ).count()
        
        low_risk = db.query(ScamAttempt).filter(
            ScamAttempt.type == "text",
            ScamAttempt.risk_level == "Low"
        ).count()
        
        avg_risk_score = db.query(ScamAttempt.risk_score).filter(
            ScamAttempt.type == "text"
        ).all()
        
        avg_score = sum(score[0] for score in avg_risk_score) / len(avg_risk_score) if avg_risk_score else 0
        
        return {
            "total_attempts": total_attempts,
            "risk_distribution": {
                "high": high_risk,
                "medium": medium_risk,
                "low": low_risk
            },
            "average_risk_score": round(avg_score, 2),
            "high_risk_percentage": round((high_risk / total_attempts * 100), 2) if total_attempts > 0 else 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving stats: {str(e)}")
