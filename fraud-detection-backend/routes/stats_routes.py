from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.base import get_db
from services.stats_service import StatsService
from schemas.report_schema import ReportStatsResponse
from typing import Dict, Any, List

router = APIRouter()

@router.get("/overview")
async def get_overview_stats(db: Session = Depends(get_db)):
    """
    Get overview statistics for the dashboard
    
    Returns comprehensive statistics including:
    - Total scam attempts and reports
    - Risk level breakdown
    - Channel analysis
    - Recent activity
    """
    try:
        stats_service = StatsService(db)
        return stats_service.get_overview_stats()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving overview stats: {str(e)}")

@router.get("/trends")
async def get_trends(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Get trend analysis for the specified number of days
    
    - **days**: Number of days to analyze (default: 30, max: 365)
    """
    try:
        if days > 365:
            days = 365
        if days < 1:
            days = 1
            
        stats_service = StatsService(db)
        return stats_service.get_trends(days)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving trends: {str(e)}")

@router.get("/keywords")
async def get_top_keywords(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get top scam keywords from recent attempts
    
    - **limit**: Maximum number of keywords to return (default: 10, max: 50)
    """
    try:
        if limit > 50:
            limit = 50
        if limit < 1:
            limit = 1
            
        stats_service = StatsService(db)
        keywords = stats_service.get_top_keywords(limit)
        
        return {
            "keywords": keywords,
            "total_found": len(keywords),
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving keywords: {str(e)}")

@router.get("/channels")
async def get_channel_analysis(db: Session = Depends(get_db)):
    """
    Get analysis by communication channel
    
    Returns statistics broken down by:
    - Scam attempts by channel type
    - Reports by channel
    - Average risk scores per channel
    """
    try:
        stats_service = StatsService(db)
        return stats_service.get_channel_analysis()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving channel analysis: {str(e)}")

@router.get("/risk-distribution")
async def get_risk_distribution(db: Session = Depends(get_db)):
    """
    Get risk score distribution analysis
    
    Returns:
    - Distribution across risk score ranges
    - Average and median risk scores
    - High-risk percentage
    """
    try:
        stats_service = StatsService(db)
        return stats_service.get_risk_distribution()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving risk distribution: {str(e)}")

@router.get("/recent-activity")
async def get_recent_activity(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get recent scam attempts and reports
    
    - **limit**: Maximum number of activities to return (default: 10, max: 100)
    """
    try:
        if limit > 100:
            limit = 100
        if limit < 1:
            limit = 1
            
        stats_service = StatsService(db)
        activities = stats_service.get_recent_activity(limit)
        
        return {
            "activities": activities,
            "total_found": len(activities),
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving recent activity: {str(e)}")

@router.get("/summary")
async def get_summary_stats(db: Session = Depends(get_db)):
    """
    Get a quick summary of key statistics
    
    Returns essential metrics for quick overview
    """
    try:
        stats_service = StatsService(db)
        
        # Get overview stats
        overview = stats_service.get_overview_stats()
        
        # Get risk distribution
        risk_dist = stats_service.get_risk_distribution()
        
        # Get recent activity
        recent = stats_service.get_recent_activity(5)
        
        return {
            "total_attempts": overview["total_attempts"],
            "total_reports": overview["total_reports"],
            "high_risk_percentage": risk_dist["high_risk_percentage"],
            "average_risk_score": overview["average_risk_score"],
            "recent_activity_count": len(recent),
            "last_updated": overview["last_updated"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving summary stats: {str(e)}")

@router.get("/performance")
async def get_performance_metrics(db: Session = Depends(get_db)):
    """
    Get system performance metrics
    
    Returns metrics related to:
    - Processing times
    - Success rates
    - Error rates
    """
    try:
        # This is a placeholder - in a real system, you'd track these metrics
        return {
            "average_processing_time": {
                "text_analysis": "0.5s",
                "audio_analysis": "2.1s", 
                "video_analysis": "5.3s"
            },
            "success_rate": {
                "text_analysis": 99.2,
                "audio_analysis": 97.8,
                "video_analysis": 95.5
            },
            "error_rate": {
                "text_analysis": 0.8,
                "audio_analysis": 2.2,
                "video_analysis": 4.5
            },
            "total_requests_today": 1250,
            "peak_requests_per_hour": 89,
            "system_uptime": "99.9%"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving performance metrics: {str(e)}")

@router.get("/alerts")
async def get_system_alerts(db: Session = Depends(get_db)):
    """
    Get system alerts and notifications
    
    Returns:
    - High-risk detections
    - System issues
    - Performance warnings
    """
    try:
        # Get recent high-risk attempts
        high_risk_attempts = db.query(ScamAttempt).filter(
            ScamAttempt.risk_level == "High",
            ScamAttempt.created_at >= db.func.now() - db.func.interval('24 hours')
        ).count()
        
        # Get pending reports
        pending_reports = db.query(Report).filter(
            Report.status == "pending"
        ).count()
        
        alerts = []
        
        if high_risk_attempts > 10:
            alerts.append({
                "type": "warning",
                "message": f"High number of high-risk detections in the last 24 hours: {high_risk_attempts}",
                "severity": "medium"
            })
        
        if pending_reports > 50:
            alerts.append({
                "type": "info",
                "message": f"High number of pending reports: {pending_reports}",
                "severity": "low"
            })
        
        return {
            "alerts": alerts,
            "total_alerts": len(alerts),
            "last_checked": db.func.now()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving alerts: {str(e)}")

@router.get("/export")
async def export_stats(
    format: str = "json",
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Export statistics data
    
    - **format**: Export format (json, csv) - default: json
    - **days**: Number of days to export (default: 30)
    """
    try:
        if format not in ["json", "csv"]:
            raise HTTPException(status_code=400, detail="Format must be 'json' or 'csv'")
        
        if days > 365:
            days = 365
        if days < 1:
            days = 1
        
        stats_service = StatsService(db)
        
        # Get comprehensive data
        overview = stats_service.get_overview_stats()
        trends = stats_service.get_trends(days)
        keywords = stats_service.get_top_keywords(20)
        channels = stats_service.get_channel_analysis()
        risk_dist = stats_service.get_risk_distribution()
        
        export_data = {
            "export_info": {
                "format": format,
                "days": days,
                "exported_at": db.func.now().isoformat(),
                "version": "1.0"
            },
            "overview": overview,
            "trends": trends,
            "keywords": keywords,
            "channels": channels,
            "risk_distribution": risk_dist
        }
        
        if format == "json":
            return export_data
        else:
            # For CSV, you'd implement CSV conversion here
            return {
                "message": "CSV export not implemented yet",
                "data": export_data
            }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting stats: {str(e)}")
