from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from models.base import get_db
from models.reports import Report
from schemas.report_schema import (
    ManualReportRequest,
    ManualReportResponse,
    ReportHistoryResponse,
    ReportDetails,
    ReportUpdateRequest,
    ReportStatsResponse
)
from utils.file_handler import save_uploaded_file, validate_file_type, get_supported_formats
from typing import List, Optional
from datetime import datetime

router = APIRouter()

@router.post("/manual", response_model=ManualReportResponse)
async def submit_manual_report(
    user_input: str = Form(...),
    channel: str = Form(...),
    sender_info: Optional[str] = Form(None),
    incident_type: Optional[str] = Form(None),
    severity: str = Form("Medium"),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """
    Submit a manual fraud report
    
    - **user_input**: User's description of the incident (10-5000 characters)
    - **channel**: Communication channel (text, audio, video, email, phone)
    - **sender_info**: Information about the sender
    - **incident_type**: Type of incident (phishing, voice_spoofing, deepfake, etc.)
    - **severity**: Severity level (Low, Medium, High, Critical)
    - **file**: Optional file attachment
    """
    try:
        # Validate input
        if len(user_input) < 10 or len(user_input) > 5000:
            raise HTTPException(
                status_code=400,
                detail="User input must be between 10 and 5000 characters"
            )
        
        valid_channels = ["text", "audio", "video", "email", "phone"]
        if channel not in valid_channels:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid channel. Must be one of: {valid_channels}"
            )
        
        valid_severities = ["Low", "Medium", "High", "Critical"]
        if severity not in valid_severities:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid severity. Must be one of: {valid_severities}"
            )
        
        # Handle file upload if provided
        file_path = None
        if file:
            # Determine supported formats based on channel
            if channel in ["audio"]:
                supported_formats = get_supported_formats()["audio"]
            elif channel in ["video"]:
                supported_formats = get_supported_formats()["video"]
            else:
                supported_formats = get_supported_formats()["text"]
            
            if not validate_file_type(file.filename, supported_formats["mime_types"]):
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file type for {channel} channel. Supported formats: {supported_formats['extensions']}"
                )
            
            file_content = await file.read()
            file_path, unique_filename = save_uploaded_file(
                file_content, 
                file.filename, 
                file.content_type
            )
        
        # Create report
        report = Report(
            user_input=user_input,
            channel=channel,
            sender_info=sender_info,
            incident_type=incident_type,
            severity=severity,
            file_path=file_path,
            status="pending"
        )
        
        db.add(report)
        db.commit()
        db.refresh(report)
        
        return ManualReportResponse(
            report_id=report.id,
            status=report.status,
            message="Report submitted successfully. Our team will review it shortly.",
            created_at=report.created_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error submitting report: {str(e)}")

@router.get("/history", response_model=ReportHistoryResponse)
async def get_report_history(
    limit: int = 50,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get user's report history
    
    - **limit**: Maximum number of reports to return (default: 50)
    - **status**: Filter by report status (optional)
    """
    try:
        query = db.query(Report)
        
        if status:
            query = query.filter(Report.status == status)
        
        reports = query.order_by(Report.created_at.desc()).limit(limit).all()
        
        # Get counts
        total_count = db.query(Report).count()
        pending_count = db.query(Report).filter(Report.status == "pending").count()
        resolved_count = db.query(Report).filter(Report.status == "resolved").count()
        
        # Format reports
        formatted_reports = []
        for report in reports:
            formatted_reports.append({
                "id": report.id,
                "user_input": report.user_input[:100] + "..." if len(report.user_input) > 100 else report.user_input,
                "channel": report.channel,
                "sender_info": report.sender_info,
                "incident_type": report.incident_type,
                "severity": report.severity,
                "status": report.status,
                "is_resolved": report.is_resolved,
                "created_at": report.created_at.isoformat(),
                "updated_at": report.updated_at.isoformat() if report.updated_at else None
            })
        
        return ReportHistoryResponse(
            reports=formatted_reports,
            total_count=total_count,
            pending_count=pending_count,
            resolved_count=resolved_count
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving report history: {str(e)}")

@router.get("/{report_id}", response_model=ReportDetails)
async def get_report_details(
    report_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific report
    
    - **report_id**: ID of the report to retrieve
    """
    try:
        report = db.query(Report).filter(Report.id == report_id).first()
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        return ReportDetails(
            id=report.id,
            user_input=report.user_input,
            channel=report.channel,
            sender_info=report.sender_info,
            incident_type=report.incident_type,
            severity=report.severity,
            status=report.status,
            admin_notes=report.admin_notes,
            is_resolved=report.is_resolved,
            created_at=report.created_at,
            updated_at=report.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving report details: {str(e)}")

@router.put("/{report_id}", response_model=ReportDetails)
async def update_report(
    report_id: int,
    update_request: ReportUpdateRequest,
    db: Session = Depends(get_db)
):
    """
    Update a report (admin function)
    
    - **report_id**: ID of the report to update
    - **update_request**: Update data
    """
    try:
        report = db.query(Report).filter(Report.id == report_id).first()
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        # Update fields if provided
        if update_request.status is not None:
            report.status = update_request.status
        
        if update_request.admin_notes is not None:
            report.admin_notes = update_request.admin_notes
        
        if update_request.is_resolved is not None:
            report.is_resolved = update_request.is_resolved
        
        report.updated_at = datetime.now()
        
        db.commit()
        db.refresh(report)
        
        return ReportDetails(
            id=report.id,
            user_input=report.user_input,
            channel=report.channel,
            sender_info=report.sender_info,
            incident_type=report.incident_type,
            severity=report.severity,
            status=report.status,
            admin_notes=report.admin_notes,
            is_resolved=report.is_resolved,
            created_at=report.created_at,
            updated_at=report.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating report: {str(e)}")

@router.get("/stats/overview", response_model=ReportStatsResponse)
async def get_report_stats(db: Session = Depends(get_db)):
    """
    Get comprehensive report statistics
    """
    try:
        # Total reports
        total_reports = db.query(Report).count()
        
        # Reports by channel
        channel_stats = db.query(
            Report.channel,
            db.func.count(Report.id).label('count')
        ).group_by(Report.channel).all()
        
        reports_by_channel = {stat.channel: stat.count for stat in channel_stats}
        
        # Reports by severity
        severity_stats = db.query(
            Report.severity,
            db.func.count(Report.id).label('count')
        ).group_by(Report.severity).all()
        
        reports_by_severity = {stat.severity: stat.count for stat in severity_stats}
        
        # Reports by status
        status_stats = db.query(
            Report.status,
            db.func.count(Report.id).label('count')
        ).group_by(Report.status).all()
        
        reports_by_status = {stat.status: stat.count for stat in status_stats}
        
        # Recent reports
        recent_reports = db.query(Report).order_by(
            Report.created_at.desc()
        ).limit(10).all()
        
        recent_reports_data = [
            ReportDetails(
                id=report.id,
                user_input=report.user_input,
                channel=report.channel,
                sender_info=report.sender_info,
                incident_type=report.incident_type,
                severity=report.severity,
                status=report.status,
                admin_notes=report.admin_notes,
                is_resolved=report.is_resolved,
                created_at=report.created_at,
                updated_at=report.updated_at
            )
            for report in recent_reports
        ]
        
        return ReportStatsResponse(
            total_reports=total_reports,
            reports_by_channel=reports_by_channel,
            reports_by_severity=reports_by_severity,
            reports_by_status=reports_by_status,
            recent_reports=recent_reports_data
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving report stats: {str(e)}")

@router.get("/channels/list")
async def get_available_channels():
    """
    Get list of available communication channels
    """
    return {
        "channels": [
            {"id": "text", "name": "Text Message", "description": "SMS, messaging apps, etc."},
            {"id": "audio", "name": "Audio Call", "description": "Phone calls, voice messages"},
            {"id": "video", "name": "Video Call", "description": "Video calls, video messages"},
            {"id": "email", "name": "Email", "description": "Email communications"},
            {"id": "phone", "name": "Phone", "description": "Phone number related incidents"}
        ]
    }

@router.get("/incident-types/list")
async def get_incident_types():
    """
    Get list of available incident types
    """
    return {
        "incident_types": [
            {"id": "phishing", "name": "Phishing", "description": "Fake emails or messages trying to steal information"},
            {"id": "voice_spoofing", "name": "Voice Spoofing", "description": "Synthetic or manipulated voice calls"},
            {"id": "deepfake", "name": "Deepfake", "description": "AI-generated fake video or images"},
            {"id": "social_engineering", "name": "Social Engineering", "description": "Manipulation tactics to gain information"},
            {"id": "impersonation", "name": "Impersonation", "description": "Someone pretending to be someone else"},
            {"id": "other", "name": "Other", "description": "Other types of fraud or suspicious activity"}
        ]
    }
