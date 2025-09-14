from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import logging
import os

from routes.report_routes import router as report_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="ScamGuard Fraud Detection API",
    description="Backend API for Fraud Detection & Prevention System",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware to allow frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(report_router)

# Create necessary directories
os.makedirs("reports", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

# Serve static files (reports and uploads)
app.mount("/reports", StaticFiles(directory="reports"), name="reports")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "ScamGuard Fraud Detection API",
        "version": "1.0.0",
        "status": "active",
        "endpoints": {
            "submit_report": "/report/submit",
            "get_report": "/report/{case_id}",
            "download_pdf": "/report/download/pdf/{case_id}",
            "download_docx": "/report/download/docx/{case_id}",
            "upload_evidence": "/report/upload-evidence",
            "all_reports": "/report/all",
            "update_status": "/report/{case_id}/status"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": "2024-01-14T12:00:00Z"}

@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {"error": "Not Found", "message": "The requested resource was not found"}

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    logger.error(f"Internal server error: {exc}")
    return {"error": "Internal Server Error", "message": "An unexpected error occurred"}

if __name__ == "__main__":
    logger.info("Starting ScamGuard Fraud Detection API server...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
