from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import text_routes, audio_routes, video_routes, report_routes, stats_routes, ml_routes, multimodal_routes, report_generation_routes, alert_routes
from database.db import init_db

app = FastAPI(
    title="Multi-Channel Digital Fraud Detection System",
    description="AI-powered fraud detection for text, audio, and video content",
    version="1.0.0"
)

# Add CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()

# Register routes
app.include_router(text_routes.router, prefix="/analyze/text", tags=["Text Analysis"])
app.include_router(audio_routes.router, prefix="/analyze/audio", tags=["Audio Analysis"])
app.include_router(video_routes.router, prefix="/analyze/video", tags=["Video Analysis"])
app.include_router(report_routes.router, prefix="/report", tags=["User Reports"])
app.include_router(stats_routes.router, prefix="/stats", tags=["Analytics"])
app.include_router(ml_routes.router, prefix="/ml", tags=["Machine Learning"])
app.include_router(multimodal_routes.router, prefix="/multimodal", tags=["Multi-Modal AI Analysis"])
app.include_router(report_generation_routes.router, prefix="/reports", tags=["Report Generation"])
app.include_router(alert_routes.router, prefix="/alerts", tags=["Real-time Alerts"])

@app.get("/")
def home():
    return {
        "message": "🚀 Fraud Detection Backend Running",
        "status": "active",
        "version": "1.0.0",
        "description": "Multi-Channel Digital Fraud Detection System - Ready for user data input",
        "endpoints": {
            "text_analysis": "/analyze/text",
            "audio_analysis": "/analyze/audio", 
            "video_analysis": "/analyze/video",
            "multimodal_analysis": "/multimodal",
            "reports": "/report",
            "analytics": "/stats",
            "ml_analysis": "/ml",
            "docs": "/docs"
        },
        "getting_started": {
            "analyze_text": "POST /analyze/text/analyze",
            "analyze_audio": "POST /analyze/audio/analyze", 
            "analyze_video": "POST /analyze/video/analyze",
            "multimodal_text": "POST /multimodal/analyze/text",
            "multimodal_audio": "POST /multimodal/analyze/audio",
            "multimodal_video": "POST /multimodal/analyze/video",
            "multimodal_combined": "POST /multimodal/analyze/multimodal",
            "ml_fraud_detection": "POST /ml/analyze",
            "batch_ml_analysis": "POST /ml/analyze/batch",
            "submit_report": "POST /report/manual",
            "view_stats": "GET /stats/overview"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "Service is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
