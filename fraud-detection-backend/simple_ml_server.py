"""
Simple ML Fraud Detection Server
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import os
import sys
import joblib
import pandas as pd
import re

# Add current directory to path
sys.path.append(os.path.dirname(__file__))

app = FastAPI(
    title="ML Fraud Detection Server",
    description="AI-powered text fraud detection",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TextAnalysisRequest(BaseModel):
    text: str

class BatchTextAnalysisRequest(BaseModel):
    texts: List[str]

# Global variables for model
model = None
vectorizer = None
model_loaded = False

def preprocess_text(text: str) -> str:
    """Simple text preprocessing"""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    return text.strip()

def load_models():
    """Load ML models"""
    global model, vectorizer, model_loaded
    try:
        model_path = os.path.join('ai_ml', 'fraud_model.pkl')
        vectorizer_path = os.path.join('ai_ml', 'vectorizer.pkl')
        
        if os.path.exists(model_path) and os.path.exists(vectorizer_path):
            model = joblib.load(model_path)
            vectorizer = joblib.load(vectorizer_path)
            model_loaded = True
            print("Models loaded successfully!")
        else:
            print("Model files not found. Please train the model first.")
    except Exception as e:
        print(f"Error loading models: {e}")

def predict_fraud(text: str) -> Dict[str, Any]:
    """Predict fraud for text"""
    if not model_loaded:
        return {
            'error': 'Models not loaded',
            'text': text,
            'prediction': 'unknown',
            'confidence': 0.0
        }
    
    try:
        processed_text = preprocess_text(text)
        text_vectorized = vectorizer.transform([processed_text])
        prediction = model.predict(text_vectorized)[0]
        probabilities = model.predict_proba(text_vectorized)[0]
        
        classes = model.classes_
        prob_dict = {cls: float(prob) for cls, prob in zip(classes, probabilities)}
        confidence = float(max(probabilities))
        
        # Determine risk level
        if prediction == 'fraudulent':
            risk_level = 'critical' if confidence >= 0.9 else 'high' if confidence >= 0.7 else 'medium'
        elif prediction == 'suspicious':
            risk_level = 'medium' if confidence >= 0.8 else 'low'
        else:
            risk_level = 'low'
        
        return {
            'text': text,
            'prediction': prediction,
            'confidence': confidence,
            'risk_level': risk_level,
            'probabilities': prob_dict,
            'processed_text': processed_text
        }
    except Exception as e:
        return {
            'error': f'Prediction error: {str(e)}',
            'text': text,
            'prediction': 'unknown',
            'confidence': 0.0
        }

@app.on_event("startup")
async def startup_event():
    load_models()

@app.get("/")
def home():
    return {
        "message": "🤖 ML Fraud Detection Server",
        "status": "active",
        "model_loaded": model_loaded,
        "endpoints": {
            "analyze": "/analyze",
            "batch": "/analyze/batch",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.post("/analyze")
async def analyze_text(request: TextAnalysisRequest):
    """Analyze single text for fraud"""
    result = predict_fraud(request.text)
    return result

@app.post("/analyze/batch")
async def analyze_batch(request: BatchTextAnalysisRequest):
    """Analyze multiple texts for fraud"""
    results = []
    for text in request.texts:
        result = predict_fraud(text)
        results.append(result)
    
    return {"results": results, "total_analyzed": len(results)}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy" if model_loaded else "unhealthy",
        "model_loaded": model_loaded,
        "message": "ML model ready" if model_loaded else "ML model not loaded"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
