import pickle
import time
import numpy as np
import cv2
from typing import Dict, Any, List, Optional
from pathlib import Path
from utils.alerts import format_risk_level, generate_recommendation

class VideoAnalysisService:
    def __init__(self):
        self.model_path = Path("ml_models/video_model.pkl")
        self.model = None
        self._load_models()
    
    def _load_models(self):
        """Load the video deepfake detection model"""
        try:
            if self.model_path.exists():
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
            else:
                print("⚠️ Video model not found, using rule-based analysis")
                self.model = None
        except Exception as e:
            print(f"Error loading video model: {e}")
            self.model = None
    
    def analyze_video(self, video_file_path: str, sender: str = None) -> Dict[str, Any]:
        """
        Analyze video file for deepfake detection
        
        Args:
            video_file_path: Path to video file
            sender: Sender information (optional)
        
        Returns:
            Analysis results dictionary
        """
        start_time = time.time()
        
        try:
            # Extract video features
            features = self._extract_video_features(video_file_path)
            
            # Analyze for deepfake
            deepfake_analysis = self._analyze_deepfake(features)
            
            # Perform facial analysis
            face_analysis = self._analyze_faces(video_file_path)
            
            # Calculate overall risk score
            risk_score = self._calculate_risk_score(deepfake_analysis, face_analysis)
            risk_level = format_risk_level(risk_score)
            
            # Generate indicators
            indicators = self._generate_indicators(deepfake_analysis, face_analysis)
            
            # Generate recommendation
            recommendation = generate_recommendation(risk_level, indicators, "video")
            
            # Get manipulation indicators
            manipulation_indicators = self._get_manipulation_indicators(deepfake_analysis, face_analysis)
            
            processing_time = time.time() - start_time
            
            return {
                "risk_score": int(risk_score),
                "risk_level": risk_level,
                "highlighted_indicators": indicators,
                "recommendation": recommendation,
                "confidence": float(deepfake_analysis["confidence"]),
                "analysis_details": {
                    "deepfake_detected": deepfake_analysis["is_deepfake"],
                    "deepfake_confidence": deepfake_analysis["confidence"],
                    "face_consistency": face_analysis["consistency_score"],
                    "blink_rate": face_analysis["blink_rate"],
                    "lip_sync_score": face_analysis["lip_sync_score"],
                    "lighting_variance": face_analysis["lighting_variance"]
                },
                "deepfake_detected": deepfake_analysis["is_deepfake"],
                "manipulation_indicators": manipulation_indicators,
                "face_analysis": face_analysis,
                "processing_time": processing_time
            }
            
        except Exception as e:
            print(f"Error analyzing video: {e}")
            return {
                "risk_score": 50,
                "risk_level": "Medium",
                "highlighted_indicators": ["Video processing error"],
                "recommendation": "Unable to analyze video. Please try again or contact support.",
                "confidence": 0.0,
                "analysis_details": {"error": str(e)},
                "deepfake_detected": False,
                "manipulation_indicators": [],
                "face_analysis": {},
                "processing_time": time.time() - start_time
            }
    
    def analyze_frames(self, video_file_path: str, frame_timestamps: List[float], analysis_type: str = "deepfake") -> Dict[str, Any]:
        """
        Analyze specific video frames
        
        Args:
            video_file_path: Path to video file
            frame_timestamps: List of timestamps to analyze
            analysis_type: Type of analysis to perform
        
        Returns:
            Frame analysis results
        """
        start_time = time.time()
        
        try:
            cap = cv2.VideoCapture(video_file_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            frame_results = []
            suspicious_frames = []
            
            for i, timestamp in enumerate(frame_timestamps):
                frame_number = int(timestamp * fps)
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
                
                ret, frame = cap.read()
                if not ret:
                    continue
                
                # Analyze frame based on type
                if analysis_type == "deepfake":
                    frame_analysis = self._analyze_frame_deepfake(frame)
                elif analysis_type == "lip_sync":
                    frame_analysis = self._analyze_frame_lip_sync(frame)
                elif analysis_type == "blink_pattern":
                    frame_analysis = self._analyze_frame_blink_pattern(frame)
                else:
                    frame_analysis = {"risk_score": 0, "confidence": 0.0, "indicators": []}
                
                frame_results.append({
                    "frame_index": i,
                    "timestamp": timestamp,
                    "frame_number": frame_number,
                    "analysis": frame_analysis
                })
                
                if frame_analysis["risk_score"] > 50:
                    suspicious_frames.append(i)
            
            cap.release()
            
            # Calculate overall risk score
            if frame_results:
                overall_risk_score = int(np.mean([result["analysis"]["risk_score"] for result in frame_results]))
            else:
                overall_risk_score = 0
            
            return {
                "frame_results": frame_results,
                "overall_risk_score": overall_risk_score,
                "suspicious_frames": suspicious_frames,
                "processing_time": time.time() - start_time
            }
            
        except Exception as e:
            print(f"Error analyzing frames: {e}")
            return {
                "frame_results": [],
                "overall_risk_score": 0,
                "suspicious_frames": [],
                "processing_time": time.time() - start_time,
                "error": str(e)
            }
    
    def _extract_video_features(self, video_file_path: str) -> np.ndarray:
        """Extract video features for analysis"""
        try:
            cap = cv2.VideoCapture(video_file_path)
            
            # Sample frames for analysis
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            duration = total_frames / fps if fps > 0 else 0
            
            # Sample frames evenly throughout the video
            sample_frames = min(10, total_frames)
            frame_indices = np.linspace(0, total_frames - 1, sample_frames, dtype=int)
            
            features = []
            
            for frame_idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                
                if ret:
                    # Extract basic features from frame
                    frame_features = self._extract_frame_features(frame)
                    features.extend(frame_features)
            
            cap.release()
            
            # Pad or truncate to fixed size
            target_size = 50  # 5 features * 10 frames
            if len(features) < target_size:
                features.extend([0.0] * (target_size - len(features)))
            else:
                features = features[:target_size]
            
            return np.array(features)
            
        except Exception as e:
            print(f"Error extracting video features: {e}")
            return np.zeros(50)
    
    def _extract_frame_features(self, frame) -> List[float]:
        """Extract features from a single frame"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Basic features
            features = []
            
            # Brightness
            brightness = np.mean(gray)
            features.append(brightness)
            
            # Contrast
            contrast = np.std(gray)
            features.append(contrast)
            
            # Edge density
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
            features.append(edge_density)
            
            # Texture (using Laplacian variance)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            features.append(laplacian_var)
            
            # Histogram entropy
            hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
            hist = hist.flatten()
            hist = hist / hist.sum()
            entropy = -np.sum(hist * np.log2(hist + 1e-10))
            features.append(entropy)
            
            return features
            
        except Exception as e:
            print(f"Error extracting frame features: {e}")
            return [0.0, 0.0, 0.0, 0.0, 0.0]
    
    def _analyze_deepfake(self, features: np.ndarray) -> Dict[str, Any]:
        """Analyze video for deepfake detection"""
        if self.model:
            try:
                deepfake_prob = self.model.predict_proba(features)[0][1]
                is_deepfake = deepfake_prob > 0.5
                confidence = deepfake_prob
            except Exception as e:
                print(f"Error in model prediction: {e}")
                deepfake_prob = 0.3
                is_deepfake = False
                confidence = 0.3
        else:
            # Rule-based analysis
            deepfake_prob = self._rule_based_deepfake_analysis(features)
            is_deepfake = deepfake_prob > 0.5
            confidence = deepfake_prob
        
        return {
            "is_deepfake": is_deepfake,
            "confidence": confidence,
            "probability": deepfake_prob
        }
    
    def _rule_based_deepfake_analysis(self, features: np.ndarray) -> float:
        """Rule-based deepfake detection"""
        if len(features) < 10:
            return 0.3
        
        # Analyze feature consistency across frames
        frame_features = np.array(features).reshape(-1, 5)
        
        # Check for unnatural consistency (deepfakes often have too much consistency)
        feature_variance = np.var(frame_features, axis=0)
        avg_variance = np.mean(feature_variance)
        
        # Check for unnatural patterns
        score = 0.0
        
        if avg_variance < 100:  # Too consistent
            score += 0.4
        
        # Check for edge artifacts
        edge_densities = frame_features[:, 2]
        edge_std = np.std(edge_densities)
        if edge_std > 0.1:  # Inconsistent edge patterns
            score += 0.3
        
        # Check for brightness inconsistencies
        brightnesses = frame_features[:, 0]
        brightness_std = np.std(brightnesses)
        if brightness_std > 50:  # Inconsistent lighting
            score += 0.3
        
        return min(1.0, score)
    
    def _analyze_faces(self, video_file_path: str) -> Dict[str, Any]:
        """Analyze faces in video for consistency"""
        try:
            cap = cv2.VideoCapture(video_file_path)
            
            # Sample frames for face analysis
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            sample_frames = min(5, total_frames)
            frame_indices = np.linspace(0, total_frames - 1, sample_frames, dtype=int)
            
            face_features = []
            
            for frame_idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                
                if ret:
                    # Simple face analysis (placeholder)
                    face_feature = self._analyze_frame_face(frame)
                    face_features.append(face_feature)
            
            cap.release()
            
            if not face_features:
                return {
                    "consistency_score": 0.5,
                    "blink_rate": 0.0,
                    "lip_sync_score": 0.5,
                    "lighting_variance": 0.0
                }
            
            # Calculate consistency metrics
            face_features = np.array(face_features)
            consistency_score = 1.0 - np.std(face_features) / (np.mean(face_features) + 1e-10)
            consistency_score = max(0.0, min(1.0, consistency_score))
            
            return {
                "consistency_score": consistency_score,
                "blink_rate": 0.2,  # Placeholder
                "lip_sync_score": 0.7,  # Placeholder
                "lighting_variance": np.var(face_features) if len(face_features) > 1 else 0.0
            }
            
        except Exception as e:
            print(f"Error analyzing faces: {e}")
            return {
                "consistency_score": 0.5,
                "blink_rate": 0.0,
                "lip_sync_score": 0.5,
                "lighting_variance": 0.0
            }
    
    def _analyze_frame_face(self, frame) -> float:
        """Analyze face in a single frame (placeholder)"""
        # This is a placeholder - in reality, you'd use face detection libraries
        # like dlib, MTCNN, or MediaPipe
        return np.random.random()
    
    def _analyze_frame_deepfake(self, frame) -> Dict[str, Any]:
        """Analyze single frame for deepfake indicators"""
        # Placeholder analysis
        risk_score = np.random.randint(0, 100)
        confidence = np.random.random()
        
        return {
            "risk_score": risk_score,
            "confidence": confidence,
            "indicators": ["Potential manipulation detected"] if risk_score > 50 else []
        }
    
    def _analyze_frame_lip_sync(self, frame) -> Dict[str, Any]:
        """Analyze frame for lip sync issues"""
        # Placeholder analysis
        lip_sync_score = np.random.random()
        risk_score = int((1 - lip_sync_score) * 100)
        
        return {
            "risk_score": risk_score,
            "confidence": 0.7,
            "indicators": ["Lip sync mismatch"] if risk_score > 50 else []
        }
    
    def _analyze_frame_blink_pattern(self, frame) -> Dict[str, Any]:
        """Analyze frame for unnatural blink patterns"""
        # Placeholder analysis
        blink_rate = np.random.random()
        risk_score = int(abs(blink_rate - 0.2) * 200)  # Normal blink rate ~0.2
        
        return {
            "risk_score": min(100, risk_score),
            "confidence": 0.6,
            "indicators": ["Unnatural blink pattern"] if risk_score > 50 else []
        }
    
    def _calculate_risk_score(self, deepfake_analysis: Dict, face_analysis: Dict) -> float:
        """Calculate overall risk score"""
        deepfake_score = deepfake_analysis["confidence"] * 70
        face_score = (1 - face_analysis["consistency_score"]) * 30
        
        return min(100, deepfake_score + face_score)
    
    def _generate_indicators(self, deepfake_analysis: Dict, face_analysis: Dict) -> List[str]:
        """Generate list of risk indicators"""
        indicators = []
        
        if deepfake_analysis["is_deepfake"]:
            indicators.append("Deepfake manipulation detected")
        
        if deepfake_analysis["confidence"] > 0.7:
            indicators.append("High confidence in video manipulation")
        
        if face_analysis["consistency_score"] < 0.5:
            indicators.append("Inconsistent facial features")
        
        if face_analysis["blink_rate"] < 0.1 or face_analysis["blink_rate"] > 0.8:
            indicators.append("Unnatural blink pattern")
        
        if face_analysis["lip_sync_score"] < 0.3:
            indicators.append("Poor lip synchronization")
        
        return indicators
    
    def _get_manipulation_indicators(self, deepfake_analysis: Dict, face_analysis: Dict) -> List[str]:
        """Get specific manipulation indicators"""
        indicators = []
        
        if deepfake_analysis["is_deepfake"]:
            indicators.append("Synthetic video generation")
        
        if face_analysis["consistency_score"] < 0.3:
            indicators.append("Facial feature inconsistency")
        
        if face_analysis["lighting_variance"] > 100:
            indicators.append("Inconsistent lighting patterns")
        
        return indicators
