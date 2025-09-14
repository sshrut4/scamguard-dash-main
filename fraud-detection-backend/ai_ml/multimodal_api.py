"""
Multi-modal fraud detection API integration for FastAPI backend.
Provides unified interface for text, audio, and video fraud detection.
"""

import os
import tempfile
import shutil
from typing import Optional, Dict, Any, Union
from pathlib import Path

# Import prediction modules
try:
    from .text_model.predict_text import predict_text_risk, get_model_info as get_text_model_info
except ImportError:
    from text_model.predict_text import predict_text_risk, get_model_info as get_text_model_info

try:
    from .audio_model.predict_audio import predict_audio_risk, get_audio_model_info
except ImportError:
    from audio_model.predict_audio import predict_audio_risk, get_audio_model_info

try:
    from .video_model.predict_video import predict_video_risk, get_video_model_info
except ImportError:
    from video_model.predict_video import predict_video_risk, get_video_model_info

class MultiModalFraudDetector:
    """Unified multi-modal fraud detection interface."""
    
    def __init__(self):
        self.supported_text_types = ['text/plain', 'application/json']
        self.supported_audio_types = ['audio/wav', 'audio/mp3', 'audio/m4a', 'audio/ogg']
        self.supported_video_types = ['video/mp4', 'video/avi', 'video/mov', 'video/mkv']
        
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Analyze text content for fraud indicators.
        
        Args:
            text (str): Text content to analyze
            
        Returns:
            dict: Analysis result with risk assessment
        """
        try:
            result = predict_text_risk(text)
            
            # Add analysis metadata
            result.update({
                'analysis_type': 'text',
                'input_length': len(text),
                'timestamp': self._get_timestamp()
            })
            
            return result
        except Exception as e:
            return self._error_response('text', str(e))
    
    def analyze_audio(self, audio_file_path: str) -> Dict[str, Any]:
        """
        Analyze audio content for fraud indicators.
        
        Args:
            audio_file_path (str): Path to audio file
            
        Returns:
            dict: Analysis result with risk assessment
        """
        try:
            if not os.path.exists(audio_file_path):
                return self._error_response('audio', 'Audio file not found')
            
            result = predict_audio_risk(audio_file_path)
            
            # Add analysis metadata
            result.update({
                'analysis_type': 'audio',
                'file_path': audio_file_path,
                'timestamp': self._get_timestamp()
            })
            
            return result
        except Exception as e:
            return self._error_response('audio', str(e))
    
    def analyze_video(self, video_file_path: str) -> Dict[str, Any]:
        """
        Analyze video content for deepfake indicators.
        
        Args:
            video_file_path (str): Path to video file
            
        Returns:
            dict: Analysis result with deepfake assessment
        """
        try:
            if not os.path.exists(video_file_path):
                return self._error_response('video', 'Video file not found')
            
            result = predict_video_risk(video_file_path)
            
            # Add analysis metadata
            result.update({
                'analysis_type': 'video',
                'file_path': video_file_path,
                'timestamp': self._get_timestamp()
            })
            
            return result
        except Exception as e:
            return self._error_response('video', str(e))
    
    def analyze_multimodal(self, 
                          text: Optional[str] = None,
                          audio_file: Optional[str] = None,
                          video_file: Optional[str] = None) -> Dict[str, Any]:
        """
        Perform multi-modal analysis combining text, audio, and video.
        
        Args:
            text (str, optional): Text content to analyze
            audio_file (str, optional): Path to audio file
            video_file (str, optional): Path to video file
            
        Returns:
            dict: Combined analysis results
        """
        results = {
            'analysis_type': 'multimodal',
            'timestamp': self._get_timestamp(),
            'individual_results': {},
            'combined_assessment': {}
        }
        
        risk_scores = []
        confidence_scores = []
        
        # Analyze text if provided
        if text:
            text_result = self.analyze_text(text)
            results['individual_results']['text'] = text_result
            
            if text_result.get('confidence', 0) > 0:
                risk_scores.append(self._risk_to_score(text_result.get('risk_level', 'low')))
                confidence_scores.append(text_result.get('confidence', 0))
        
        # Analyze audio if provided
        if audio_file:
            audio_result = self.analyze_audio(audio_file)
            results['individual_results']['audio'] = audio_result
            
            if audio_result.get('confidence', 0) > 0:
                risk_scores.append(self._risk_to_score(audio_result.get('risk_level', 'low')))
                confidence_scores.append(audio_result.get('confidence', 0))
        
        # Analyze video if provided
        if video_file:
            video_result = self.analyze_video(video_file)
            results['individual_results']['video'] = video_result
            
            if video_result.get('confidence', 0) > 0:
                risk_scores.append(self._risk_to_score(video_result.get('risk_level', 'low')))
                confidence_scores.append(video_result.get('confidence', 0))
        
        # Calculate combined assessment
        if risk_scores:
            avg_risk_score = sum(risk_scores) / len(risk_scores)
            avg_confidence = sum(confidence_scores) / len(confidence_scores)
            
            results['combined_assessment'] = {
                'overall_risk_level': self._score_to_risk(avg_risk_score),
                'average_confidence': avg_confidence,
                'risk_score': avg_risk_score,
                'modalities_analyzed': len(risk_scores),
                'recommendation': self._get_recommendation(avg_risk_score, avg_confidence)
            }
        else:
            results['combined_assessment'] = {
                'overall_risk_level': 'unknown',
                'average_confidence': 0.0,
                'risk_score': 0.0,
                'modalities_analyzed': 0,
                'recommendation': 'No valid analysis results'
            }
        
        return results
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get information about all loaded models."""
        return {
            'text_model': get_text_model_info(),
            'audio_model': get_audio_model_info(),
            'video_model': get_video_model_info(),
            'supported_formats': {
                'text': self.supported_text_types,
                'audio': self.supported_audio_types,
                'video': self.supported_video_types
            }
        }
    
    def _risk_to_score(self, risk_level: str) -> float:
        """Convert risk level to numeric score."""
        risk_mapping = {
            'low': 0.2,
            'medium': 0.6,
            'high': 0.9,
            'unknown': 0.0
        }
        return risk_mapping.get(risk_level.lower(), 0.0)
    
    def _score_to_risk(self, score: float) -> str:
        """Convert numeric score to risk level."""
        if score >= 0.7:
            return 'high'
        elif score >= 0.4:
            return 'medium'
        else:
            return 'low'
    
    def _get_recommendation(self, risk_score: float, confidence: float) -> str:
        """Generate recommendation based on risk and confidence."""
        if risk_score >= 0.7 and confidence >= 0.8:
            return "High fraud risk detected with high confidence. Immediate action recommended."
        elif risk_score >= 0.7:
            return "High fraud risk detected but with lower confidence. Manual review recommended."
        elif risk_score >= 0.4:
            return "Medium fraud risk detected. Additional verification recommended."
        else:
            return "Low fraud risk detected. Content appears legitimate."
    
    def _error_response(self, analysis_type: str, error_message: str) -> Dict[str, Any]:
        """Generate standardized error response."""
        return {
            'analysis_type': analysis_type,
            'label': 'error',
            'confidence': 0.0,
            'risk_level': 'unknown',
            'error': error_message,
            'timestamp': self._get_timestamp()
        }
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()

# Global detector instance
_detector = None

def get_detector() -> MultiModalFraudDetector:
    """Get or create the global detector instance."""
    global _detector
    if _detector is None:
        _detector = MultiModalFraudDetector()
    return _detector

# Convenience functions for FastAPI integration
def analyze_text_content(text: str) -> Dict[str, Any]:
    """Analyze text content for fraud."""
    detector = get_detector()
    return detector.analyze_text(text)

def analyze_audio_file(file_path: str) -> Dict[str, Any]:
    """Analyze audio file for fraud."""
    detector = get_detector()
    return detector.analyze_audio(file_path)

def analyze_video_file(file_path: str) -> Dict[str, Any]:
    """Analyze video file for deepfakes."""
    detector = get_detector()
    return detector.analyze_video(file_path)

def analyze_multimodal_content(text: Optional[str] = None,
                              audio_file: Optional[str] = None,
                              video_file: Optional[str] = None) -> Dict[str, Any]:
    """Perform multi-modal fraud analysis."""
    detector = get_detector()
    return detector.analyze_multimodal(text, audio_file, video_file)

def save_uploaded_file(file_content: bytes, filename: str, upload_dir: str = None) -> str:
    """
    Save uploaded file to temporary location for analysis.
    
    Args:
        file_content (bytes): File content
        filename (str): Original filename
        upload_dir (str, optional): Directory to save file
        
    Returns:
        str: Path to saved file
    """
    if upload_dir is None:
        upload_dir = tempfile.gettempdir()
    
    # Create upload directory if it doesn't exist
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    file_path = os.path.join(upload_dir, f"upload_{os.getpid()}_{filename}")
    
    # Save file
    with open(file_path, 'wb') as f:
        f.write(file_content)
    
    return file_path

def cleanup_temp_file(file_path: str):
    """Clean up temporary file after analysis."""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Warning: Could not clean up temp file {file_path}: {e}")

# Example usage and testing
if __name__ == "__main__":
    print("Testing Multi-Modal Fraud Detection API")
    print("=" * 50)
    
    detector = get_detector()
    
    # Test text analysis
    print("\n1. Text Analysis:")
    text_result = detector.analyze_text("URGENT! Your account has been compromised! Call now!")
    print(f"Result: {text_result['label']} (confidence: {text_result['confidence']:.3f})")
    
    # Test system info
    print("\n2. System Information:")
    info = detector.get_system_info()
    print(f"Text model: {info['text_model'].get('model_type', 'Unknown')}")
    print(f"Audio model: {info['audio_model'].get('model_type', 'Unknown')}")
    print(f"Video model: {info['video_model'].get('model_type', 'Unknown')}")
    
    # Test multi-modal analysis (text only)
    print("\n3. Multi-Modal Analysis (Text Only):")
    multimodal_result = detector.analyze_multimodal(
        text="Congratulations! You've won $50,000! Click here to claim!"
    )
    print(f"Overall risk: {multimodal_result['combined_assessment']['overall_risk_level']}")
    print(f"Recommendation: {multimodal_result['combined_assessment']['recommendation']}")
    
    print("\n✅ Multi-modal fraud detection API ready for integration!")
