import json
import os
from typing import Optional, List, Dict, Any
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.mongo_client = None
        self.db = None
        self.collection = None
        self.use_mongodb = False
        self.json_file_path = "fraud_reports.json"
        
        # Try to connect to MongoDB first
        self._try_mongodb_connection()
        
        # If MongoDB fails, use JSON file storage
        if not self.use_mongodb:
            self._initialize_json_storage()
    
    def _try_mongodb_connection(self):
        """Attempt to connect to MongoDB"""
        try:
            # Try to connect to local MongoDB instance
            self.mongo_client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
            # Test the connection
            self.mongo_client.admin.command('ping')
            self.db = self.mongo_client.fraud_detection
            self.collection = self.db.fraud_reports
            self.use_mongodb = True
            logger.info("Successfully connected to MongoDB")
        except ConnectionFailure:
            logger.warning("MongoDB connection failed. Falling back to JSON storage.")
            self.use_mongodb = False
        except Exception as e:
            logger.warning(f"MongoDB connection error: {e}. Falling back to JSON storage.")
            self.use_mongodb = False
    
    def _initialize_json_storage(self):
        """Initialize JSON file storage"""
        if not os.path.exists(self.json_file_path):
            with open(self.json_file_path, 'w') as f:
                json.dump([], f)
        logger.info("Using JSON file storage for fraud reports")
    
    def _load_json_data(self) -> List[Dict[Any, Any]]:
        """Load data from JSON file"""
        try:
            with open(self.json_file_path, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_json_data(self, data: List[Dict[Any, Any]]):
        """Save data to JSON file"""
        with open(self.json_file_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def insert_report(self, report_data: Dict[Any, Any]) -> str:
        """Insert a fraud report into the database"""
        if self.use_mongodb:
            try:
                result = self.collection.insert_one(report_data)
                return str(result.inserted_id)
            except Exception as e:
                logger.error(f"MongoDB insert error: {e}")
                # Fall back to JSON storage
                self.use_mongodb = False
                return self._insert_json_report(report_data)
        else:
            return self._insert_json_report(report_data)
    
    def _insert_json_report(self, report_data: Dict[Any, Any]) -> str:
        """Insert report into JSON file"""
        data = self._load_json_data()
        data.append(report_data)
        self._save_json_data(data)
        return report_data.get('case_id', '')
    
    def get_report_by_case_id(self, case_id: str) -> Optional[Dict[Any, Any]]:
        """Retrieve a fraud report by case ID"""
        if self.use_mongodb:
            try:
                return self.collection.find_one({"case_id": case_id})
            except Exception as e:
                logger.error(f"MongoDB query error: {e}")
                # Fall back to JSON storage
                self.use_mongodb = False
                return self._get_json_report(case_id)
        else:
            return self._get_json_report(case_id)
    
    def _get_json_report(self, case_id: str) -> Optional[Dict[Any, Any]]:
        """Get report from JSON file"""
        data = self._load_json_data()
        for report in data:
            if report.get('case_id') == case_id:
                return report
        return None
    
    def get_all_reports(self) -> List[Dict[Any, Any]]:
        """Retrieve all fraud reports"""
        if self.use_mongodb:
            try:
                return list(self.collection.find())
            except Exception as e:
                logger.error(f"MongoDB query error: {e}")
                self.use_mongodb = False
                return self._load_json_data()
        else:
            return self._load_json_data()
    
    def update_report_status(self, case_id: str, status: str) -> bool:
        """Update the status of a fraud report"""
        if self.use_mongodb:
            try:
                result = self.collection.update_one(
                    {"case_id": case_id},
                    {"$set": {"status": status, "updated_at": datetime.now()}}
                )
                return result.modified_count > 0
            except Exception as e:
                logger.error(f"MongoDB update error: {e}")
                self.use_mongodb = False
                return self._update_json_report_status(case_id, status)
        else:
            return self._update_json_report_status(case_id, status)
    
    def _update_json_report_status(self, case_id: str, status: str) -> bool:
        """Update report status in JSON file"""
        data = self._load_json_data()
        for report in data:
            if report.get('case_id') == case_id:
                report['status'] = status
                report['updated_at'] = datetime.now().isoformat()
                self._save_json_data(data)
                return True
        return False

# Global database instance
db_manager = DatabaseManager()
