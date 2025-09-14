import json
import os
from typing import Optional, List, Dict, Any
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class SafetyDatabase:
    def __init__(self):
        self.mongo_client = None
        self.db = None
        self.collection = None
        self.use_mongodb = False
        self.json_file_path = "safety_data.json"
        
        # Try MongoDB first, fallback to JSON
        self._try_mongodb_connection()
        
        if not self.use_mongodb:
            self._initialize_json_storage()
    
    def _try_mongodb_connection(self):
        """Attempt to connect to MongoDB"""
        try:
            self.mongo_client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
            self.mongo_client.admin.command('ping')
            self.db = self.mongo_client.cyber_safety
            self.collection = self.db.safety_data
            self.use_mongodb = True
            logger.info("Successfully connected to MongoDB for cyber safety")
        except ConnectionFailure:
            logger.warning("MongoDB connection failed. Using JSON storage for cyber safety.")
            self.use_mongodb = False
        except Exception as e:
            logger.warning(f"MongoDB connection error: {e}. Using JSON storage.")
            self.use_mongodb = False
    
    def _initialize_json_storage(self):
        """Initialize JSON file storage with sample data"""
        if not os.path.exists(self.json_file_path):
            sample_data = {
                "tips": [
                    {
                        "id": "tip_001",
                        "category": "Banking Safety",
                        "title": "Never Share OTP",
                        "description": "Banks will never ask for OTP over phone or email. Never share your OTP with anyone.",
                        "icon": "shield-check",
                        "priority": "high",
                        "created_at": datetime.now().isoformat()
                    },
                    {
                        "id": "tip_002",
                        "category": "Email Safety",
                        "title": "Verify URLs Before Clicking",
                        "description": "Always hover over links to check the actual URL before clicking. Look for suspicious domains.",
                        "icon": "link",
                        "priority": "high",
                        "created_at": datetime.now().isoformat()
                    },
                    {
                        "id": "tip_003",
                        "category": "Social Media Safety",
                        "title": "Use Strong Privacy Settings",
                        "description": "Keep your social media profiles private and limit information visible to strangers.",
                        "icon": "lock",
                        "priority": "medium",
                        "created_at": datetime.now().isoformat()
                    },
                    {
                        "id": "tip_004",
                        "category": "Call Scams",
                        "title": "Verify Caller Identity",
                        "description": "If someone claims to be from your bank or government, hang up and call the official number to verify.",
                        "icon": "phone-off",
                        "priority": "high",
                        "created_at": datetime.now().isoformat()
                    },
                    {
                        "id": "tip_005",
                        "category": "Deepfake Awareness",
                        "title": "Be Skeptical of Video Calls",
                        "description": "Deepfake technology can create fake video calls. Verify identity through multiple channels.",
                        "icon": "video-off",
                        "priority": "medium",
                        "created_at": datetime.now().isoformat()
                    }
                ],
                "laws": [
                    {
                        "id": "law_001",
                        "country": "India",
                        "law_name": "Information Technology Act, 2000",
                        "section": "Section 66D",
                        "description": "Punishment for cheating by personation by using computer resource",
                        "punishment": "Imprisonment up to 3 years and fine up to ₹1 lakh",
                        "fine_amount": "₹1,00,000",
                        "imprisonment": "3 years"
                    },
                    {
                        "id": "law_002",
                        "country": "USA",
                        "law_name": "Wire Fraud Act",
                        "section": "18 U.S.C. § 1343",
                        "description": "Fraud by wire, radio, or television",
                        "punishment": "Fine and imprisonment up to 20 years",
                        "fine_amount": "$250,000",
                        "imprisonment": "20 years"
                    },
                    {
                        "id": "law_003",
                        "country": "UK",
                        "law_name": "Fraud Act 2006",
                        "section": "Section 1",
                        "description": "General fraud offence",
                        "punishment": "Imprisonment up to 10 years and unlimited fine",
                        "fine_amount": "Unlimited",
                        "imprisonment": "10 years"
                    }
                ],
                "quiz": [
                    {
                        "id": "q_001",
                        "question": "What should you do if you receive a call asking for your bank OTP?",
                        "options": [
                            "Share the OTP immediately",
                            "Ask for their employee ID first",
                            "Hang up and call your bank directly",
                            "Share only the first 3 digits"
                        ],
                        "correct_answer": 2,
                        "explanation": "Banks never ask for OTP over phone. Always hang up and call the official bank number to verify.",
                        "category": "Banking Safety",
                        "difficulty": "easy"
                    },
                    {
                        "id": "q_002",
                        "question": "How can you identify a phishing email?",
                        "options": [
                            "It has perfect grammar",
                            "It creates urgency and asks for personal info",
                            "It comes from a known sender",
                            "It has no attachments"
                        ],
                        "correct_answer": 1,
                        "explanation": "Phishing emails often create false urgency and ask for sensitive information. Always verify through official channels.",
                        "category": "Email Safety",
                        "difficulty": "medium"
                    },
                    {
                        "id": "q_003",
                        "question": "What is the safest way to verify a suspicious video call?",
                        "options": [
                            "Ask them personal questions",
                            "Trust the video quality",
                            "Use multiple verification methods",
                            "Check their background"
                        ],
                        "correct_answer": 2,
                        "explanation": "With deepfake technology, use multiple verification methods like calling back, asking for ID, or meeting in person.",
                        "category": "Deepfake Awareness",
                        "difficulty": "hard"
                    }
                ],
                "alerts": [
                    {
                        "id": "alert_001",
                        "title": "New Phishing Campaign Alert",
                        "message": "Be aware of fake bank emails asking for account verification. Always check sender authenticity.",
                        "alert_type": "warning",
                        "active": True,
                        "created_at": datetime.now().isoformat()
                    }
                ]
            }
            
            with open(self.json_file_path, 'w') as f:
                json.dump(sample_data, f, indent=2)
        
        logger.info("Using JSON file storage for cyber safety data")
    
    def _load_json_data(self) -> Dict[str, Any]:
        """Load data from JSON file"""
        try:
            with open(self.json_file_path, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"tips": [], "laws": [], "quiz": [], "alerts": []}
    
    def get_tips(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get safety tips, optionally filtered by category"""
        if self.use_mongodb:
            try:
                query = {"type": "tip"}
                if category:
                    query["category"] = category
                return list(self.collection.find(query))
            except Exception as e:
                logger.error(f"MongoDB query error: {e}")
                self.use_mongodb = False
                return self._get_json_tips(category)
        else:
            return self._get_json_tips(category)
    
    def _get_json_tips(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get tips from JSON file"""
        data = self._load_json_data()
        tips = data.get("tips", [])
        if category:
            tips = [tip for tip in tips if tip.get("category") == category]
        return tips
    
    def get_laws(self, country: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get cyber laws, optionally filtered by country"""
        if self.use_mongodb:
            try:
                query = {"type": "law"}
                if country:
                    query["country"] = country
                return list(self.collection.find(query))
            except Exception as e:
                logger.error(f"MongoDB query error: {e}")
                self.use_mongodb = False
                return self._get_json_laws(country)
        else:
            return self._get_json_laws(country)
    
    def _get_json_laws(self, country: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get laws from JSON file"""
        data = self._load_json_data()
        laws = data.get("laws", [])
        if country:
            laws = [law for law in laws if law.get("country") == country]
        return laws
    
    def get_quiz_questions(self, category: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Get quiz questions, optionally filtered by category"""
        if self.use_mongodb:
            try:
                query = {"type": "quiz"}
                if category:
                    query["category"] = category
                return list(self.collection.find(query).limit(limit))
            except Exception as e:
                logger.error(f"MongoDB query error: {e}")
                self.use_mongodb = False
                return self._get_json_quiz(category, limit)
        else:
            return self._get_json_quiz(category, limit)
    
    def _get_json_quiz(self, category: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Get quiz questions from JSON file"""
        data = self._load_json_data()
        questions = data.get("quiz", [])
        if category:
            questions = [q for q in questions if q.get("category") == category]
        return questions[:limit]
    
    def get_alerts(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get safety alerts"""
        if self.use_mongodb:
            try:
                query = {"type": "alert"}
                if active_only:
                    query["active"] = True
                return list(self.collection.find(query))
            except Exception as e:
                logger.error(f"MongoDB query error: {e}")
                self.use_mongodb = False
                return self._get_json_alerts(active_only)
        else:
            return self._get_json_alerts(active_only)
    
    def _get_json_alerts(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get alerts from JSON file"""
        data = self._load_json_data()
        alerts = data.get("alerts", [])
        if active_only:
            alerts = [alert for alert in alerts if alert.get("active", True)]
        return alerts

# Global database instance
safety_db = SafetyDatabase()
