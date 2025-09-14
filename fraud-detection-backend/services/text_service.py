import pickle
import json
import time
import re
from typing import List, Dict, Any, Tuple
from pathlib import Path
from utils.alerts import format_risk_level, generate_recommendation, format_analysis_details
from utils.explainability import highlight_suspicious_keywords, analyze_urgency_patterns, detect_phishing_patterns

class TextAnalysisService:
    def __init__(self):
        self.model_path = Path("ml_models/text_model.pkl")
        self.keywords_path = Path("ml_models/keyword_list.json")
        self.model = None
        self.keywords = None
        self._load_models()
    
    def _load_models(self):
        """Load the text classification model and keywords"""
        try:
            # Load the ML model
            if self.model_path.exists():
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
            else:
                print("⚠️ Text model not found, using rule-based analysis")
                self.model = None
            
            # Load keywords
            if self.keywords_path.exists():
                with open(self.keywords_path, 'r') as f:
                    self.keywords = json.load(f)
            else:
                # Fallback keywords
                self.keywords = {
                    "high_risk_keywords": ["urgent", "suspended", "click here", "verify account"],
                    "medium_risk_keywords": ["account", "security", "payment"],
                    "low_risk_keywords": ["thank you", "welcome", "update"]
                }
        except Exception as e:
            print(f"Error loading models: {e}")
            self.model = None
            self.keywords = {"high_risk_keywords": [], "medium_risk_keywords": [], "low_risk_keywords": []}
    
    def analyze_text(self, text: str, sender: str = None) -> Dict[str, Any]:
        """
        Analyze text for scam indicators
        
        Args:
            text: Text content to analyze
            sender: Sender information (optional)
        
        Returns:
            Analysis results dictionary
        """
        start_time = time.time()
        
        # Get all keywords
        all_keywords = (
            self.keywords.get("high_risk_keywords", []) +
            self.keywords.get("medium_risk_keywords", []) +
            self.keywords.get("low_risk_keywords", [])
        )
        
        # Find suspicious keywords
        found_keywords = self._find_keywords(text, all_keywords)
        
        # Analyze urgency patterns
        urgency_analysis = analyze_urgency_patterns(text)
        
        # Detect phishing patterns
        phishing_analysis = detect_phishing_patterns(text)
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(found_keywords, urgency_analysis, phishing_analysis)
        
        # Get risk level
        risk_level = format_risk_level(risk_score)
        
        # Generate recommendation
        recommendation = generate_recommendation(risk_level, found_keywords, "text")
        
        # Get model prediction if available
        model_confidence = 0.5
        if self.model:
            try:
                prediction = self.model.predict([text])[0]
                model_confidence = self.model.predict_proba([text])[0][1] if hasattr(self.model, 'predict_proba') else 0.5
            except Exception as e:
                print(f"Error in model prediction: {e}")
                prediction = 1 if risk_score > 50 else 0
        
        # Create analysis details
        analysis_details = {
            "keywords_found": len(found_keywords),
            "urgency_score": urgency_analysis["urgency_score"],
            "suspicious_patterns": phishing_analysis["suspicious_elements"],
            "confidence_breakdown": {
                "keyword_analysis": min(1.0, len(found_keywords) / 10),
                "urgency_analysis": urgency_analysis["urgency_score"],
                "phishing_analysis": phishing_analysis["confidence"],
                "model_prediction": model_confidence
            },
            "processing_notes": [
                f"Analyzed {len(text)} characters",
                f"Found {len(found_keywords)} suspicious keywords",
                f"Urgency score: {urgency_analysis['urgency_score']:.2f}"
            ]
        }
        
        processing_time = time.time() - start_time
        
        return {
            "risk_score": int(risk_score),
            "risk_level": risk_level,
            "highlighted_indicators": found_keywords,
            "recommendation": recommendation,
            "confidence": float(model_confidence),
            "analysis_details": analysis_details,
            "processing_time": processing_time
        }
    
    def _find_keywords(self, text: str, keywords: List[str]) -> List[str]:
        """Find suspicious keywords in text"""
        found_keywords = []
        text_lower = text.lower()
        
        for keyword in keywords:
            if keyword.lower() in text_lower:
                found_keywords.append(keyword)
        
        return found_keywords
    
    def _calculate_risk_score(self, keywords: List[str], urgency_analysis: Dict, phishing_analysis: Dict) -> float:
        """Calculate overall risk score based on various factors"""
        score = 0.0
        
        # Keyword scoring
        high_risk_keywords = self.keywords.get("high_risk_keywords", [])
        medium_risk_keywords = self.keywords.get("medium_risk_keywords", [])
        low_risk_keywords = self.keywords.get("low_risk_keywords", [])
        
        for keyword in keywords:
            if keyword in high_risk_keywords:
                score += 15
            elif keyword in medium_risk_keywords:
                score += 8
            elif keyword in low_risk_keywords:
                score += 3
        
        # Urgency scoring
        score += urgency_analysis["urgency_score"] * 20
        
        # Phishing pattern scoring
        score += phishing_analysis["risk_indicators"] * 5
        
        # Cap the score at 100
        return min(100.0, score)
    
    def get_keywords(self) -> Dict[str, List[str]]:
        """Get categorized keywords"""
        return {
            "high_risk": self.keywords.get("high_risk_keywords", []),
            "medium_risk": self.keywords.get("medium_risk_keywords", []),
            "low_risk": self.keywords.get("low_risk_keywords", []),
            "total_count": sum(len(keywords) for keywords in self.keywords.values())
        }
    
    def highlight_text(self, text: str) -> List[Dict[str, Any]]:
        """Highlight suspicious keywords in text with context"""
        all_keywords = (
            self.keywords.get("high_risk_keywords", []) +
            self.keywords.get("medium_risk_keywords", []) +
            self.keywords.get("low_risk_keywords", [])
        )
        
        return highlight_suspicious_keywords(text, all_keywords)
    
    def get_analysis_explanation(self, text: str) -> str:
        """Get detailed explanation of the analysis"""
        analysis = self.analyze_text(text)
        
        explanations = []
        
        if analysis["analysis_details"]["keywords_found"] > 0:
            explanations.append(f"Found {analysis['analysis_details']['keywords_found']} suspicious keywords")
        
        if analysis["analysis_details"]["urgency_score"] > 0.5:
            explanations.append("High urgency language detected")
        
        if analysis["analysis_details"]["suspicious_patterns"]:
            explanations.append(f"Detected {len(analysis['analysis_details']['suspicious_patterns'])} suspicious patterns")
        
        if not explanations:
            explanations.append("No obvious scam indicators detected")
        
        return ". ".join(explanations) + "."
