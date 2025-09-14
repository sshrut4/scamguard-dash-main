"""
Optional mock data seeding for MongoDB
"""

from datetime import datetime
from database.mongo import (
    get_scam_attempts_collection,
    get_reports_collection,
    get_users_collection
)

async def seed_mock_data():
    """
    Seed the database with mock data for testing
    """
    try:
        # Get collections
        scam_collection = await get_scam_attempts_collection()
        reports_collection = await get_reports_collection()
        users_collection = await get_users_collection()
        
        # Clear existing data
        await scam_collection.delete_many({})
        await reports_collection.delete_many({})
        await users_collection.delete_many({})
        
        # Seed scam attempts
        scam_attempts = [
            {
                "type": "text",
                "sender": "noreply@bank-security.com",
                "content": "URGENT: Your account will be suspended in 24 hours. Click here to verify!",
                "risk_score": 95.0,
                "risk_level": "High",
                "highlighted_indicators": ["URGENT", "suspended", "click here"],
                "recommendation": "This is a phishing attempt. Do not click the link.",
                "confidence": 0.95,
                "created_at": datetime.now()
            },
            {
                "type": "email",
                "sender": "support@amazon-security.org",
                "content": "Your Amazon account has unusual activity. Please verify your identity.",
                "risk_score": 78.0,
                "risk_level": "High",
                "highlighted_indicators": ["unusual activity", "verify identity"],
                "recommendation": "Contact Amazon directly through their official website.",
                "confidence": 0.78,
                "created_at": datetime.now()
            }
        ]
        
        # Seed reports
        reports = [
            {
                "user_input": "Received a suspicious call asking for my PIN number",
                "channel": "phone",
                "sender_info": "Unknown caller",
                "incident_type": "voice_spoofing",
                "severity": "High",
                "status": "pending",
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
        ]
        
        # Seed users
        users = [
            {
                "username": "admin",
                "email": "admin@frauddetection.com",
                "full_name": "System Administrator",
                "is_active": True,
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
        ]
        
        # Insert data
        await scam_collection.insert_many(scam_attempts)
        await reports_collection.insert_many(reports)
        await users_collection.insert_many(users)
        
        print("✅ Mock data seeded successfully")
        
    except Exception as e:
        print(f"❌ Error seeding mock data: {e}")
        raise
