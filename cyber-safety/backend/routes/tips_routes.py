from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
import logging

from models import TipsResponse, LawsResponse, QuizResponse, QuizResult, SafetyAlert
from services.tips_service import tips_service, laws_service, quiz_service, alerts_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["cyber-safety"])

@router.get("/tips", response_model=TipsResponse)
async def get_safety_tips(category: Optional[str] = Query(None, description="Filter by category")):
    """Get safety tips, optionally filtered by category"""
    try:
        tips = tips_service.get_all_tips(category)
        return TipsResponse(tips=tips, total=len(tips))
    except Exception as e:
        logger.error(f"Error fetching tips: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch safety tips")

@router.get("/tips/categories")
async def get_tip_categories():
    """Get all available tip categories"""
    try:
        tips_by_category = tips_service.get_tips_by_category()
        categories = list(tips_by_category.keys())
        return {"categories": categories, "total": len(categories)}
    except Exception as e:
        logger.error(f"Error fetching tip categories: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch tip categories")

@router.get("/tips/featured")
async def get_featured_tips(limit: int = Query(5, ge=1, le=20)):
    """Get featured/high priority safety tips"""
    try:
        tips = tips_service.get_featured_tips(limit)
        return {"tips": tips, "total": len(tips)}
    except Exception as e:
        logger.error(f"Error fetching featured tips: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch featured tips")

@router.get("/laws", response_model=LawsResponse)
async def get_cyber_laws(country: Optional[str] = Query(None, description="Filter by country")):
    """Get cyber laws, optionally filtered by country"""
    try:
        laws = laws_service.get_all_laws(country)
        return LawsResponse(laws=laws, total=len(laws))
    except Exception as e:
        logger.error(f"Error fetching laws: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch cyber laws")

@router.get("/laws/countries")
async def get_law_countries():
    """Get all available countries with cyber laws"""
    try:
        laws_by_country = laws_service.get_laws_by_country()
        countries = list(laws_by_country.keys())
        return {"countries": countries, "total": len(countries)}
    except Exception as e:
        logger.error(f"Error fetching law countries: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch law countries")

@router.get("/quiz", response_model=QuizResponse)
async def get_quiz_questions(
    category: Optional[str] = Query(None, description="Filter by category"),
    difficulty: Optional[str] = Query(None, description="Filter by difficulty"),
    limit: int = Query(10, ge=1, le=50, description="Number of questions")
):
    """Get quiz questions with optional filters"""
    try:
        questions = quiz_service.get_quiz_questions(category, difficulty, limit)
        return QuizResponse(questions=questions, total=len(questions))
    except Exception as e:
        logger.error(f"Error fetching quiz questions: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch quiz questions")

@router.post("/quiz/submit")
async def submit_quiz_answers(answers: List[int], question_ids: List[str]):
    """Submit quiz answers and get results"""
    try:
        if len(answers) != len(question_ids):
            raise HTTPException(status_code=400, detail="Number of answers must match number of questions")
        
        # Get the questions to validate answers
        all_questions = quiz_service.db.get_quiz_questions(limit=100)
        questions = [q for q in all_questions if q.get('id') in question_ids]
        
        if len(questions) != len(question_ids):
            raise HTTPException(status_code=400, detail="Some question IDs are invalid")
        
        # Sort questions to match the order of question_ids
        questions_dict = {q['id']: q for q in questions}
        ordered_questions = [questions_dict[qid] for qid in question_ids]
        
        result = quiz_service.calculate_quiz_result(answers, ordered_questions)
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting quiz: {e}")
        raise HTTPException(status_code=500, detail="Failed to submit quiz")

@router.get("/quiz/categories")
async def get_quiz_categories():
    """Get all available quiz categories"""
    try:
        categories = quiz_service.get_quiz_categories()
        return {"categories": categories, "total": len(categories)}
    except Exception as e:
        logger.error(f"Error fetching quiz categories: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch quiz categories")

@router.get("/alerts")
async def get_safety_alerts(active_only: bool = Query(True, description="Get only active alerts")):
    """Get safety alerts"""
    try:
        if active_only:
            alerts = alerts_service.get_active_alerts()
        else:
            alerts = alerts_service.db.get_alerts(active_only=False)
        
        return {"alerts": alerts, "total": len(alerts)}
    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch safety alerts")

@router.get("/alerts/critical")
async def get_critical_alerts():
    """Get critical safety alerts only"""
    try:
        alerts = alerts_service.get_critical_alerts()
        return {"alerts": alerts, "total": len(alerts)}
    except Exception as e:
        logger.error(f"Error fetching critical alerts: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch critical alerts")

@router.get("/stats")
async def get_safety_stats():
    """Get overall safety module statistics"""
    try:
        tips_count = len(tips_service.get_all_tips())
        laws_count = len(laws_service.get_all_laws())
        quiz_count = len(quiz_service.db.get_quiz_questions(limit=1000))
        alerts_count = len(alerts_service.get_active_alerts())
        
        categories = tips_service.get_tips_by_category()
        countries = laws_service.get_laws_by_country()
        
        return {
            "total_tips": tips_count,
            "total_laws": laws_count,
            "total_quiz_questions": quiz_count,
            "active_alerts": alerts_count,
            "tip_categories": len(categories),
            "law_countries": len(countries),
            "categories": list(categories.keys()),
            "countries": list(countries.keys())
        }
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")
