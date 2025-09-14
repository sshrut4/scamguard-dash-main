"""
Simple script to create placeholder ML models without requiring full ML libraries
"""

import json
import os

def create_simple_models():
    """Create simple placeholder models"""
    
    # Create keyword list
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
    
    # Save keyword list
    with open('keyword_list.json', 'w') as f:
        json.dump(keywords, f, indent=2)
    
    print("✅ Keyword list created successfully")
    
    # Create placeholder model files (empty for now)
    placeholder_models = ['text_model.pkl', 'audio_model.pkl', 'video_model.pkl']
    
    for model_file in placeholder_models:
        with open(model_file, 'w') as f:
            f.write("# Placeholder model file\n")
            f.write("# This would contain the actual ML model in production\n")
        print(f"✅ {model_file} placeholder created")

if __name__ == "__main__":
    print("🤖 Creating simple placeholder models...")
    create_simple_models()
    print("🎉 All placeholder models created successfully!")
    print("\nNote: These are placeholder models for demonstration purposes.")
    print("In production, you would train these models on real fraud detection datasets.")
