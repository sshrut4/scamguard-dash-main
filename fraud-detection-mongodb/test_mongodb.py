#!/usr/bin/env python3
"""
Quick MongoDB connection test
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure

async def test_mongodb():
    """Test MongoDB connection"""
    print("🔍 Testing MongoDB connection...")
    
    try:
        # Try to connect to MongoDB
        client = AsyncIOMotorClient("mongodb://localhost:27017")
        
        # Test connection with timeout
        await asyncio.wait_for(client.admin.command('ping'), timeout=5.0)
        
        print("✅ MongoDB is running and accessible!")
        print("📍 Connection: mongodb://localhost:27017")
        
        # Test database operations
        db = client.fraud_detection
        collection = db.test_collection
        
        # Insert a test document
        result = await collection.insert_one({"test": "connection", "status": "success"})
        print(f"✅ Test document inserted with ID: {result.inserted_id}")
        
        # Find the document
        doc = await collection.find_one({"_id": result.inserted_id})
        print(f"✅ Document retrieved: {doc}")
        
        # Clean up
        await collection.delete_one({"_id": result.inserted_id})
        print("✅ Test document cleaned up")
        
        client.close()
        return True
        
    except asyncio.TimeoutError:
        print("❌ MongoDB connection timeout - MongoDB is not running")
        return False
    except ConnectionFailure as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_mongodb())
    if result:
        print("\n🎉 MongoDB is ready! You can now start the FastAPI server.")
    else:
        print("\n💡 Please start MongoDB first:")
        print("   Option 1: Run 'start_mongodb_docker.bat' (if you have Docker)")
        print("   Option 2: Install MongoDB and run 'net start MongoDB'")
        print("   Option 3: Use MongoDB Atlas and set MONGO_URI environment variable")
