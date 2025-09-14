"""
MongoDB connection setup using Motor async driver
Supports both local MongoDB and MongoDB Atlas
"""

import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# MongoDB connection configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DATABASE_NAME = "fraud_detection"

# Global variables for database and collections
client = None
db = None
scam_attempts_collection = None
reports_collection = None
users_collection = None

async def connect_to_mongo():
    """
    Create database connection to MongoDB
    Supports both local MongoDB and MongoDB Atlas
    """
    global client, db, scam_attempts_collection, reports_collection, users_collection
    
    try:
        # Create MongoDB client
        client = AsyncIOMotorClient(MONGO_URI)
        
        # Test the connection with a shorter timeout
        await client.admin.command('ping', maxTimeMS=5000)
        logger.info(f"✅ Successfully connected to MongoDB at {MONGO_URI}")
        
        # Get database
        db = client[DATABASE_NAME]
        
        # Get collections
        scam_attempts_collection = db.scam_attempts
        reports_collection = db.reports
        users_collection = db.users
        
        # Create indexes for better performance
        await create_indexes()
        
        logger.info(f"✅ Database '{DATABASE_NAME}' and collections initialized")
        
    except Exception as e:
        logger.error(f"❌ Failed to connect to MongoDB: {e}")
        logger.error("💡 Please ensure MongoDB is running or set MONGO_URI environment variable")
        # Don't raise the error, just log it and continue with None values
        client = None
        db = None
        scam_attempts_collection = None
        reports_collection = None
        users_collection = None

async def create_indexes():
    """
    Create database indexes for better performance
    """
    try:
        # Indexes for scam_attempts collection
        await scam_attempts_collection.create_index("type")
        await scam_attempts_collection.create_index("risk_level")
        await scam_attempts_collection.create_index("created_at")
        await scam_attempts_collection.create_index([("type", 1), ("risk_level", 1)])
        
        # Indexes for reports collection
        await reports_collection.create_index("channel")
        await reports_collection.create_index("status")
        await reports_collection.create_index("severity")
        await reports_collection.create_index("created_at")
        await reports_collection.create_index([("channel", 1), ("status", 1)])
        
        # Indexes for users collection
        await users_collection.create_index("email", unique=True)
        await users_collection.create_index("username", unique=True)
        await users_collection.create_index("created_at")
        
        logger.info("✅ Database indexes created successfully")
        
    except Exception as e:
        logger.warning(f"⚠️ Warning: Could not create all indexes: {e}")

async def close_mongo_connection():
    """
    Close MongoDB connection
    """
    global client
    
    if client:
        client.close()
        logger.info("✅ MongoDB connection closed")

async def get_database():
    """
    Get database instance
    """
    return db

async def get_scam_attempts_collection():
    """
    Get scam_attempts collection
    """
    return scam_attempts_collection

async def get_reports_collection():
    """
    Get reports collection
    """
    return reports_collection

async def get_users_collection():
    """
    Get users collection
    """
    return users_collection

# Health check function
async def check_mongo_health():
    """
    Check MongoDB connection health
    """
    try:
        if client:
            await client.admin.command('ping')
            return {"status": "healthy", "database": DATABASE_NAME, "uri": MONGO_URI}
        else:
            return {"status": "unhealthy", "error": "No connection established"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

# Collection statistics
async def get_collection_stats():
    """
    Get statistics for all collections
    """
    try:
        stats = {
            "scam_attempts": await scam_attempts_collection.count_documents({}),
            "reports": await reports_collection.count_documents({}),
            "users": await users_collection.count_documents({})
        }
        return stats
    except Exception as e:
        logger.error(f"Error getting collection stats: {e}")
        return {"error": str(e)}
