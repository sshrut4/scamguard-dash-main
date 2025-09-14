"""
Audio-based fraud detection prediction script.
Loads trained model and provides prediction functions for audio analysis.
"""

import os
import numpy as np
import pickle
import json
import librosa
import soundfile as sf
import speech_recognition as sr
from pydub import AudioSegment
import warnings
warnings.filterwarnings('ignore')

class AudioFraudPredictor:
    def __init__(self, model_dir=None):
        if model_dir is None:
            model_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.model_dir = model_dir
        self.model = None
        self.scaler = None
        self.label_encoder = None
        self.fraud_keywords = []
        self.recognizer = sr.Recognizer()
        self.load_model()
    
    def load_model(self):
        """Load the trained audio fraud detection model."""
        try:
            # Load model
            model_path = os.path.join(self.model_dir, 'audio_fraud_model.pkl')
            with open(model_path, 'rb') as f:
                self.model = pickle.load(f)
            
            # Load scaler
            scaler_path = os.path.join(self.model_dir, 'audio_scaler.pkl')
            with open(scaler_path, 'rb') as f:
                self.scaler = pickle.load(f)
            
            # Load label encoder
            encoder_path = os.path.join(self.model_dir, 'audio_label_encoder.pkl')
            with open(encoder_path, 'rb') as f:
                self.label_encoder = pickle.load(f)
            
            # Load fraud keywords
            keywords_path = os.path.join(self.model_dir, 'fraud_keywords.json')
            with open(keywords_path, 'r') as f:
                self.fraud_keywords = json.load(f)
            
            print(f"✅ Audio model loaded successfully from {self.model_dir}")
            
        except FileNotFoundError as e:
            print(f"❌ Audio model files not found: {e}")
            print("Please run train_audio_model.py first to train the model.")
            raise
        except Exception as e:
            print(f"❌ Error loading audio model: {e}")
            raise
    
    def extract_audio_features(self, audio_path):
        """Extract MFCC and other audio features for deepfake detection."""
        try:
            # Load audio file
            y, sr = librosa.load(audio_path, sr=22050, duration=30)
            
            # Extract features
            features = {}
            
            # MFCC features (13 coefficients)
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            features['mfcc_mean'] = np.mean(mfccs, axis=1)
            features['mfcc_std'] = np.std(mfccs, axis=1)
            
            # Spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
            features['spectral_centroid_mean'] = np.mean(spectral_centroids)
            features['spectral_centroid_std'] = np.std(spectral_centroids)
            
            # Zero crossing rate
            zcr = librosa.feature.zero_crossing_rate(y)[0]
            features['zcr_mean'] = np.mean(zcr)
            features['zcr_std'] = np.std(zcr)
            
            # Spectral rolloff
            rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
            features['rolloff_mean'] = np.mean(rolloff)
            features['rolloff_std'] = np.std(rolloff)
            
            # Chroma features
            chroma = librosa.feature.chroma_stft(y=y, sr=sr)
            features['chroma_mean'] = np.mean(chroma, axis=1)
            features['chroma_std'] = np.std(chroma, axis=1)
            
            # Tempo
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            features['tempo'] = tempo
            
            # Flatten nested arrays
            flattened_features = []
            for key, value in features.items():
                if isinstance(value, np.ndarray):
                    flattened_features.extend(value)
                else:
                    flattened_features.append(value)
            
            return np.array(flattened_features)
            
        except Exception as e:
            print(f"Error extracting features from {audio_path}: {e}")
            return np.zeros(50)
    
    def speech_to_text(self, audio_path):
        """Convert speech to text using speech recognition."""
        try:
            # Convert to WAV if needed
            temp_wav = None
            if not audio_path.endswith('.wav'):
                audio = AudioSegment.from_file(audio_path)
                temp_wav = audio_path.rsplit('.', 1)[0] + '_temp.wav'
                audio.export(temp_wav, format='wav')
                audio_path = temp_wav
            
            # Perform speech recognition
            with sr.AudioFile(audio_path) as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio_data = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio_data)
            
            # Clean up temp file
            if temp_wav and os.path.exists(temp_wav):
                os.remove(temp_wav)
            
            return text.lower()
            
        except sr.UnknownValueError:
            print("Could not understand audio")
            return ""
        except sr.RequestError as e:
            print(f"Speech recognition error: {e}")
            return ""
        except Exception as e:
            print(f"Speech recognition failed: {e}")
            return ""
    
    def analyze_speech_content(self, text):
        """Analyze transcribed text for fraud indicators."""
        if not text:
            return 0
        
        fraud_score = 0
        text_words = text.split()
        
        # Count fraud keywords
        for keyword in self.fraud_keywords:
            if keyword in text:
                fraud_score += 1
        
        # Normalize by text length
        if len(text_words) > 0:
            fraud_score = fraud_score / len(text_words)
        
        return fraud_score
    
    def predict_single(self, audio_path):
        """Predict fraud risk for a single audio file."""
        if not self.model:
            raise ValueError("Model not loaded. Please check model files.")
        
        try:
            # Extract audio features
            audio_features = self.extract_audio_features(audio_path)
            
            # Perform speech-to-text
            transcript = self.speech_to_text(audio_path)
            
            # Analyze speech content
            speech_score = self.analyze_speech_content(transcript)
            
            # Combine features
            combined_features = np.append(audio_features, speech_score).reshape(1, -1)
            
            # Scale features
            scaled_features = self.scaler.transform(combined_features)
            
            # Predict
            prediction = self.model.predict(scaled_features)[0]
            probabilities = self.model.predict_proba(scaled_features)[0]
            
            # Get label
            predicted_label = self.label_encoder.inverse_transform([prediction])[0]
            
            # Get confidence
            confidence = probabilities[prediction]
            
            # Determine risk level
            risk_level = self._get_risk_level(predicted_label, confidence)
            
            # Find detected fraud keywords
            detected_keywords = [kw for kw in self.fraud_keywords if kw in transcript]
            
            return {
                "label": predicted_label,
                "confidence": float(confidence),
                "risk_level": risk_level,
                "transcript": transcript,
                "speech_fraud_score": float(speech_score),
                "detected_keywords": detected_keywords,
                "probabilities": {
                    label: float(prob) for label, prob in 
                    zip(self.label_encoder.classes_, probabilities)
                }
            }
            
        except Exception as e:
            return {
                "label": "error",
                "confidence": 0.0,
                "risk_level": "unknown",
                "error": str(e),
                "transcript": "",
                "speech_fraud_score": 0.0,
                "detected_keywords": []
            }
    
    def _get_risk_level(self, label, confidence):
        """Determine risk level based on prediction and confidence."""
        if label == "fraudulent":
            if confidence >= 0.8:
                return "high"
            elif confidence >= 0.6:
                return "medium"
            else:
                return "low"
        else:  # safe
            return "low"

# Global predictor instance
_audio_predictor = None

def get_audio_predictor():
    """Get or create the global audio predictor instance."""
    global _audio_predictor
    if _audio_predictor is None:
        _audio_predictor = AudioFraudPredictor()
    return _audio_predictor

def predict_audio_risk(audio_path):
    """
    Main prediction function for integration with FastAPI backend.
    
    Args:
        audio_path (str): Path to audio file to analyze
        
    Returns:
        dict: Prediction result with label, confidence, and analysis
    """
    try:
        predictor = get_audio_predictor()
        return predictor.predict_single(audio_path)
    except Exception as e:
        return {
            "label": "error",
            "confidence": 0.0,
            "risk_level": "unknown",
            "error": str(e),
            "transcript": "",
            "speech_fraud_score": 0.0,
            "detected_keywords": []
        }

def get_audio_model_info():
    """Get information about the loaded audio model."""
    try:
        predictor = get_audio_predictor()
        return {
            "model_type": "Random Forest Classifier",
            "features": "MFCC + Speech Analysis",
            "classes": list(predictor.label_encoder.classes_),
            "fraud_keywords_count": len(predictor.fraud_keywords),
            "sample_keywords": predictor.fraud_keywords[:10]
        }
    except Exception as e:
        return {"error": str(e)}

# Example usage and testing
if __name__ == "__main__":
    print("Testing Audio Fraud Predictor")
    print("=" * 50)
    
    try:
        # Test with model info
        info = get_audio_model_info()
        print("Model Info:")
        for key, value in info.items():
            print(f"  {key}: {value}")
        
        print("\nNote: To test with actual audio files, place them in the dataset directory")
        print("Supported formats: WAV, MP3, M4A, etc.")
        
        # Example of how to use:
        # result = predict_audio_risk("path/to/audio/file.wav")
        # print(f"Prediction: {result}")
        
    except Exception as e:
        print(f"Error during testing: {e}")
        print("Make sure to run train_audio_model.py first to create the model files.")
