"""
Script to create placeholder ML models for the fraud detection system
"""

import pickle
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
import os

def create_text_model():
    """Create a placeholder text classification model"""
    
    # Sample training data (in a real system, this would be much larger)
    sample_texts = [
        "URGENT: Your account will be suspended. Click here to verify.",
        "Congratulations! You won $1000. Claim your prize now!",
        "Verify your account information immediately.",
        "Thank you for your recent purchase. Your order has been shipped.",
        "Your monthly statement is ready for review.",
        "Security alert: Unusual activity detected on your account.",
        "Update your payment information to avoid service interruption.",
        "Your subscription will renew automatically next month.",
        "Click the link below to confirm your identity.",
        "Limited time offer: 50% off all products.",
        "Your account has been locked due to suspicious activity.",
        "Please verify your email address to continue.",
        "Free money! No strings attached. Click here now!",
        "Your package has been delivered successfully.",
        "Account verification required for security purposes."
    ]
    
    sample_labels = [
        1, 1, 1, 0, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1  # 1 = scam, 0 = legitimate
    ]
    
    # Create a simple pipeline
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=1000, stop_words='english')),
        ('classifier', LogisticRegression(random_state=42))
    ])
    
    # Train the model
    pipeline.fit(sample_texts, sample_labels)
    
    # Save the model
    with open('text_model.pkl', 'wb') as f:
        pickle.dump(pipeline, f)
    
    print("✅ Text model created successfully")

def create_audio_model():
    """Create a placeholder audio spoofing detection model"""
    
    # This is a dummy model - in reality, you'd use audio features
    class DummyAudioModel:
        def __init__(self):
            self.feature_names = ['spectral_centroid', 'zero_crossing_rate', 'mfcc_1', 'mfcc_2', 'mfcc_3']
        
        def predict(self, features):
            # Dummy prediction based on simple rules
            if len(features) < 5:
                return np.array([0.3])  # Low confidence
            
            # Simple heuristic: if features are too uniform, might be synthetic
            feature_std = np.std(features)
            if feature_std < 0.1:
                return np.array([0.8])  # High spoofing probability
            else:
                return np.array([0.2])  # Low spoofing probability
        
        def predict_proba(self, features):
            prob = self.predict(features)[0]
            return np.array([[1-prob, prob]])  # [legitimate, spoofed]
    
    model = DummyAudioModel()
    
    with open('audio_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    print("✅ Audio model created successfully")

def create_video_model():
    """Create a placeholder video deepfake detection model"""
    
    class DummyVideoModel:
        def __init__(self):
            self.feature_names = ['blink_rate', 'lip_sync_score', 'face_consistency', 'lighting_variance', 'motion_smoothness']
        
        def predict(self, features):
            # Dummy prediction based on simple rules
            if len(features) < 5:
                return np.array([0.2])  # Low confidence
            
            # Simple heuristic: check for unnatural patterns
            blink_rate, lip_sync, face_consistency, lighting_var, motion_smooth = features[:5]
            
            # If blink rate is too low or too high, might be fake
            if blink_rate < 0.1 or blink_rate > 0.8:
                return np.array([0.7])
            
            # If lip sync is poor, might be fake
            if lip_sync < 0.3:
                return np.array([0.6])
            
            # If face consistency is low, might be fake
            if face_consistency < 0.4:
                return np.array([0.5])
            
            return np.array([0.1])  # Appears legitimate
        
        def predict_proba(self, features):
            prob = self.predict(features)[0]
            return np.array([[1-prob, prob]])  # [legitimate, deepfake]
    
    model = DummyVideoModel()
    
    with open('video_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    print("✅ Video model created successfully")

def create_keyword_list():
    """Create the keyword list JSON file"""
    
    keywords = {
        "high_risk_keywords": [
            "urgent", "immediately", "suspended", "locked", "expired",
            "verify account", "click here", "act now", "limited time",
            "exclusive offer", "guaranteed", "free money", "congratulations",
            "winner", "prize", "lottery", "inheritance", "tax refund",
            "security breach", "unauthorized access", "update payment",
            "confirm identity", "verify information", "account closure",
            "immediate action", "don't wait", "expires soon", "last chance",
            "one-time offer", "special deal"
        ],
        "medium_risk_keywords": [
            "account", "security", "payment", "billing", "invoice",
            "refund", "transaction", "login", "password", "personal information",
            "social security", "credit card", "bank account", "routing number",
            "pin number", "verification code", "two-factor", "authentication",
            "profile", "settings", "preferences", "subscription", "renewal",
            "upgrade", "downgrade", "cancellation", "termination",
            "suspension", "restriction", "limitation"
        ],
        "low_risk_keywords": [
            "thank you", "welcome", "newsletter", "update", "notification",
            "reminder", "confirmation", "receipt", "order", "shipping",
            "delivery", "tracking", "status", "progress", "completion",
            "success", "approved", "processed", "completed", "finished"
        ]
    }
    
    with open('keyword_list.json', 'w') as f:
        json.dump(keywords, f, indent=2)
    
    print("✅ Keyword list created successfully")

if __name__ == "__main__":
    print("🤖 Creating placeholder ML models...")
    
    # Change to the ml_models directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Create all models
    create_text_model()
    create_audio_model()
    create_video_model()
    create_keyword_list()
    
    print("🎉 All models created successfully!")
    print("\nNote: These are placeholder models for demonstration purposes.")
    print("In production, you would train these models on real fraud detection datasets.")
