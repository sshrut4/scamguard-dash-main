"""
Database setup and operations for user uploads system
"""

from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
import os
import sys

# Add parent directory to path to import models
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models.user_uploads import Base, User, UserUpload, AdminAction, SystemStats, UserRole, UploadStatus, UploadType
from datetime import datetime
import hashlib

# Database configuration
DATABASE_URL = "sqlite:///./user_uploads.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_admin_user():
    """Initialize default admin user"""
    db = SessionLocal()
    try:
        # Check if admin already exists
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            # Create default admin user
            hashed_password = hashlib.sha256("admin123".encode()).hexdigest()
            admin_user = User(
                username="admin",
                email="admin@frauddetection.com",
                hashed_password=hashed_password,
                full_name="System Administrator",
                role=UserRole.ADMIN,
                is_active=True,
                created_at=datetime.utcnow()
            )
            db.add(admin_user)
            db.commit()
            print("Default admin user created: username=admin, password=admin123")
        else:
            print("Admin user already exists")
    except Exception as e:
        print(f"Error creating admin user: {e}")
        db.rollback()
    finally:
        db.close()

def create_sample_user():
    """Create a sample regular user for testing"""
    db = SessionLocal()
    try:
        # Check if user already exists
        user = db.query(User).filter(User.username == "testuser").first()
        if not user:
            hashed_password = hashlib.sha256("user123".encode()).hexdigest()
            test_user = User(
                username="testuser",
                email="user@test.com",
                hashed_password=hashed_password,
                full_name="Test User",
                role=UserRole.USER,
                is_active=True,
                created_at=datetime.utcnow()
            )
            db.add(test_user)
            db.commit()
            print("Sample user created: username=testuser, password=user123")
        else:
            print("Test user already exists")
    except Exception as e:
        print(f"Error creating test user: {e}")
        db.rollback()
    finally:
        db.close()

def get_user_by_username(db: Session, username: str):
    """Get user by username"""
    return db.query(User).filter(User.username == username).first()

def get_user_by_email(db: Session, email: str):
    """Get user by email"""
    return db.query(User).filter(User.email == email).first()

def create_user(db: Session, username: str, email: str, password: str, full_name: str = None):
    """Create a new user"""
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    user = User(
        username=username,
        email=email,
        hashed_password=hashed_password,
        full_name=full_name,
        role=UserRole.USER,
        is_active=True,
        created_at=datetime.utcnow()
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password"""
    return hashlib.sha256(plain_password.encode()).hexdigest() == hashed_password

def create_upload(db: Session, user_id: int, title: str, description: str, 
                 upload_type: UploadType, text_content: str = None, 
                 file_name: str = None, file_path: str = None, 
                 file_size: int = None, mime_type: str = None):
    """Create a new upload record"""
    upload = UserUpload(
        user_id=user_id,
        title=title,
        description=description,
        upload_type=upload_type,
        text_content=text_content,
        file_name=file_name,
        file_path=file_path,
        file_size=file_size,
        mime_type=mime_type,
        status=UploadStatus.PENDING,
        created_at=datetime.utcnow()
    )
    db.add(upload)
    db.commit()
    db.refresh(upload)
    return upload

def get_uploads_by_user(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    """Get uploads by user"""
    return db.query(UserUpload).filter(UserUpload.user_id == user_id).offset(skip).limit(limit).all()

def get_all_uploads(db: Session, skip: int = 0, limit: int = 100):
    """Get all uploads (for admin)"""
    return db.query(UserUpload).offset(skip).limit(limit).all()

def get_uploads_by_status(db: Session, status: UploadStatus, skip: int = 0, limit: int = 100):
    """Get uploads by status"""
    return db.query(UserUpload).filter(UserUpload.status == status).offset(skip).limit(limit).all()

def update_upload_ml_analysis(db: Session, upload_id: int, prediction: str, 
                             confidence: float, risk_level: str):
    """Update upload with ML analysis results"""
    upload = db.query(UserUpload).filter(UserUpload.id == upload_id).first()
    if upload:
        upload.ml_prediction = prediction
        upload.ml_confidence = str(confidence)
        upload.ml_risk_level = risk_level
        upload.ml_analysis_date = datetime.utcnow()
        upload.status = UploadStatus.COMPLETED
        db.commit()
        db.refresh(upload)
    return upload

def admin_review_upload(db: Session, upload_id: int, admin_id: int, 
                       decision: str, notes: str = None):
    """Admin review of upload"""
    upload = db.query(UserUpload).filter(UserUpload.id == upload_id).first()
    if upload:
        upload.admin_reviewed = True
        upload.admin_decision = decision
        upload.admin_notes = notes
        upload.reviewed_by = admin_id
        upload.reviewed_at = datetime.utcnow()
        db.commit()
        
        # Log admin action
        action = AdminAction(
            admin_id=admin_id,
            upload_id=upload_id,
            action_type="review",
            action_description=f"Admin review: {decision}",
            previous_status=upload.status.value,
            new_status=decision,
            created_at=datetime.utcnow()
        )
        db.add(action)
        db.commit()
        db.refresh(upload)
    return upload

def get_system_stats(db: Session):
    """Get system statistics"""
    total_uploads = db.query(UserUpload).count()
    pending_uploads = db.query(UserUpload).filter(UserUpload.status == UploadStatus.PENDING).count()
    processed_uploads = db.query(UserUpload).filter(UserUpload.status == UploadStatus.COMPLETED).count()
    flagged_uploads = db.query(UserUpload).filter(UserUpload.status == UploadStatus.FLAGGED).count()
    
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    
    # ML prediction stats
    safe_predictions = db.query(UserUpload).filter(UserUpload.ml_prediction == "safe").count()
    suspicious_predictions = db.query(UserUpload).filter(UserUpload.ml_prediction == "suspicious").count()
    fraudulent_predictions = db.query(UserUpload).filter(UserUpload.ml_prediction == "fraudulent").count()
    
    return {
        "total_uploads": total_uploads,
        "pending_uploads": pending_uploads,
        "processed_uploads": processed_uploads,
        "flagged_uploads": flagged_uploads,
        "total_users": total_users,
        "active_users": active_users,
        "safe_predictions": safe_predictions,
        "suspicious_predictions": suspicious_predictions,
        "fraudulent_predictions": fraudulent_predictions
    }

def initialize_database():
    """Initialize the complete database system"""
    print("Initializing user uploads database...")
    create_tables()
    init_admin_user()
    create_sample_user()
    print("Database initialization complete!")

if __name__ == "__main__":
    initialize_database()
