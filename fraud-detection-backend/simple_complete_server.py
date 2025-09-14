"""
Simple Complete Server without complex imports
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Enum as SQLEnum, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from pydantic import BaseModel
from typing import List, Optional
import os
import shutil
from datetime import datetime
import hashlib
import enum
import joblib
import re

# Database setup
DATABASE_URL = "sqlite:///./user_uploads.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Enums
class UserRole(enum.Enum):
    USER = "user"
    ADMIN = "admin"

class UploadStatus(enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"

class UploadType(enum.Enum):
    TEXT = "text"
    FILE = "file"

# Database Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(SQLEnum(UserRole), default=UserRole.USER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    uploads = relationship("UserUpload", back_populates="user")

class UserUpload(Base):
    __tablename__ = "user_uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    upload_type = Column(SQLEnum(UploadType), nullable=False)
    file_name = Column(String(255))
    file_path = Column(String(500))
    text_content = Column(Text)
    status = Column(SQLEnum(UploadStatus), default=UploadStatus.PENDING)
    ml_prediction = Column(String(50))
    ml_confidence = Column(String(10))
    ml_risk_level = Column(String(20))
    ml_analysis_date = Column(DateTime)
    admin_reviewed = Column(Boolean, default=False)
    admin_notes = Column(Text)
    admin_decision = Column(String(50))
    reviewed_by = Column(Integer, ForeignKey("users.id"))
    reviewed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="uploads", foreign_keys=[user_id])

# Create tables
Base.metadata.create_all(bind=engine)

# FastAPI setup
app = FastAPI(
    title="Complete Fraud Detection System",
    description="User uploads with ML analysis and admin dashboard",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

class AdminReview(BaseModel):
    decision: str
    notes: Optional[str] = None

# Global variables
active_tokens = {}
model = None
vectorizer = None
model_loaded = False

# ML Functions
def preprocess_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    return text.strip()

def load_ml_models():
    global model, vectorizer, model_loaded
    try:
        model_path = os.path.join('ai_ml', 'fraud_model.pkl')
        vectorizer_path = os.path.join('ai_ml', 'vectorizer.pkl')
        
        if os.path.exists(model_path) and os.path.exists(vectorizer_path):
            model = joblib.load(model_path)
            vectorizer = joblib.load(vectorizer_path)
            model_loaded = True
            print("ML models loaded successfully!")
        else:
            print("ML model files not found")
    except Exception as e:
        print(f"Error loading ML models: {e}")

def predict_fraud(text: str):
    if not model_loaded:
        return None
    
    try:
        processed_text = preprocess_text(text)
        text_vectorized = vectorizer.transform([processed_text])
        prediction = model.predict(text_vectorized)[0]
        probabilities = model.predict_proba(text_vectorized)[0]
        confidence = float(max(probabilities))
        
        if prediction == 'fraudulent':
            risk_level = 'critical' if confidence >= 0.9 else 'high'
        elif prediction == 'suspicious':
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        return {
            'prediction': prediction,
            'confidence': confidence,
            'risk_level': risk_level
        }
    except Exception as e:
        print(f"ML prediction error: {e}")
        return None

# Database functions
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_default_users():
    db = SessionLocal()
    try:
        # Create admin user
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin_user = User(
                username="admin",
                email="admin@example.com",
                hashed_password=hashlib.sha256("admin123".encode()).hexdigest(),
                full_name="Administrator",
                role=UserRole.ADMIN,
                is_active=True
            )
            db.add(admin_user)
        
        # Create test user
        user = db.query(User).filter(User.username == "testuser").first()
        if not user:
            test_user = User(
                username="testuser",
                email="test@example.com",
                hashed_password=hashlib.sha256("user123".encode()).hexdigest(),
                full_name="Test User",
                role=UserRole.USER,
                is_active=True
            )
            db.add(test_user)
        
        db.commit()
        print("Default users created")
    except Exception as e:
        print(f"Error creating users: {e}")
        db.rollback()
    finally:
        db.close()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    token = credentials.credentials
    if token not in active_tokens:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    username = active_tokens[token]
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user

def require_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# Routes
@app.on_event("startup")
async def startup_event():
    print("Starting complete fraud detection system...")
    create_default_users()
    load_ml_models()
    print("System ready!")

@app.get("/")
def home():
    return {
        "message": "🚀 Complete Fraud Detection System",
        "status": "active",
        "version": "2.0.0",
        "ml_loaded": model_loaded,
        "demo_accounts": {
            "user": {"username": "testuser", "password": "user123"},
            "admin": {"username": "admin", "password": "admin123"}
        }
    }

# User Authentication
@app.post("/users/register")
async def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashlib.sha256(user_data.password.encode()).hexdigest(),
        full_name=user_data.full_name,
        role=UserRole.USER,
        is_active=True
    )
    db.add(user)
    db.commit()
    return {"message": "User created successfully", "user_id": user.id}

@app.post("/users/login")
async def login_user(login_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == login_data.username).first()
    if not user or hashlib.sha256(login_data.password.encode()).hexdigest() != user.hashed_password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Account deactivated")
    
    token = f"token_{user.id}_{datetime.now().timestamp()}"
    active_tokens[token] = user.username
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role.value,
            "full_name": user.full_name
        }
    }

# User Uploads
@app.post("/users/upload/text")
async def upload_text(
    text_data: TextUpload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    upload = UserUpload(
        user_id=current_user.id,
        title=text_data.title,
        description=text_data.description,
        upload_type=UploadType.TEXT,
        text_content=text_data.text_content,
        status=UploadStatus.PENDING
    )
    db.add(upload)
    db.commit()
    
    # Run ML analysis
    ml_result = predict_fraud(text_data.text_content)
    if ml_result:
        upload.ml_prediction = ml_result['prediction']
        upload.ml_confidence = str(ml_result['confidence'])
        upload.ml_risk_level = ml_result['risk_level']
        upload.ml_analysis_date = datetime.utcnow()
        upload.status = UploadStatus.COMPLETED
        db.commit()
    
    return {"message": "Text uploaded successfully", "upload_id": upload.id}

@app.post("/users/upload/file")
async def upload_file(
    title: str = Form(...),
    description: str = Form(None),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Save file
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"{current_user.id}_{datetime.now().timestamp()}_{file.filename}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    upload = UserUpload(
        user_id=current_user.id,
        title=title,
        description=description,
        upload_type=UploadType.FILE,
        file_name=file.filename,
        file_path=file_path,
        status=UploadStatus.COMPLETED
    )
    db.add(upload)
    db.commit()
    
    return {"message": "File uploaded successfully", "upload_id": upload.id}

@app.get("/users/uploads")
async def get_user_uploads(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    uploads = db.query(UserUpload).filter(UserUpload.user_id == current_user.id).all()
    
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
            "created_at": upload.created_at.isoformat(),
            "file_name": upload.file_name
        })
    
    return {"uploads": upload_list, "total": len(upload_list)}

# Admin Routes
@app.get("/admin/dashboard/stats")
async def get_dashboard_stats(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    total_uploads = db.query(UserUpload).count()
    pending_uploads = db.query(UserUpload).filter(UserUpload.status == UploadStatus.PENDING).count()
    processed_uploads = db.query(UserUpload).filter(UserUpload.status == UploadStatus.COMPLETED).count()
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    
    safe_predictions = db.query(UserUpload).filter(UserUpload.ml_prediction == "safe").count()
    suspicious_predictions = db.query(UserUpload).filter(UserUpload.ml_prediction == "suspicious").count()
    fraudulent_predictions = db.query(UserUpload).filter(UserUpload.ml_prediction == "fraudulent").count()
    pending_reviews = db.query(UserUpload).filter(UserUpload.admin_reviewed == False).count()
    
    recent_uploads = db.query(UserUpload).order_by(UserUpload.created_at.desc()).limit(5).all()
    recent_uploads_data = []
    for upload in recent_uploads:
        recent_uploads_data.append({
            "id": upload.id,
            "title": upload.title,
            "username": upload.user.username,
            "upload_type": upload.upload_type.value,
            "ml_prediction": upload.ml_prediction or "unknown",
            "created_at": upload.created_at.isoformat()
        })
    
    return {
        "total_uploads": total_uploads,
        "pending_uploads": pending_uploads,
        "processed_uploads": processed_uploads,
        "flagged_uploads": 0,
        "total_users": total_users,
        "active_users": active_users,
        "safe_predictions": safe_predictions,
        "suspicious_predictions": suspicious_predictions,
        "fraudulent_predictions": fraudulent_predictions,
        "pending_reviews": pending_reviews,
        "recent_uploads": recent_uploads_data
    }

@app.get("/admin/uploads")
async def get_all_uploads(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    uploads = db.query(UserUpload).order_by(UserUpload.created_at.desc()).limit(50).all()
    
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
            "created_at": upload.created_at.isoformat()
        })
    
    return {"uploads": upload_list, "total": len(upload_list)}

@app.get("/admin/uploads/{upload_id}")
async def get_upload_details(
    upload_id: int,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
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
        "ml_prediction": upload.ml_prediction,
        "ml_confidence": upload.ml_confidence,
        "ml_risk_level": upload.ml_risk_level,
        "ml_analysis_date": upload.ml_analysis_date.isoformat() if upload.ml_analysis_date else None,
        "admin_reviewed": upload.admin_reviewed,
        "admin_decision": upload.admin_decision,
        "admin_notes": upload.admin_notes,
        "reviewed_by": upload.reviewed_by,
        "reviewed_at": upload.reviewed_at.isoformat() if upload.reviewed_at else None,
        "created_at": upload.created_at.isoformat(),
        "updated_at": upload.updated_at.isoformat()
    }

@app.post("/admin/uploads/{upload_id}/review")
async def review_upload(
    upload_id: int,
    review_data: AdminReview,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    upload = db.query(UserUpload).filter(UserUpload.id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    
    upload.admin_reviewed = True
    upload.admin_decision = review_data.decision
    upload.admin_notes = review_data.notes
    upload.reviewed_by = admin_user.id
    upload.reviewed_at = datetime.utcnow()
    
    db.commit()
    
    return {
        "message": "Upload reviewed successfully",
        "upload_id": upload_id,
        "decision": review_data.decision
    }

@app.get("/admin/users")
async def get_all_users(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    users = db.query(User).all()
    
    user_list = []
    for user in users:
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
            "created_at": user.created_at.isoformat(),
            "total_uploads": user_uploads,
            "flagged_uploads": flagged_uploads
        })
    
    return {"users": user_list, "total": len(user_list)}

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Complete fraud detection system running",
        "ml_loaded": model_loaded
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
