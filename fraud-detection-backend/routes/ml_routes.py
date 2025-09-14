"""
FastAPI routes for ML-based fraud detection
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
import os
import sys

# Add the ai_ml module to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Try to import AI/ML modules with fallbacks
try:
    from ai_ml.predict_old import predict_risk, get_predictor
except ImportError:
    # Fallback functions if modules are not available
    def predict_risk(text, model_dir=None):
        return {
            "text": text,
            "prediction": "unknown",
            "confidence": 0.0,
            "risk_level": "unknown",
            "probabilities": {"safe": 0.33, "suspicious": 0.33, "fraudulent": 0.34},
            "processed_text": text.lower(),
            "error": "ML model not available"
        }
    
    def get_predictor(model_dir=None):
        class MockPredictor:
            is_loaded = False
            def batch_predict(self, texts):
                return [predict_risk(text) for text in texts]
            def get_model_info(self):
                return {"status": "unavailable", "message": "ML model not loaded"}
        return MockPredictor()

router = APIRouter()

class TextAnalysisRequest(BaseModel):
    text: str

class BatchTextAnalysisRequest(BaseModel):
    texts: List[str]

class TextAnalysisResponse(BaseModel):
    text: str
    prediction: str
    confidence: float
    risk_level: str
    probabilities: Dict[str, float]
    processed_text: str = None
    error: str = None

@router.post("/analyze", response_model=TextAnalysisResponse)
async def analyze_text(request: TextAnalysisRequest):
    """
    Analyze a single text for fraud detection using ML model.
    
    Args:
        request: TextAnalysisRequest containing the text to analyze
        
    Returns:
        TextAnalysisResponse with prediction results
    """
    try:
        # Get the ML model directory (ai_ml folder)
        model_dir = os.path.join(os.path.dirname(__file__), '..', 'ai_ml')
        
        # Make prediction
        result = predict_risk(request.text, model_dir)
        
        return TextAnalysisResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.post("/analyze/batch")
async def analyze_batch(request: BatchTextAnalysisRequest):
    """
    Analyze multiple texts for fraud detection using ML model.
    
    Args:
        request: BatchTextAnalysisRequest containing list of texts
        
    Returns:
        List of prediction results
    """
    try:
        model_dir = os.path.join(os.path.dirname(__file__), '..', 'ai_ml')
        predictor = get_predictor(model_dir)
        
        results = predictor.batch_predict(request.texts)
        
        return {"results": results, "total_analyzed": len(results)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch analysis failed: {str(e)}")

@router.get("/model/info")
async def get_model_info():
    """
    Get information about the loaded ML model.
    
    Returns:
        Model information and statistics
    """
    try:
        model_dir = os.path.join(os.path.dirname(__file__), '..', 'ai_ml')
        predictor = get_predictor(model_dir)
        
        info = predictor.get_model_info()
        
        return info
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model info: {str(e)}")

@router.get("/health")
async def health_check():
    """
    Check if the ML model is loaded and ready.
    
    Returns:
        Health status of the ML service
    """
    try:
        model_dir = os.path.join(os.path.dirname(__file__), '..', 'ai_ml')
        predictor = get_predictor(model_dir)
        
        if predictor.is_loaded:
            return {
                "status": "healthy",
                "message": "ML model is loaded and ready",
                "model_loaded": True
            }
        else:
            return {
                "status": "unhealthy", 
                "message": "ML model is not loaded",
                "model_loaded": False
            }
            
    except Exception as e:
        return {
            "status": "error",
            "message": f"Health check failed: {str(e)}",
            "model_loaded": False
        }
