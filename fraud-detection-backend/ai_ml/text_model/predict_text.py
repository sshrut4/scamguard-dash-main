"""
Text-based fraud detection prediction script.
Loads trained model and provides prediction functions for integration with FastAPI backend.
"""

import pickle
import os
import re
import numpy as np
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import nltk

# Download required NLTK data if not present
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class TextFraudPredictor:
    def __init__(self, model_dir=None):
        if model_dir is None:
            model_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.model_dir = model_dir
        self.model = None
        self.vectorizer = None
        self.label_encoder = None
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        self.load_model()
    
    def load_model(self):
        """Load the trained model, vectorizer, and label encoder."""
        try:
            # Load model
            model_path = os.path.join(self.model_dir, 'fraud_model.pkl')
            with open(model_path, 'rb') as f:
                self.model = pickle.load(f)
            
            # Load vectorizer
            vectorizer_path = os.path.join(self.model_dir, 'vectorizer.pkl')
            with open(vectorizer_path, 'rb') as f:
                self.vectorizer = pickle.load(f)
            
            # Load label encoder
            encoder_path = os.path.join(self.model_dir, 'label_encoder.pkl')
            with open(encoder_path, 'rb') as f:
                self.label_encoder = pickle.load(f)
            
            print(f"✅ Model loaded successfully from {self.model_dir}")
            
        except FileNotFoundError as e:
            print(f"❌ Model files not found: {e}")
            print("Please run train_text_model.py first to train the model.")
            raise
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            raise
    
    def preprocess_text(self, text):
        """Clean and preprocess text data (same as training)."""
        if not text or text.strip() == "":
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove phone numbers
        text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '', text)
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Tokenize and remove stopwords
        words = text.split()
        words = [self.stemmer.stem(word) for word in words if word not in self.stop_words and len(word) > 2]
        
        return ' '.join(words)
    
    def predict_single(self, text):
        """Predict fraud risk for a single text message."""
        if not self.model:
            raise ValueError("Model not loaded. Please check model files.")
        
        # Preprocess text
        processed_text = self.preprocess_text(text)
        
        if not processed_text:
            return {
                "label": "safe",
                "confidence": 0.5,
                "risk_level": "low",
                "processed_text": processed_text
            }
        
        # Vectorize
        text_vector = self.vectorizer.transform([processed_text])
        
        # Predict
        prediction = self.model.predict(text_vector)[0]
        probabilities = self.model.predict_proba(text_vector)[0]
        
        # Get label
        predicted_label = self.label_encoder.inverse_transform([prediction])[0]
        
        # Get confidence (probability of predicted class)
        confidence = probabilities[prediction]
        
        # Determine risk level
        risk_level = self._get_risk_level(predicted_label, confidence)
        
        return {
            "label": predicted_label,
            "confidence": float(confidence),
            "risk_level": risk_level,
            "processed_text": processed_text,
            "probabilities": {
                label: float(prob) for label, prob in 
                zip(self.label_encoder.classes_, probabilities)
            }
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
        elif label == "suspicious":
            if confidence >= 0.7:
                return "medium"
            else:
                return "low"
        else:  # safe
            return "low"
    
    def predict_batch(self, texts):
        """Predict fraud risk for multiple text messages."""
        results = []
        for text in texts:
            try:
                result = self.predict_single(text)
                results.append(result)
            except Exception as e:
                results.append({
                    "label": "error",
                    "confidence": 0.0,
                    "risk_level": "unknown",
                    "error": str(e)
                })
        return results
    
    def get_fraud_keywords(self):
        """Get top fraud indicator keywords from the model."""
        if not self.model or not hasattr(self.model, 'coef_'):
            return []
        
        feature_names = self.vectorizer.get_feature_names_out()
        coefficients = self.model.coef_[0] if len(self.label_encoder.classes_) == 2 else self.model.coef_
        
        # Get top fraud indicators
        if len(self.label_encoder.classes_) == 2:
            top_indices = np.argsort(coefficients)[-20:]
        else:
            # For multi-class, get features with highest coefficients for fraudulent class
            fraud_idx = list(self.label_encoder.classes_).index('fraudulent')
            top_indices = np.argsort(coefficients[fraud_idx])[-20:]
        
        return [feature_names[idx] for idx in reversed(top_indices)]

# Global predictor instance
_predictor = None

def get_predictor():
    """Get or create the global predictor instance."""
    global _predictor
    if _predictor is None:
        _predictor = TextFraudPredictor()
    return _predictor

def predict_text_risk(text):
    """
    Main prediction function for integration with FastAPI backend.
    
    Args:
        text (str): Text message to analyze
        
    Returns:
        dict: Prediction result with label, confidence, and risk level
    """
    try:
        predictor = get_predictor()
        return predictor.predict_single(text)
    except Exception as e:
        return {
            "label": "error",
            "confidence": 0.0,
            "risk_level": "unknown",
            "error": str(e)
        }

def predict_text_batch(texts):
    """
    Batch prediction function for multiple texts.
    
    Args:
        texts (list): List of text messages to analyze
        
    Returns:
        list: List of prediction results
    """
    try:
        predictor = get_predictor()
        return predictor.predict_batch(texts)
    except Exception as e:
        return [{
            "label": "error",
            "confidence": 0.0,
            "risk_level": "unknown",
            "error": str(e)
        } for _ in texts]

def get_model_info():
    """Get information about the loaded model."""
    try:
        predictor = get_predictor()
        return {
            "model_type": "Logistic Regression",
            "vectorizer": "TF-IDF",
            "classes": list(predictor.label_encoder.classes_),
            "features": len(predictor.vectorizer.get_feature_names_out()),
            "fraud_keywords": predictor.get_fraud_keywords()[:10]  # Top 10
        }
    except Exception as e:
        return {"error": str(e)}

# Example usage and testing
if __name__ == "__main__":
    # Test the predictor
    test_messages = [
        "Congratulations! You've won $50,000! Click this link to claim your prize!",
        "Your Amazon order has been shipped and will arrive tomorrow.",
        "URGENT: Your bank account has been compromised. Call now!",
        "Meeting reminder: Team standup at 10 AM in conference room B.",
        "Your credit card was used for a $500 purchase. If this wasn't you, call us."
    ]
    
    print("Testing Text Fraud Predictor")
    print("=" * 50)
    
    try:
        for i, message in enumerate(test_messages, 1):
            result = predict_text_risk(message)
            print(f"\nTest {i}:")
            print(f"Message: {message}")
            print(f"Prediction: {result['label']}")
            print(f"Confidence: {result['confidence']:.3f}")
            print(f"Risk Level: {result['risk_level']}")
            
        print(f"\nModel Info:")
        info = get_model_info()
        for key, value in info.items():
            print(f"{key}: {value}")
            
    except Exception as e:
        print(f"Error during testing: {e}")
        print("Make sure to run train_text_model.py first to create the model files.")
