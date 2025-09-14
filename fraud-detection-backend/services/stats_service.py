from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from models.scam_attempts import ScamAttempt
from models.reports import Report
from typing import Dict, Any, List
from datetime import datetime, timedelta

class StatsService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_overview_stats(self) -> Dict[str, Any]:
        """Get overview statistics for the dashboard"""
        try:
            # Total scam attempts
            total_attempts = self.db.query(ScamAttempt).count()
            
            # Attempts by risk level
            risk_level_stats = self.db.query(
                ScamAttempt.risk_level,
                func.count(ScamAttempt.id).label('count')
            ).group_by(ScamAttempt.risk_level).all()
            
            risk_level_breakdown = {stat.risk_level: stat.count for stat in risk_level_stats}
            
            # Attempts by type
            type_stats = self.db.query(
                ScamAttempt.type,
                func.count(ScamAttempt.id).label('count')
            ).group_by(ScamAttempt.type).all()
            
            type_breakdown = {stat.type: stat.count for stat in type_stats}
            
            # Total reports
            total_reports = self.db.query(Report).count()
            
            # Reports by status
            report_status_stats = self.db.query(
                Report.status,
                func.count(Report.id).label('count')
            ).group_by(Report.status).all()
            
            report_status_breakdown = {stat.status: stat.count for stat in report_status_stats}
            
            # Recent activity (last 7 days)
            week_ago = datetime.now() - timedelta(days=7)
            recent_attempts = self.db.query(ScamAttempt).filter(
                ScamAttempt.created_at >= week_ago
            ).count()
            
            recent_reports = self.db.query(Report).filter(
                Report.created_at >= week_ago
            ).count()
            
            # Average risk score (handle empty database)
            avg_risk_score = self.db.query(func.avg(ScamAttempt.risk_score)).scalar()
            if avg_risk_score is None:
                avg_risk_score = 0.0
            
            return {
                "total_attempts": total_attempts,
                "total_reports": total_reports,
                "risk_level_breakdown": risk_level_breakdown,
                "type_breakdown": type_breakdown,
                "report_status_breakdown": report_status_breakdown,
                "recent_activity": {
                    "attempts_last_7_days": recent_attempts,
                    "reports_last_7_days": recent_reports
                },
                "average_risk_score": round(float(avg_risk_score), 2),
                "last_updated": datetime.now().isoformat(),
                "is_empty": total_attempts == 0 and total_reports == 0
            }
            
        except Exception as e:
            print(f"Error getting overview stats: {e}")
            return {
                "total_attempts": 0,
                "total_reports": 0,
                "risk_level_breakdown": {},
                "type_breakdown": {},
                "report_status_breakdown": {},
                "recent_activity": {"attempts_last_7_days": 0, "reports_last_7_days": 0},
                "average_risk_score": 0.0,
                "last_updated": datetime.now().isoformat(),
                "error": str(e)
            }
    
    def get_trends(self, days: int = 30) -> Dict[str, Any]:
        """Get trend analysis for the specified number of days"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            # Daily scam attempts
            daily_attempts = self.db.query(
                func.date(ScamAttempt.created_at).label('date'),
                func.count(ScamAttempt.id).label('count')
            ).filter(
                ScamAttempt.created_at >= start_date
            ).group_by(
                func.date(ScamAttempt.created_at)
            ).order_by('date').all()
            
            # Daily reports
            daily_reports = self.db.query(
                func.date(Report.created_at).label('date'),
                func.count(Report.id).label('count')
            ).filter(
                Report.created_at >= start_date
            ).group_by(
                func.date(Report.created_at)
            ).order_by('date').all()
            
            # Risk score trends
            risk_score_trends = self.db.query(
                func.date(ScamAttempt.created_at).label('date'),
                func.avg(ScamAttempt.risk_score).label('avg_risk_score')
            ).filter(
                ScamAttempt.created_at >= start_date
            ).group_by(
                func.date(ScamAttempt.created_at)
            ).order_by('date').all()
            
            # Format data for charts
            attempts_data = [
                {"date": str(attempt.date), "count": attempt.count}
                for attempt in daily_attempts
            ]
            
            reports_data = [
                {"date": str(report.date), "count": report.count}
                for report in daily_reports
            ]
            
            risk_score_data = [
                {"date": str(trend.date), "avg_risk_score": round(float(trend.avg_risk_score), 2)}
                for trend in risk_score_trends
            ]
            
            # Calculate summary with empty data handling
            total_attempts = sum(attempt.count for attempt in daily_attempts)
            total_reports = sum(report.count for report in daily_reports)
            
            if risk_score_trends:
                avg_risk_score = round(
                    sum(trend.avg_risk_score for trend in risk_score_trends) / len(risk_score_trends), 2
                )
            else:
                avg_risk_score = 0.0
            
            return {
                "period_days": days,
                "attempts_trend": attempts_data,
                "reports_trend": reports_data,
                "risk_score_trend": risk_score_data,
                "summary": {
                    "total_attempts": total_attempts,
                    "total_reports": total_reports,
                    "avg_risk_score": avg_risk_score
                }
            }
            
        except Exception as e:
            print(f"Error getting trends: {e}")
            return {
                "period_days": days,
                "attempts_trend": [],
                "reports_trend": [],
                "risk_score_trend": [],
                "summary": {"total_attempts": 0, "total_reports": 0, "avg_risk_score": 0},
                "error": str(e)
            }
    
    def get_top_keywords(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get top scam keywords from recent attempts"""
        try:
            # Get recent high-risk attempts
            recent_attempts = self.db.query(ScamAttempt).filter(
                ScamAttempt.risk_level.in_(['High', 'Medium']),
                ScamAttempt.created_at >= datetime.now() - timedelta(days=30)
            ).all()
            
            # Extract keywords from highlighted_indicators
            keyword_counts = {}
            
            for attempt in recent_attempts:
                if attempt.highlighted_indicators:
                    try:
                        import json
                        indicators = json.loads(attempt.highlighted_indicators)
                        if isinstance(indicators, list):
                            for indicator in indicators:
                                keyword_counts[indicator] = keyword_counts.get(indicator, 0) + 1
                    except (json.JSONDecodeError, TypeError):
                        continue
            
            # Sort by count and return top keywords
            top_keywords = sorted(
                keyword_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )[:limit]
            
            return [
                {"keyword": keyword, "count": count, "frequency": count / len(recent_attempts) if recent_attempts else 0}
                for keyword, count in top_keywords
            ]
            
        except Exception as e:
            print(f"Error getting top keywords: {e}")
            return []
    
    def get_channel_analysis(self) -> Dict[str, Any]:
        """Get analysis by communication channel"""
        try:
            # Scam attempts by type (channel)
            attempt_channels = self.db.query(
                ScamAttempt.type,
                func.count(ScamAttempt.id).label('count'),
                func.avg(ScamAttempt.risk_score).label('avg_risk_score')
            ).group_by(ScamAttempt.type).all()
            
            # Reports by channel
            report_channels = self.db.query(
                Report.channel,
                func.count(Report.id).label('count')
            ).group_by(Report.channel).all()
            
            # Format data
            attempt_data = {
                channel.type: {
                    "count": channel.count,
                    "avg_risk_score": round(float(channel.avg_risk_score), 2)
                }
                for channel in attempt_channels
            }
            
            report_data = {
                channel.channel: channel.count
                for channel in report_channels
            }
            
            return {
                "attempt_channels": attempt_data,
                "report_channels": report_data,
                "total_channels": len(set(list(attempt_data.keys()) + list(report_data.keys())))
            }
            
        except Exception as e:
            print(f"Error getting channel analysis: {e}")
            return {
                "attempt_channels": {},
                "report_channels": {},
                "total_channels": 0,
                "error": str(e)
            }
    
    def get_risk_distribution(self) -> Dict[str, Any]:
        """Get risk score distribution analysis"""
        try:
            # Risk score ranges
            ranges = [
                (0, 20, "Very Low"),
                (20, 40, "Low"),
                (40, 60, "Medium"),
                (60, 80, "High"),
                (80, 100, "Very High")
            ]
            
            distribution = {}
            
            for min_score, max_score, label in ranges:
                count = self.db.query(ScamAttempt).filter(
                    ScamAttempt.risk_score >= min_score,
                    ScamAttempt.risk_score < max_score
                ).count()
                
                distribution[label] = count
            
            # Overall statistics
            total_attempts = sum(distribution.values())
            avg_risk_score = self.db.query(func.avg(ScamAttempt.risk_score)).scalar() or 0
            median_risk_score = self.db.query(func.percentile_cont(0.5).within_group(ScamAttempt.risk_score)).scalar() or 0
            
            return {
                "distribution": distribution,
                "total_attempts": total_attempts,
                "average_risk_score": round(float(avg_risk_score), 2),
                "median_risk_score": round(float(median_risk_score), 2),
                "high_risk_percentage": round(
                    (distribution.get("High", 0) + distribution.get("Very High", 0)) / total_attempts * 100, 2
                ) if total_attempts > 0 else 0
            }
            
        except Exception as e:
            print(f"Error getting risk distribution: {e}")
            return {
                "distribution": {},
                "total_attempts": 0,
                "average_risk_score": 0.0,
                "median_risk_score": 0.0,
                "high_risk_percentage": 0.0,
                "error": str(e)
            }
    
    def get_recent_activity(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent scam attempts and reports"""
        try:
            # Recent scam attempts
            recent_attempts = self.db.query(ScamAttempt).order_by(
                desc(ScamAttempt.created_at)
            ).limit(limit).all()
            
            # Recent reports
            recent_reports = self.db.query(Report).order_by(
                desc(Report.created_at)
            ).limit(limit).all()
            
            # Format data
            attempts_data = [
                {
                    "id": attempt.id,
                    "type": "scam_attempt",
                    "content_type": attempt.type,
                    "risk_level": attempt.risk_level,
                    "risk_score": attempt.risk_score,
                    "created_at": attempt.created_at.isoformat(),
                    "sender": attempt.sender
                }
                for attempt in recent_attempts
            ]
            
            reports_data = [
                {
                    "id": report.id,
                    "type": "report",
                    "content_type": report.channel,
                    "severity": report.severity,
                    "status": report.status,
                    "created_at": report.created_at.isoformat(),
                    "incident_type": report.incident_type
                }
                for report in recent_reports
            ]
            
            # Combine and sort by date
            all_activity = attempts_data + reports_data
            all_activity.sort(key=lambda x: x["created_at"], reverse=True)
            
            return all_activity[:limit]
            
        except Exception as e:
            print(f"Error getting recent activity: {e}")
            return []
