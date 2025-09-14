"""
Test routes for MongoDB operations
Example API for inserting and reading data
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import random
import string

from database.mongo import (
    get_scam_attempts_collection,
    get_reports_collection,
    get_users_collection,
    check_mongo_health,
    get_collection_stats
)

router = APIRouter()

# Pydantic models for request/response
class ScamAttemptCreate(BaseModel):
    type: str
    sender: Optional[str] = None
    content: str
    risk_score: float
    risk_level: str
    highlighted_indicators: List[str] = []
    recommendation: str
    confidence: float

class ScamAttemptResponse(BaseModel):
    id: str
    type: str
    sender: Optional[str]
    content: str
    risk_score: float
    risk_level: str
    highlighted_indicators: List[str]
    recommendation: str
    confidence: float
    created_at: datetime

class ReportCreate(BaseModel):
    user_input: str
    channel: str
    sender_info: Optional[str] = None
    incident_type: Optional[str] = None
    severity: str = "Medium"
    status: str = "pending"

class UserCreate(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None
    is_active: bool = True

@router.post("/test/insert")
async def insert_dummy_data():
    """
    Insert dummy data into scam_attempts collection
    Creates sample scam attempts for testing
    """
    try:
        scam_collection = await get_scam_attempts_collection()
        
        if scam_collection is None:
            raise HTTPException(
                status_code=503, 
                detail="MongoDB not available. Please ensure MongoDB is running or set MONGO_URI environment variable."
            )
        
        # Sample scam attempts data
        dummy_attempts = [
            {
                "type": "text",
                "sender": "noreply@bank-security.com",
                "content": "URGENT: Your account will be suspended in 24 hours. Click here to verify: https://fake-bank-link.com",
                "risk_score": 95.0,
                "risk_level": "High",
                "highlighted_indicators": ["URGENT", "suspended", "click here", "verify"],
                "recommendation": "This is a phishing attempt. Do not click the link or provide any personal information.",
                "confidence": 0.95,
                "created_at": datetime.now()
            },
            {
                "type": "email",
                "sender": "support@amazon-security.org",
                "content": "Your Amazon account has unusual activity. Please verify your identity by clicking this link immediately.",
                "risk_score": 78.0,
                "risk_level": "High",
                "highlighted_indicators": ["unusual activity", "verify identity", "immediately"],
                "recommendation": "Suspicious message detected. Contact Amazon directly through their official website.",
                "confidence": 0.78,
                "created_at": datetime.now()
            },
            {
                "type": "text",
                "sender": "legitimate@company.com",
                "content": "Thank you for your recent purchase. Your order #12345 has been shipped and will arrive in 3-5 business days.",
                "risk_score": 15.0,
                "risk_level": "Low",
                "highlighted_indicators": [],
                "recommendation": "This appears to be a legitimate message. No action required.",
                "confidence": 0.85,
                "created_at": datetime.now()
            },
            {
                "type": "phone",
                "sender": "+1-555-0123",
                "content": "Audio call transcript: 'This is your bank calling about suspicious activity on your account. Please provide your PIN number to verify your identity.'",
                "risk_score": 88.0,
                "risk_level": "High",
                "highlighted_indicators": ["suspicious activity", "PIN number", "verify identity"],
                "recommendation": "This is likely a scam call. Hang up and contact your bank directly using their official number.",
                "confidence": 0.88,
                "created_at": datetime.now()
            },
            {
                "type": "video",
                "sender": "unknown@messaging-app.com",
                "content": "Video message: Person claiming to be a friend asking for money urgently due to an emergency.",
                "risk_score": 72.0,
                "risk_level": "Medium",
                "highlighted_indicators": ["urgent", "money", "emergency"],
                "recommendation": "Verify the person's identity through other means before sending money.",
                "confidence": 0.72,
                "created_at": datetime.now()
            }
        ]
        
        # Insert dummy data
        result = await scam_collection.insert_many(dummy_attempts)
        
        return {
            "message": "Dummy data inserted successfully",
            "inserted_count": len(result.inserted_ids),
            "inserted_ids": [str(id) for id in result.inserted_ids]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error inserting dummy data: {str(e)}")

@router.get("/test/all")
async def get_all_scam_attempts():
    """
    Return all scam attempts as JSON
    """
    try:
        scam_collection = await get_scam_attempts_collection()
        
        if scam_collection is None:
            raise HTTPException(
                status_code=503, 
                detail="MongoDB not available. Please ensure MongoDB is running or set MONGO_URI environment variable."
            )
        
        # Get all documents
        cursor = scam_collection.find({})
        attempts = []
        
        async for document in cursor:
            # Convert ObjectId to string for JSON serialization
            document["id"] = str(document["_id"])
            del document["_id"]
            attempts.append(document)
        
        return {
            "total_count": len(attempts),
            "scam_attempts": attempts
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving scam attempts: {str(e)}")

@router.post("/test/insert-report")
async def insert_dummy_report(report: ReportCreate):
    """
    Insert a new report into the reports collection
    """
    try:
        reports_collection = await get_reports_collection()
        
        report_data = {
            **report.dict(),
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        result = await reports_collection.insert_one(report_data)
        
        return {
            "message": "Report inserted successfully",
            "report_id": str(result.inserted_id)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error inserting report: {str(e)}")

@router.post("/test/insert-user")
async def insert_dummy_user(user: UserCreate):
    """
    Insert a new user into the users collection
    """
    try:
        users_collection = await get_users_collection()
        
        user_data = {
            **user.dict(),
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        result = await users_collection.insert_one(user_data)
        
        return {
            "message": "User inserted successfully",
            "user_id": str(result.inserted_id)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error inserting user: {str(e)}")

@router.get("/test/reports")
async def get_all_reports():
    """
    Get all reports
    """
    try:
        reports_collection = await get_reports_collection()
        
        cursor = reports_collection.find({})
        reports = []
        
        async for document in cursor:
            document["id"] = str(document["_id"])
            del document["_id"]
            reports.append(document)
        
        return {
            "total_count": len(reports),
            "reports": reports
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving reports: {str(e)}")

@router.get("/test/users")
async def get_all_users():
    """
    Get all users
    """
    try:
        users_collection = await get_users_collection()
        
        cursor = users_collection.find({})
        users = []
        
        async for document in cursor:
            document["id"] = str(document["_id"])
            del document["_id"]
            users.append(document)
        
        return {
            "total_count": len(users),
            "users": users
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving users: {str(e)}")

@router.get("/test/stats")
async def get_database_stats():
    """
    Get database statistics
    """
    try:
        stats = await get_collection_stats()
        return {
            "message": "Database statistics",
            "collections": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting stats: {str(e)}")

@router.get("/test/health")
async def check_database_health():
    """
    Check database health
    """
    try:
        health = await check_mongo_health()
        return health
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking health: {str(e)}")

@router.delete("/test/clear")
async def clear_all_data():
    """
    Clear all data from all collections (for testing)
    """
    try:
        scam_collection = await get_scam_attempts_collection()
        reports_collection = await get_reports_collection()
        users_collection = await get_users_collection()
        
        # Clear all collections
        scam_result = await scam_collection.delete_many({})
        reports_result = await reports_collection.delete_many({})
        users_result = await users_collection.delete_many({})
        
        return {
            "message": "All data cleared successfully",
            "deleted_counts": {
                "scam_attempts": scam_result.deleted_count,
                "reports": reports_result.deleted_count,
                "users": users_result.deleted_count
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing data: {str(e)}")
