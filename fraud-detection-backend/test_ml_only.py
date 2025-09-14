"""
Minimal FastAPI server to test ML functionality only
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.ml_routes import router as ml_router

app = FastAPI(
    title="ML Fraud Detection Test Server",
    description="Testing ML fraud detection functionality",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register ML routes only
app.include_router(ml_router, prefix="/ml", tags=["Machine Learning"])

@app.get("/")
def home():
    return {
        "message": "🤖 ML Fraud Detection Test Server",
        "status": "active",
        "endpoints": {
            "ml_analyze": "/ml/analyze",
            "ml_batch": "/ml/analyze/batch", 
            "ml_info": "/ml/model/info",
            "ml_health": "/ml/health",
            "docs": "/docs"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
