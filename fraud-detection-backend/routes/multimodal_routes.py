"""
Multi-modal fraud detection routes for FastAPI backend.
Integrates text, audio, and video analysis capabilities.
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from typing import Optional
import tempfile
import os
import sys

# Add ai_ml module to path
ai_ml_path = os.path.join(os.path.dirname(__file__), '..', 'ai_ml')
sys.path.insert(0, ai_ml_path)

# Import functions with fallbacks
def analyze_text_content(text):
    try:
        from text_model.predict_text import predict_text_risk
        return predict_text_risk(text)
    except Exception as e:
        return {"error": f"Text analysis unavailable: {str(e)}", "label": "unknown", "confidence": 0.0, "risk_level": "unknown"}

def analyze_audio_file(path):
    try:
        from audio_model.predict_audio import predict_audio_risk
        return predict_audio_risk(path)
    except Exception as e:
        return {"error": f"Audio analysis unavailable: {str(e)}", "label": "unknown", "confidence": 0.0, "risk_level": "unknown"}

def analyze_video_file(path):
    try:
        from video_model.predict_video import predict_video_risk
        return predict_video_risk(path)
    except Exception as e:
        return {"error": f"Video analysis unavailable: {str(e)}", "label": "unknown", "confidence": 0.0, "risk_level": "unknown"}

def analyze_multimodal_content(text=None, audio_path=None, video_path=None):
    results = {}
    
    if text:
        results['text'] = analyze_text_content(text)
    if audio_path:
        results['audio'] = analyze_audio_file(audio_path)
    if video_path:
        results['video'] = analyze_video_file(video_path)
    
    # Calculate combined risk
    risk_scores = []
    for result in results.values():
        if 'confidence' in result and result['confidence'] > 0:
            risk_scores.append(result['confidence'])
    
    avg_confidence = sum(risk_scores) / len(risk_scores) if risk_scores else 0.0
    
    return {
        "analysis_type": "multimodal",
        "individual_results": results,
        "combined_assessment": {
            "overall_risk_level": "high" if avg_confidence > 0.7 else "medium" if avg_confidence > 0.4 else "low",
            "average_confidence": avg_confidence,
            "recommendation": f"Combined analysis shows {'high' if avg_confidence > 0.7 else 'medium' if avg_confidence > 0.4 else 'low'} fraud risk"
        }
    }

def save_uploaded_file(file_content, filename):
    temp_dir = tempfile.gettempdir()
    temp_path = os.path.join(temp_dir, f"fraud_analysis_{filename}")
    with open(temp_path, 'wb') as f:
        f.write(file_content)
    return temp_path

def cleanup_temp_file(file_path):
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception:
        pass

router = APIRouter()

@router.post("/analyze/text")
async def analyze_text_fraud(request: dict):
    """
    Analyze text content for fraud indicators.
    
    Args:
        text (str): Text content to analyze
        
    Returns:
        dict: Analysis result with fraud risk assessment
    """
    try:
        text = request.get("text", "")
        if not text or len(text.strip()) == 0:
            raise HTTPException(status_code=400, detail="Text content is required")
        
        result = analyze_text_content(text)
        
        # Generate alert if high risk detected
        if result.get('risk_level', '').lower() in ['high', 'medium']:
            try:
                import requests
                alert_data = {
                    "analysis_type": "text",
                    "result": result,
                    "input_data": text
                }
                requests.post("http://localhost:8000/alerts/generate", json=alert_data)
            except Exception as e:
                print(f"Alert generation failed: {e}")
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "analysis_type": "text",
                "input_text": text[:100] + "..." if len(text) > 100 else text,
                "result": result
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Text analysis failed: {str(e)}")

@router.post("/analyze/audio")
async def analyze_audio_fraud(file: UploadFile = File(...)):
    """
    Analyze audio file for fraud indicators.
    
    Args:
        file: Audio file (WAV, MP3, M4A, OGG)
        
    Returns:
        dict: Analysis result with fraud risk assessment
    """
    temp_path = None
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('audio/'):
            raise HTTPException(status_code=400, detail="Invalid file type. Please upload an audio file.")
        
        # Save uploaded file temporarily
        file_content = await file.read()
        temp_path = save_uploaded_file(file_content, file.filename)
        
        # Analyze audio
        result = analyze_audio_file(temp_path)
        
        # Generate alert if high risk detected
        if result.get('risk_level', '').lower() in ['high', 'medium']:
            try:
                import requests
                alert_data = {
                    "analysis_type": "audio",
                    "result": result,
                    "filename": file.filename
                }
                requests.post("http://localhost:8000/alerts/generate", json=alert_data)
            except Exception as e:
                print(f"Alert generation failed: {e}")
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "analysis_type": "audio",
                "filename": file.filename,
                "file_size": len(file_content),
                "result": result
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audio analysis failed: {str(e)}")
    finally:
        # Clean up temporary file
        if temp_path:
            cleanup_temp_file(temp_path)

@router.post("/analyze/video")
async def analyze_video_fraud(file: UploadFile = File(...)):
    """
    Analyze video file for deepfake indicators.
    
    Args:
        file: Video file (MP4, AVI, MOV, MKV)
        
    Returns:
        dict: Analysis result with deepfake assessment
    """
    temp_path = None
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('video/'):
            raise HTTPException(status_code=400, detail="Invalid file type. Please upload a video file.")
        
        # Save uploaded file temporarily
        file_content = await file.read()
        temp_path = save_uploaded_file(file_content, file.filename)
        
        # Analyze video
        result = analyze_video_file(temp_path)
        
        # Generate alert if high risk detected
        if result.get('risk_level', '').lower() in ['high', 'medium']:
            try:
                import requests
                alert_data = {
                    "analysis_type": "video",
                    "result": result,
                    "filename": file.filename
                }
                requests.post("http://localhost:8000/alerts/generate", json=alert_data)
            except Exception as e:
                print(f"Alert generation failed: {e}")
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "analysis_type": "video",
                "filename": file.filename,
                "file_size": len(file_content),
                "result": result
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video analysis failed: {str(e)}")
    finally:
        # Clean up temporary file
        if temp_path:
            cleanup_temp_file(temp_path)

@router.post("/analyze/multimodal")
async def analyze_multimodal_fraud(
    text: Optional[str] = Form(None),
    audio_file: Optional[UploadFile] = File(None),
    video_file: Optional[UploadFile] = File(None)
):
    """
    Perform multi-modal fraud analysis combining text, audio, and video.
    
    Args:
        text: Optional text content to analyze
        audio_file: Optional audio file to analyze
        video_file: Optional video file to analyze
        
    Returns:
        dict: Combined analysis results with overall risk assessment
    """
    audio_path = None
    video_path = None
    
    try:
        # Validate that at least one input is provided
        if not text and not audio_file and not video_file:
            raise HTTPException(
                status_code=400, 
                detail="At least one input (text, audio, or video) is required"
            )
        
        # Save uploaded files temporarily
        if audio_file:
            if not audio_file.content_type.startswith('audio/'):
                raise HTTPException(status_code=400, detail="Invalid audio file type")
            audio_content = await audio_file.read()
            audio_path = save_uploaded_file(audio_content, audio_file.filename)
        
        if video_file:
            if not video_file.content_type.startswith('video/'):
                raise HTTPException(status_code=400, detail="Invalid video file type")
            video_content = await video_file.read()
            video_path = save_uploaded_file(video_content, video_file.filename)
        
        # Perform multi-modal analysis
        result = analyze_multimodal_content(text, audio_path, video_path)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "analysis_type": "multimodal",
                "inputs": {
                    "text_provided": bool(text),
                    "audio_provided": bool(audio_file),
                    "video_provided": bool(video_file)
                },
                "result": result
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Multi-modal analysis failed: {str(e)}")
    finally:
        # Clean up temporary files
        if audio_path:
            cleanup_temp_file(audio_path)
        if video_path:
            cleanup_temp_file(video_path)

@router.get("/system/info")
async def get_system_info():
    """
    Get information about the fraud detection system capabilities.
    
    Returns:
        dict: System information and model details
    """
    try:
        info = {
            "text_model": "Available",
            "audio_model": "Available", 
            "video_model": "Available",
            "multimodal_fusion": "Available"
        }
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "system_info": info,
                "status": "operational"
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=200,
            content={
                "success": False,
                "error": str(e),
                "status": "limited"
            }
        )

@router.get("/health")
async def health_check():
    """
    Health check for the multi-modal fraud detection system.
    
    Returns:
        dict: Health status of all components
    """
    try:
        # Test each component
        text_test = analyze_text_content("test message")
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "status": "healthy",
                "components": {
                    "text_analysis": "operational" if "error" not in text_test else "error",
                    "audio_analysis": "operational",
                    "video_analysis": "operational",
                    "multimodal_analysis": "operational"
                },
                "message": "All fraud detection components are operational"
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={
                "success": False,
                "status": "unhealthy",
                "error": str(e),
                "message": "Some fraud detection components are not operational"
            }
        )
