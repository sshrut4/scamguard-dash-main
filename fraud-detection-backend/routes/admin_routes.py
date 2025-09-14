"""
Admin dashboard and management routes
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import os
import sys
from datetime import datetime

# Add models to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from database.upload_db import get_db, get_all_uploads, get_uploads_by_status, admin_review_upload, get_system_stats
from models.user_uploads import User, UserUpload, UploadStatus, UserRole
from routes.user_routes import get_current_user

router = APIRouter()

# Pydantic models
class AdminReview(BaseModel):
    decision: str  # approved, rejected, flagged
    notes: Optional[str] = None

class AdminUploadResponse(BaseModel):
    id: int
    user_id: int
    username: str
    title: str
    description: Optional[str]
    upload_type: str
    status: str
    text_content: Optional[str]
    file_name: Optional[str]
    ml_prediction: Optional[str]
    ml_confidence: Optional[str]
    ml_risk_level: Optional[str]
    admin_reviewed: bool
    admin_decision: Optional[str]
    admin_notes: Optional[str]
    created_at: datetime

def require_admin(current_user: User = Depends(get_current_user)):
    """Require admin role"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

@router.get("/dashboard/stats")
async def get_dashboard_stats(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get admin dashboard statistics"""
    stats = get_system_stats(db)
    
    # Additional admin-specific stats
    recent_uploads = db.query(UserUpload).order_by(UserUpload.created_at.desc()).limit(5).all()
    pending_reviews = db.query(UserUpload).filter(UserUpload.admin_reviewed == False).count()
    
    recent_uploads_data = []
    for upload in recent_uploads:
        recent_uploads_data.append({
            "id": upload.id,
            "title": upload.title,
            "user_id": upload.user_id,
            "username": upload.user.username,
            "upload_type": upload.upload_type.value,
            "ml_prediction": upload.ml_prediction,
            "created_at": upload.created_at
        })
    
    return {
        **stats,
        "pending_reviews": pending_reviews,
        "recent_uploads": recent_uploads_data
    }

@router.get("/uploads")
async def get_all_user_uploads(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100)
):
    """Get all user uploads for admin review"""
    
    if status:
        try:
            status_enum = UploadStatus(status)
            uploads = get_uploads_by_status(db, status_enum, skip, limit)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status")
    else:
        uploads = get_all_uploads(db, skip, limit)
    
    upload_list = []
    for upload in uploads:
        upload_list.append({
            "id": upload.id,
            "user_id": upload.user_id,
            "username": upload.user.username,
            "title": upload.title,
            "description": upload.description,
            "upload_type": upload.upload_type.value,
            "status": upload.status.value,
            "text_content": upload.text_content[:200] + "..." if upload.text_content and len(upload.text_content) > 200 else upload.text_content,
            "file_name": upload.file_name,
            "ml_prediction": upload.ml_prediction,
            "ml_confidence": upload.ml_confidence,
            "ml_risk_level": upload.ml_risk_level,
            "admin_reviewed": upload.admin_reviewed,
            "admin_decision": upload.admin_decision,
            "admin_notes": upload.admin_notes,
            "created_at": upload.created_at
        })
    
    return {"uploads": upload_list, "total": len(upload_list)}

@router.get("/uploads/{upload_id}")
async def get_upload_for_review(
    upload_id: int,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get detailed upload information for admin review"""
    upload = db.query(UserUpload).filter(UserUpload.id == upload_id).first()
    
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    
    return {
        "id": upload.id,
        "user_id": upload.user_id,
        "username": upload.user.username,
        "user_email": upload.user.email,
        "title": upload.title,
        "description": upload.description,
        "upload_type": upload.upload_type.value,
        "status": upload.status.value,
        "text_content": upload.text_content,
        "file_name": upload.file_name,
        "file_path": upload.file_path,
        "file_size": upload.file_size,
        "mime_type": upload.mime_type,
        "ml_prediction": upload.ml_prediction,
        "ml_confidence": upload.ml_confidence,
        "ml_risk_level": upload.ml_risk_level,
        "ml_analysis_date": upload.ml_analysis_date,
        "admin_reviewed": upload.admin_reviewed,
        "admin_decision": upload.admin_decision,
        "admin_notes": upload.admin_notes,
        "reviewed_by": upload.reviewed_by,
        "reviewed_at": upload.reviewed_at,
        "created_at": upload.created_at,
        "updated_at": upload.updated_at
    }

@router.post("/uploads/{upload_id}/review")
async def review_upload(
    upload_id: int,
    review_data: AdminReview,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin review of an upload"""
    upload = db.query(UserUpload).filter(UserUpload.id == upload_id).first()
    
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    
    # Validate decision
    valid_decisions = ["approved", "rejected", "flagged"]
    if review_data.decision not in valid_decisions:
        raise HTTPException(status_code=400, detail="Invalid decision")
    
    try:
        updated_upload = admin_review_upload(
            db=db,
            upload_id=upload_id,
            admin_id=admin_user.id,
            decision=review_data.decision,
            notes=review_data.notes
        )
        
        return {
            "message": "Upload reviewed successfully",
            "upload_id": upload_id,
            "decision": review_data.decision,
            "reviewed_by": admin_user.username,
            "reviewed_at": updated_upload.reviewed_at
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Review failed: {str(e)}")

@router.get("/users")
async def get_all_users(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100)
):
    """Get all users for admin management"""
    users = db.query(User).offset(skip).limit(limit).all()
    
    user_list = []
    for user in users:
        # Get user upload stats
        user_uploads = db.query(UserUpload).filter(UserUpload.user_id == user.id).count()
        flagged_uploads = db.query(UserUpload).filter(
            UserUpload.user_id == user.id,
            UserUpload.ml_risk_level == "critical"
        ).count()
        
        user_list.append({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
            "is_active": user.is_active,
            "created_at": user.created_at,
            "last_login": user.last_login,
            "total_uploads": user_uploads,
            "flagged_uploads": flagged_uploads
        })
    
    return {"users": user_list, "total": len(user_list)}

@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: int,
    is_active: bool,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update user active status"""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.role == UserRole.ADMIN and not is_active:
        raise HTTPException(status_code=400, detail="Cannot deactivate admin users")
    
    user.is_active = is_active
    db.commit()
    
    return {
        "message": f"User {'activated' if is_active else 'deactivated'} successfully",
        "user_id": user_id,
        "is_active": is_active
    }

@router.get("/reports/fraud-analysis")
async def get_fraud_analysis_report(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get fraud analysis report"""
    # Get ML prediction statistics
    total_analyzed = db.query(UserUpload).filter(UserUpload.ml_prediction.isnot(None)).count()
    safe_count = db.query(UserUpload).filter(UserUpload.ml_prediction == "safe").count()
    suspicious_count = db.query(UserUpload).filter(UserUpload.ml_prediction == "suspicious").count()
    fraudulent_count = db.query(UserUpload).filter(UserUpload.ml_prediction == "fraudulent").count()
    
    # Get risk level distribution
    low_risk = db.query(UserUpload).filter(UserUpload.ml_risk_level == "low").count()
    medium_risk = db.query(UserUpload).filter(UserUpload.ml_risk_level == "medium").count()
    high_risk = db.query(UserUpload).filter(UserUpload.ml_risk_level == "high").count()
    critical_risk = db.query(UserUpload).filter(UserUpload.ml_risk_level == "critical").count()
    
    # Get recent high-risk uploads
    high_risk_uploads = db.query(UserUpload).filter(
        UserUpload.ml_risk_level.in_(["high", "critical"])
    ).order_by(UserUpload.created_at.desc()).limit(10).all()
    
    high_risk_data = []
    for upload in high_risk_uploads:
        high_risk_data.append({
            "id": upload.id,
            "title": upload.title,
            "username": upload.user.username,
            "ml_prediction": upload.ml_prediction,
            "ml_risk_level": upload.ml_risk_level,
            "ml_confidence": upload.ml_confidence,
            "created_at": upload.created_at
        })
    
    return {
        "total_analyzed": total_analyzed,
        "prediction_distribution": {
            "safe": safe_count,
            "suspicious": suspicious_count,
            "fraudulent": fraudulent_count
        },
        "risk_distribution": {
            "low": low_risk,
            "medium": medium_risk,
            "high": high_risk,
            "critical": critical_risk
        },
        "fraud_rate": round((fraudulent_count / total_analyzed * 100) if total_analyzed > 0 else 0, 2),
        "high_risk_uploads": high_risk_data
    }
