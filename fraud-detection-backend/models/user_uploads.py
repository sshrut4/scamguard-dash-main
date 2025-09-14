"""
Database models for user uploads and admin management
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Enum, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class UserRole(enum.Enum):
    USER = "user"
    ADMIN = "admin"
    MODERATOR = "moderator"

class UploadStatus(enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    FLAGGED = "flagged"

class UploadType(enum.Enum):
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    DOCUMENT = "document"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(Enum(UserRole), default=UserRole.USER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Relationship to uploads
    uploads = relationship("UserUpload", back_populates="user")

class UserUpload(Base):
    __tablename__ = "user_uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Upload metadata
    title = Column(String(200), nullable=False)
    description = Column(Text)
    upload_type = Column(Enum(UploadType), nullable=False)
    file_name = Column(String(255))
    file_path = Column(String(500))
    file_size = Column(Integer)  # in bytes
    mime_type = Column(String(100))
    
    # Content data
    text_content = Column(Text)  # For text uploads or extracted text
    
    # Processing status
    status = Column(Enum(UploadStatus), default=UploadStatus.PENDING)
    processing_notes = Column(Text)
    
    # ML Analysis results
    ml_prediction = Column(String(50))  # safe, suspicious, fraudulent
    ml_confidence = Column(String(10))  # confidence score as string
    ml_risk_level = Column(String(20))  # low, medium, high, critical
    ml_analysis_date = Column(DateTime)
    
    # Admin review
    admin_reviewed = Column(Boolean, default=False)
    admin_notes = Column(Text)
    admin_decision = Column(String(50))  # approved, rejected, flagged
    reviewed_by = Column(Integer, ForeignKey("users.id"))
    reviewed_at = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="uploads", foreign_keys=[user_id])
    reviewer = relationship("User", foreign_keys=[reviewed_by], overlaps="user")

class AdminAction(Base):
    __tablename__ = "admin_actions"
    
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    upload_id = Column(Integer, ForeignKey("user_uploads.id"), nullable=False)
    
    action_type = Column(String(50), nullable=False)  # review, approve, reject, flag, delete
    action_description = Column(Text)
    previous_status = Column(String(50))
    new_status = Column(String(50))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    admin = relationship("User")
    upload = relationship("UserUpload")

class SystemStats(Base):
    __tablename__ = "system_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.utcnow)
    
    # Upload statistics
    total_uploads = Column(Integer, default=0)
    pending_uploads = Column(Integer, default=0)
    processed_uploads = Column(Integer, default=0)
    flagged_uploads = Column(Integer, default=0)
    
    # User statistics
    total_users = Column(Integer, default=0)
    active_users = Column(Integer, default=0)
    new_users_today = Column(Integer, default=0)
    
    # ML Analysis statistics
    safe_predictions = Column(Integer, default=0)
    suspicious_predictions = Column(Integer, default=0)
    fraudulent_predictions = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
