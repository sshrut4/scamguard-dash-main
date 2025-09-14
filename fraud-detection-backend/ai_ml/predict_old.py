"""
Prediction Module for Fraud Detection

This module loads the trained model and provides prediction functionality
for the FastAPI backend to detect fraudulent text content.
"""

import os
import pickle
import joblib
from typing import Dict, Optional
import warnings
warnings.filterwarnings('ignore')

from utils import preprocess_text


class FraudPredictor:
    """
    Fraud prediction class that loads trained models and makes predictions.
    """
    
    def __init__(self, model_dir: str = '.'):
        """
        Initialize the fraud predictor.
        
        Args:
            model_dir (str): Directory containing the saved model files
        """
        self.model_dir = model_dir
        self.model = None
        self.vectorizer = None
        self.training_stats = None
        self.is_loaded = False
        
        # Try to load models on initialization
        self.load_models()
    
    def load_models(self) -> bool:
        """
        Load the trained model and vectorizer from disk.
        
        Returns:
            bool: True if models loaded successfully, False otherwise
        """
        try:
            # Load model
            model_path = os.path.join(self.model_dir, 'fraud_model.pkl')
            if os.path.exists(model_path):
                self.model = joblib.load(model_path)
                print(f"Model loaded from {model_path}")
            else:
                print(f"Model file not found: {model_path}")
                return False
            
            # Load vectorizer
            vectorizer_path = os.path.join(self.model_dir, 'vectorizer.pkl')
            if os.path.exists(vectorizer_path):
                self.vectorizer = joblib.load(vectorizer_path)
                print(f"Vectorizer loaded from {vectorizer_path}")
            else:
                print(f"Vectorizer file not found: {vectorizer_path}")
                return False
            
            # Load training statistics (optional)
            stats_path = os.path.join(self.model_dir, 'training_stats.pkl')
            if os.path.exists(stats_path):
                with open(stats_path, 'rb') as f:
                    self.training_stats = pickle.load(f)
                print(f"Training statistics loaded from {stats_path}")
            
            self.is_loaded = True
            print("All models loaded successfully!")
            return True
            
        except Exception as e:
            print(f"Error loading models: {str(e)}")
            self.is_loaded = False
            return False
    
    def predict_risk(self, text: str) -> Dict[str, any]:
        """
        Predict fraud risk for a given text.
        
        Args:
            text (str): Text to analyze for fraud risk
            
        Returns:
            dict: Prediction result with confidence scores
        """
        if not self.is_loaded:
            return {
                'error': 'Models not loaded. Please train the model first.',
                'text': text,
                'prediction': 'unknown',
                'confidence': 0.0
            }
        
        if not text or not isinstance(text, str):
            return {
                'error': 'Invalid input text',
                'text': text,
                'prediction': 'unknown',
                'confidence': 0.0
            }
        
        try:
            # Preprocess the text
            processed_text = preprocess_text(text)
            
            if not processed_text:
                return {
                    'text': text,
                    'prediction': 'safe',
                    'confidence': 0.5,
                    'note': 'Empty text after preprocessing, defaulting to safe'
                }
            
            # Vectorize the text
            text_vectorized = self.vectorizer.transform([processed_text])
            
            # Make prediction
            prediction = self.model.predict(text_vectorized)[0]
            probabilities = self.model.predict_proba(text_vectorized)[0]
            
            # Get class names and create probability dictionary
            classes = self.model.classes_
            prob_dict = {cls: float(prob) for cls, prob in zip(classes, probabilities)}
            
            # Get confidence (highest probability)
            confidence = float(max(probabilities))
            
            # Determine risk level based on prediction and confidence
            risk_level = self._determine_risk_level(prediction, confidence)
            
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
    
    def _determine_risk_level(self, prediction: str, confidence: float) -> str:
        """
        Determine risk level based on prediction and confidence.
        
        Args:
            prediction (str): Model prediction
            confidence (float): Prediction confidence
            
        Returns:
            str: Risk level (low, medium, high, critical)
        """
        if prediction == 'fraudulent':
            if confidence >= 0.9:
                return 'critical'
            elif confidence >= 0.7:
                return 'high'
            else:
                return 'medium'
        elif prediction == 'suspicious':
            if confidence >= 0.8:
                return 'medium'
            else:
                return 'low'
        else:  # safe
            return 'low'
    
    def batch_predict(self, texts: list) -> list:
        """
        Make predictions on a batch of texts.
        
        Args:
            texts (list): List of texts to analyze
            
        Returns:
            list: List of prediction results
        """
        results = []
        for text in texts:
            result = self.predict_risk(text)
            results.append(result)
        return results
    
    def get_model_info(self) -> Dict[str, any]:
        """
        Get information about the loaded model.
        
        Returns:
            dict: Model information and statistics
        """
        if not self.is_loaded:
            return {'error': 'Models not loaded'}
        
        info = {
            'model_loaded': self.is_loaded,
            'model_type': type(self.model).__name__,
            'vectorizer_type': type(self.vectorizer).__name__,
            'vocabulary_size': len(self.vectorizer.vocabulary_) if self.vectorizer else 0,
            'classes': list(self.model.classes_) if self.model else []
        }
        
        if self.training_stats:
            info.update(self.training_stats)
        
        return info


# Global predictor instance
_predictor = None


def get_predictor(model_dir: str = '.') -> FraudPredictor:
    """
    Get or create a global predictor instance.
    
    Args:
        model_dir (str): Directory containing model files
        
    Returns:
        FraudPredictor: Predictor instance
    """
    global _predictor
    if _predictor is None:
        _predictor = FraudPredictor(model_dir)
    return _predictor


def predict_risk(text: str, model_dir: str = '.') -> Dict[str, any]:
    """
    Convenience function to predict fraud risk for a text.
    This is the main function that should be imported by the backend.
    
    Args:
        text (str): Text to analyze
        model_dir (str): Directory containing model files
        
    Returns:
        dict: Prediction result
    """
    predictor = get_predictor(model_dir)
    return predictor.predict_risk(text)


def main():
    """
    Test the prediction functionality.
    """
    print("=== Fraud Detection Prediction Test ===\n")
    
    # Initialize predictor
    predictor = FraudPredictor()
    
    if not predictor.is_loaded:
        print("Models not loaded. Please run 'python model.py' first to train the model.")
        return
    
    # Test samples
    test_samples = [
        "Congratulations! You won a free lottery worth $10000! Click here now!",
        "Your meeting is scheduled for tomorrow at 3 PM in the conference room",
        "URGENT: Your account will be suspended in 24 hours! Verify immediately!",
        "Thank you for your purchase. Your order will arrive in 2-3 business days",
        "FINAL NOTICE: Pay your debt or face legal action within 48 hours!",
        "Reminder: Your dentist appointment is next Tuesday at 2 PM"
    ]
    
    print("Testing predictions on sample texts:\n")
    
    for i, text in enumerate(test_samples, 1):
        result = predictor.predict_risk(text)
        
        print(f"Sample {i}:")
        print(f"Text: {text}")
        print(f"Prediction: {result['prediction']}")
        print(f"Confidence: {result['confidence']:.3f}")
        print(f"Risk Level: {result['risk_level']}")
        
        if 'probabilities' in result:
            print("Probabilities:")
            for label, prob in result['probabilities'].items():
                print(f"  {label}: {prob:.3f}")
        
        print("-" * 50)
    
    # Show model info
    print("\nModel Information:")
    info = predictor.get_model_info()
    for key, value in info.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
