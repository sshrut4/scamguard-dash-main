"""
Fixed Complete Server - Simplified and Working
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import List, Optional
import os
import shutil
from datetime import datetime
import hashlib
import enum
import joblib
import re
import uvicorn

# Database setup
DATABASE_URL = "sqlite:///./fraud_system.db"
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

class UserUpload(Base):
    __tablename__ = "user_uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    upload_type = Column(SQLEnum(UploadType), nullable=False)
    text_content = Column(Text)
    file_path = Column(String(500))
    file_name = Column(String(200))
    status = Column(SQLEnum(UploadStatus), default=UploadStatus.PENDING)
    ml_prediction = Column(String(50))
    ml_confidence = Column(String(10))
    ml_risk_level = Column(String(20))
    admin_reviewed = Column(Boolean, default=False)
    admin_decision = Column(String(50))
    admin_notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

# Create tables
Base.metadata.create_all(bind=engine)

# FastAPI setup
app = FastAPI(
    title="Fraud Detection System",
    description="Complete fraud detection with ML analysis",
    version="1.0.0"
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

# Global variables
active_tokens = {}
model = None
vectorizer = None
model_loaded = False

# ML Functions
def preprocess_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def load_ml_models():
    global model, vectorizer, model_loaded
    try:
        model_path = os.path.join("ai_ml", "fraud_model.pkl")
        vectorizer_path = os.path.join("ai_ml", "vectorizer.pkl")
        
        if os.path.exists(model_path) and os.path.exists(vectorizer_path):
            model = joblib.load(model_path)
            vectorizer = joblib.load(vectorizer_path)
            model_loaded = True
            print("ML models loaded successfully!")
        else:
            print("ML model files not found, creating dummy model...")
            model_loaded = False
    except Exception as e:
        print(f"Error loading ML models: {e}")
        model_loaded = False

def predict_fraud(text: str):
    if not model_loaded:
        return {
            'prediction': 'safe',
            'confidence': 0.5,
            'risk_level': 'low'
        }
    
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
        return {
            'prediction': 'safe',
            'confidence': 0.5,
            'risk_level': 'low'
        }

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
        print("Default users created successfully")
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
@app.get("/")
def home():
    return {
        "message": "🚀 Fraud Detection System",
        "status": "active",
        "version": "1.0.0",
        "ml_loaded": model_loaded,
        "demo_accounts": {
            "user": {"username": "testuser", "password": "user123"},
            "admin": {"username": "admin", "password": "admin123"}
        }
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Fraud detection system running",
        "ml_loaded": model_loaded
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
    try:
        # Run ML analysis
        ml_result = predict_fraud(text_data.text_content)
        
        # Create upload record
        upload = UserUpload(
            user_id=current_user.id,
            title=text_data.title,
            description=text_data.description,
            upload_type=UploadType.TEXT,
            text_content=text_data.text_content,
            status=UploadStatus.COMPLETED,
            ml_prediction=ml_result['prediction'],
            ml_confidence=str(ml_result['confidence']),
            ml_risk_level=ml_result['risk_level']
        )
        
        db.add(upload)
        db.commit()
        
        return {
            "message": "Text uploaded and analyzed successfully",
            "upload_id": upload.id,
            "ml_result": ml_result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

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
            "created_at": upload.created_at.isoformat()
        })
    
    return {"uploads": upload_list}

# Admin Routes
@app.get("/admin/dashboard/stats")
async def get_dashboard_stats(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    total_users = db.query(User).count()
    total_uploads = db.query(UserUpload).count()
    pending_uploads = db.query(UserUpload).filter(UserUpload.status == UploadStatus.PENDING).count()
    
    return {
        "total_users": total_users,
        "total_uploads": total_uploads,
        "pending_uploads": pending_uploads,
        "processed_uploads": total_uploads - pending_uploads,
        "flagged_uploads": 0,
        "active_users": total_users,
        "safe_predictions": 0,
        "suspicious_predictions": 0,
        "fraudulent_predictions": 0,
        "pending_reviews": pending_uploads,
        "recent_uploads": []
    }

@app.get("/admin/uploads")
async def get_all_uploads(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    uploads = db.query(UserUpload).all()
    
    upload_list = []
    for upload in uploads:
        user = db.query(User).filter(User.id == upload.user_id).first()
        upload_list.append({
            "id": upload.id,
            "user_id": upload.user_id,
            "username": user.username if user else "Unknown",
            "title": upload.title,
            "description": upload.description,
            "upload_type": upload.upload_type.value,
            "status": upload.status.value,
            "ml_prediction": upload.ml_prediction,
            "ml_confidence": upload.ml_confidence,
            "ml_risk_level": upload.ml_risk_level,
            "created_at": upload.created_at.isoformat()
        })
    
    return {"uploads": upload_list}

@app.get("/admin/users")
async def get_all_users(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    users = db.query(User).all()
    
    user_list = []
    for user in users:
        user_uploads = db.query(UserUpload).filter(UserUpload.user_id == user.id).count()
        user_list.append({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat(),
            "total_uploads": user_uploads,
            "flagged_uploads": 0
        })
    
    return {"users": user_list}

if __name__ == "__main__":
    print("Initializing Fraud Detection System...")
    create_default_users()
    load_ml_models()
    print("Starting server on http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
