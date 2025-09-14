"""
User authentication and upload routes
"""

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import os
import shutil
from datetime import datetime
import sys

# Add models to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from database.upload_db import get_db, get_user_by_username, create_user, verify_password, create_upload, get_uploads_by_user, update_upload_ml_analysis
from models.user_uploads import User, UserUpload, UploadType, UploadStatus
from ai_ml.predict import predict_risk

router = APIRouter()
security = HTTPBearer()

# Pydantic models
class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str

class TextUpload(BaseModel):
    title: str
    description: Optional[str] = None
    text_content: str

class UploadResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    upload_type: str
    status: str
    ml_prediction: Optional[str]
    ml_confidence: Optional[str]
    ml_risk_level: Optional[str]
    created_at: datetime

# Simple token storage (in production, use JWT or proper session management)
active_tokens = {}

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    """Get current authenticated user"""
    token = credentials.credentials
    if token not in active_tokens:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    username = active_tokens[token]
    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user

@router.post("/register")
async def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    if get_user_by_username(db, user_data.username):
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Create user
    try:
        user = create_user(db, user_data.username, user_data.email, user_data.password, user_data.full_name)
        return {"message": "User created successfully", "user_id": user.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")

@router.post("/login")
async def login_user(login_data: UserLogin, db: Session = Depends(get_db)):
    """Login user and return token"""
    user = get_user_by_username(db, login_data.username)
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Account is deactivated")
    
    # Generate simple token (in production, use JWT)
    token = f"token_{user.id}_{datetime.now().timestamp()}"
    active_tokens[token] = user.username
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value
        }
    }

@router.post("/upload/text")
async def upload_text(
    text_data: TextUpload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload text content for analysis"""
    try:
        # Create upload record
        upload = create_upload(
            db=db,
            user_id=current_user.id,
            title=text_data.title,
            description=text_data.description,
            upload_type=UploadType.TEXT,
            text_content=text_data.text_content
        )
        
        # Run ML analysis
        try:
            model_dir = os.path.join(os.path.dirname(__file__), '..', 'ai_ml')
            ml_result = predict_risk(text_data.text_content, model_dir)
            
            if 'error' not in ml_result:
                # Update upload with ML results
                update_upload_ml_analysis(
                    db=db,
                    upload_id=upload.id,
                    prediction=ml_result.get('prediction', 'unknown'),
                    confidence=ml_result.get('confidence', 0.0),
                    risk_level=ml_result.get('risk_level', 'unknown')
                )
        except Exception as ml_error:
            print(f"ML analysis failed: {ml_error}")
            # Continue without ML analysis
        
        return {
            "message": "Text uploaded successfully",
            "upload_id": upload.id,
            "status": upload.status.value
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.post("/upload/file")
async def upload_file(
    title: str = Form(...),
    description: str = Form(None),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload file for analysis"""
    try:
        # Create uploads directory if it doesn't exist
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        file_path = os.path.join(upload_dir, f"{current_user.id}_{datetime.now().timestamp()}_{file.filename}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Determine upload type based on file
        upload_type = UploadType.DOCUMENT
        if file.content_type:
            if file.content_type.startswith('image/'):
                upload_type = UploadType.IMAGE
            elif file.content_type.startswith('audio/'):
                upload_type = UploadType.AUDIO
            elif file.content_type.startswith('video/'):
                upload_type = UploadType.VIDEO
        
        # Create upload record
        upload = create_upload(
            db=db,
            user_id=current_user.id,
            title=title,
            description=description,
            upload_type=upload_type,
            file_name=file.filename,
            file_path=file_path,
            file_size=file.size if hasattr(file, 'size') else None,
            mime_type=file.content_type
        )
        
        return {
            "message": "File uploaded successfully",
            "upload_id": upload.id,
            "filename": file.filename,
            "status": upload.status.value
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@router.get("/uploads")
async def get_user_uploads(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's uploads"""
    uploads = get_uploads_by_user(db, current_user.id)
    
    upload_list = []
    for upload in uploads:
        upload_list.append({
            "id": upload.id,
            "title": upload.title,
            "description": upload.description,
            "upload_type": upload.upload_type.value,
            "status": upload.status.value,
            "ml_prediction": upload.ml_prediction,
            "ml_confidence": upload.ml_confidence,
            "ml_risk_level": upload.ml_risk_level,
            "created_at": upload.created_at,
            "file_name": upload.file_name
        })
    
    return {"uploads": upload_list, "total": len(upload_list)}

@router.get("/uploads/{upload_id}")
async def get_upload_details(
    upload_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get detailed upload information"""
    upload = db.query(UserUpload).filter(
        UserUpload.id == upload_id,
        UserUpload.user_id == current_user.id
    ).first()
    
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    
    return {
        "id": upload.id,
        "title": upload.title,
        "description": upload.description,
        "upload_type": upload.upload_type.value,
        "status": upload.status.value,
        "text_content": upload.text_content,
        "file_name": upload.file_name,
        "ml_prediction": upload.ml_prediction,
        "ml_confidence": upload.ml_confidence,
        "ml_risk_level": upload.ml_risk_level,
        "ml_analysis_date": upload.ml_analysis_date,
        "admin_reviewed": upload.admin_reviewed,
        "admin_decision": upload.admin_decision,
        "admin_notes": upload.admin_notes,
        "created_at": upload.created_at,
        "updated_at": upload.updated_at
    }

@router.get("/profile")
async def get_user_profile(current_user: User = Depends(get_current_user)):
    """Get user profile"""
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role.value,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at,
        "last_login": current_user.last_login
    }
