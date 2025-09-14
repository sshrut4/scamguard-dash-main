import pickle
import time
import numpy as np
from typing import Dict, Any, Optional
from pathlib import Path
import librosa
import speech_recognition as sr
from utils.alerts import format_risk_level, generate_recommendation

class AudioAnalysisService:
    def __init__(self):
        self.model_path = Path("ml_models/audio_model.pkl")
        self.model = None
        self.recognizer = sr.Recognizer()
        self._load_models()
    
    def _load_models(self):
        """Load the audio spoofing detection model"""
        try:
            if self.model_path.exists():
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
            else:
                print("⚠️ Audio model not found, using rule-based analysis")
                self.model = None
        except Exception as e:
            print(f"Error loading audio model: {e}")
            self.model = None
    
    def analyze_audio(self, audio_file_path: str, sender: str = None) -> Dict[str, Any]:
        """
        Analyze audio file for voice spoofing and scam indicators
        
        Args:
            audio_file_path: Path to audio file
            sender: Sender information (optional)
        
        Returns:
            Analysis results dictionary
        """
        start_time = time.time()
        
        try:
            # Extract audio features
            features = self._extract_audio_features(audio_file_path)
            
            # Transcribe audio to text
            transcription = self._transcribe_audio(audio_file_path)
            
            # Analyze for spoofing
            spoofing_analysis = self._analyze_spoofing(features)
            
            # Analyze transcribed text for scam indicators
            text_analysis = self._analyze_transcription(transcription)
            
            # Calculate overall risk score
            risk_score = self._calculate_risk_score(spoofing_analysis, text_analysis)
            risk_level = format_risk_level(risk_score)
            
            # Generate indicators
            indicators = self._generate_indicators(spoofing_analysis, text_analysis)
            
            # Generate recommendation
            recommendation = generate_recommendation(risk_level, indicators, "audio")
            
            # Assess audio quality
            audio_quality = self._assess_audio_quality(features)
            
            processing_time = time.time() - start_time
            
            return {
                "risk_score": int(risk_score),
                "risk_level": risk_level,
                "highlighted_indicators": indicators,
                "recommendation": recommendation,
                "confidence": float(spoofing_analysis["confidence"]),
                "analysis_details": {
                    "spoofing_detected": spoofing_analysis["is_spoofed"],
                    "spoofing_confidence": spoofing_analysis["confidence"],
                    "audio_quality": audio_quality,
                    "transcription_confidence": text_analysis["transcription_confidence"],
                    "text_risk_score": text_analysis["risk_score"],
                    "suspicious_keywords": text_analysis["suspicious_keywords"]
                },
                "transcription": transcription,
                "spoofing_detected": spoofing_analysis["is_spoofed"],
                "audio_quality": audio_quality,
                "processing_time": processing_time
            }
            
        except Exception as e:
            print(f"Error analyzing audio: {e}")
            return {
                "risk_score": 50,
                "risk_level": "Medium",
                "highlighted_indicators": ["Audio processing error"],
                "recommendation": "Unable to analyze audio. Please try again or contact support.",
                "confidence": 0.0,
                "analysis_details": {"error": str(e)},
                "transcription": "",
                "spoofing_detected": False,
                "audio_quality": "Unknown",
                "processing_time": time.time() - start_time
            }
    
    def transcribe_audio(self, audio_file_path: str, language: str = "en") -> Dict[str, Any]:
        """
        Transcribe audio file to text
        
        Args:
            audio_file_path: Path to audio file
            language: Language code for transcription
        
        Returns:
            Transcription results
        """
        start_time = time.time()
        
        try:
            with sr.AudioFile(audio_file_path) as source:
                audio_data = self.recognizer.record(source)
            
            transcription = self.recognizer.recognize_google(audio_data, language=language)
            confidence = 0.8  # Placeholder confidence
            
            return {
                "transcription": transcription,
                "confidence": confidence,
                "language_detected": language,
                "processing_time": time.time() - start_time
            }
            
        except sr.UnknownValueError:
            return {
                "transcription": "",
                "confidence": 0.0,
                "language_detected": language,
                "processing_time": time.time() - start_time,
                "error": "Could not understand audio"
            }
        except Exception as e:
            return {
                "transcription": "",
                "confidence": 0.0,
                "language_detected": language,
                "processing_time": time.time() - start_time,
                "error": str(e)
            }
    
    def _extract_audio_features(self, audio_file_path: str) -> np.ndarray:
        """Extract audio features for analysis"""
        try:
            # Load audio file
            y, sr = librosa.load(audio_file_path)
            
            # Extract basic features
            spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
            zero_crossing_rate = np.mean(librosa.feature.zero_crossing_rate(y))
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            mfcc_mean = np.mean(mfccs, axis=1)
            
            # Combine features
            features = np.array([
                spectral_centroid,
                zero_crossing_rate,
                mfcc_mean[0],
                mfcc_mean[1],
                mfcc_mean[2]
            ])
            
            return features
            
        except Exception as e:
            print(f"Error extracting audio features: {e}")
            return np.array([0.0, 0.0, 0.0, 0.0, 0.0])
    
    def _transcribe_audio(self, audio_file_path: str) -> str:
        """Transcribe audio to text"""
        try:
            with sr.AudioFile(audio_file_path) as source:
                audio_data = self.recognizer.record(source)
            
            return self.recognizer.recognize_google(audio_data)
            
        except Exception as e:
            print(f"Error transcribing audio: {e}")
            return ""
    
    def _analyze_spoofing(self, features: np.ndarray) -> Dict[str, Any]:
        """Analyze audio for voice spoofing"""
        if self.model:
            try:
                spoofing_prob = self.model.predict_proba(features)[0][1]
                is_spoofed = spoofing_prob > 0.5
                confidence = spoofing_prob
            except Exception as e:
                print(f"Error in model prediction: {e}")
                spoofing_prob = 0.3
                is_spoofed = False
                confidence = 0.3
        else:
            # Rule-based analysis
            spoofing_prob = self._rule_based_spoofing_analysis(features)
            is_spoofed = spoofing_prob > 0.5
            confidence = spoofing_prob
        
        return {
            "is_spoofed": is_spoofed,
            "confidence": confidence,
            "probability": spoofing_prob
        }
    
    def _rule_based_spoofing_analysis(self, features: np.ndarray) -> float:
        """Rule-based spoofing detection"""
        if len(features) < 5:
            return 0.3
        
        spectral_centroid, zero_crossing_rate, mfcc_1, mfcc_2, mfcc_3 = features[:5]
        
        # Simple heuristics for spoofing detection
        score = 0.0
        
        # Check for unnatural spectral characteristics
        if spectral_centroid < 1000 or spectral_centroid > 8000:
            score += 0.3
        
        # Check for unusual zero crossing rate
        if zero_crossing_rate < 0.01 or zero_crossing_rate > 0.3:
            score += 0.2
        
        # Check for MFCC consistency
        mfcc_std = np.std([mfcc_1, mfcc_2, mfcc_3])
        if mfcc_std < 0.1:
            score += 0.4
        
        return min(1.0, score)
    
    def _analyze_transcription(self, transcription: str) -> Dict[str, Any]:
        """Analyze transcribed text for scam indicators"""
        if not transcription:
            return {
                "risk_score": 0,
                "suspicious_keywords": [],
                "transcription_confidence": 0.0
            }
        
        # Simple keyword analysis
        suspicious_keywords = [
            "urgent", "immediately", "verify", "account", "suspended",
            "click", "link", "confirm", "personal", "information"
        ]
        
        found_keywords = []
        transcription_lower = transcription.lower()
        
        for keyword in suspicious_keywords:
            if keyword in transcription_lower:
                found_keywords.append(keyword)
        
        # Calculate risk score based on keywords
        risk_score = min(100, len(found_keywords) * 20)
        
        return {
            "risk_score": risk_score,
            "suspicious_keywords": found_keywords,
            "transcription_confidence": 0.8
        }
    
    def _calculate_risk_score(self, spoofing_analysis: Dict, text_analysis: Dict) -> float:
        """Calculate overall risk score"""
        spoofing_score = spoofing_analysis["confidence"] * 60
        text_score = text_analysis["risk_score"] * 0.4
        
        return min(100, spoofing_score + text_score)
    
    def _generate_indicators(self, spoofing_analysis: Dict, text_analysis: Dict) -> list:
        """Generate list of risk indicators"""
        indicators = []
        
        if spoofing_analysis["is_spoofed"]:
            indicators.append("Voice spoofing detected")
        
        if spoofing_analysis["confidence"] > 0.7:
            indicators.append("High confidence in synthetic voice")
        
        if text_analysis["suspicious_keywords"]:
            indicators.extend([f"Suspicious keyword: {kw}" for kw in text_analysis["suspicious_keywords"][:3]])
        
        if text_analysis["risk_score"] > 50:
            indicators.append("High-risk content in transcription")
        
        return indicators
    
    def _assess_audio_quality(self, features: np.ndarray) -> str:
        """Assess audio quality"""
        if len(features) < 5:
            return "Poor"
        
        spectral_centroid, zero_crossing_rate = features[0], features[1]
        
        # Simple quality assessment
        if spectral_centroid > 2000 and 0.01 < zero_crossing_rate < 0.2:
            return "Good"
        elif spectral_centroid > 1000 and 0.005 < zero_crossing_rate < 0.3:
            return "Fair"
        else:
            return "Poor"
