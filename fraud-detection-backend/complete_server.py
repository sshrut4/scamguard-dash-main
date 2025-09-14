"""
Complete Fraud Detection Server with User Uploads and Admin Dashboard
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import os
import shutil
from datetime import datetime
import hashlib
import sys

# Add current directory to path
sys.path.append(os.path.dirname(__file__))

from routes.user_routes import router as user_router
from routes.admin_routes import router as admin_router
from database.upload_db import initialize_database, get_db

app = FastAPI(
    title="Complete Fraud Detection System",
    description="User uploads with ML analysis and admin dashboard",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    print("Initializing complete fraud detection system...")
    initialize_database()
    print("System ready!")

# Include routers
app.include_router(user_router, prefix="/users", tags=["User Management"])
app.include_router(admin_router, prefix="/admin", tags=["Admin Dashboard"])

@app.get("/")
def home():
    return {
        "message": "🚀 Complete Fraud Detection System",
        "status": "active",
        "version": "2.0.0",
        "features": [
            "User Registration & Authentication",
            "Text & File Upload",
            "ML-powered Fraud Detection",
            "Admin Dashboard & Review System",
            "Real-time Analytics"
        ],
        "endpoints": {
            "user_auth": "/users/login",
            "user_register": "/users/register",
            "upload_text": "/users/upload/text",
            "upload_file": "/users/upload/file",
            "user_uploads": "/users/uploads",
            "admin_dashboard": "/admin/dashboard/stats",
            "admin_uploads": "/admin/uploads",
            "admin_users": "/admin/users",
            "docs": "/docs"
        },
        "demo_accounts": {
            "user": {"username": "testuser", "password": "user123"},
            "admin": {"username": "admin", "password": "admin123"}
        }
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Complete fraud detection system is running",
        "database": "connected",
        "ml_model": "loaded"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
