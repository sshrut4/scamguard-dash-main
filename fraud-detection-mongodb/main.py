"""
FastAPI application with MongoDB connection
Fraud Detection System Backend
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging
import asyncio

from database.mongo import connect_to_mongo, close_mongo_connection, check_mongo_health
from routes.test_routes import router as test_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="Fraud Detection System - MongoDB Backend",
    description="FastAPI backend with MongoDB connection using Motor async driver",
    version="1.0.0"
)

# Startup event
@app.on_event("startup")
async def startup_event():
    """Handle application startup"""
    logger.info("🚀 Starting Fraud Detection MongoDB Backend...")
    try:
        await connect_to_mongo()
        logger.info("✅ MongoDB connection established")
    except Exception as e:
        logger.error(f"❌ Failed to connect to MongoDB: {e}")
        logger.warning("⚠️ Running without MongoDB - some features may not work")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Handle application shutdown"""
    logger.info("🛑 Shutting down Fraud Detection MongoDB Backend...")
    await close_mongo_connection()
    logger.info("✅ MongoDB connection closed")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(test_router, prefix="/test", tags=["Test Routes"])

@app.get("/")
async def root():
    """
    Root endpoint
    """
    return {
        "message": "MongoDB backend running",
        "status": "active",
        "version": "1.0.0",
        "database": "fraud_detection",
        "collections": ["scam_attempts", "reports", "users"],
        "endpoints": {
            "test_routes": "/test",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    try:
        health_status = await check_mongo_health()
        return {
            "status": "healthy" if health_status["status"] == "healthy" else "unhealthy",
            "database": health_status,
            "timestamp": "2024-01-01T00:00:00Z"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": "2024-01-01T00:00:00Z"
        }

@app.get("/info")
async def get_app_info():
    """
    Get application information
    """
    return {
        "application": "Fraud Detection System",
        "backend": "FastAPI + MongoDB",
        "driver": "Motor (AsyncIOMotorClient)",
        "database": "fraud_detection",
        "collections": {
            "scam_attempts": "Stores fraud detection attempts and analysis results",
            "reports": "Stores user-submitted fraud reports",
            "users": "Stores user accounts and profiles"
        },
        "features": [
            "Async MongoDB operations",
            "Local and Atlas support",
            "Automatic indexing",
            "Health monitoring",
            "CORS enabled",
            "Comprehensive API documentation"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
