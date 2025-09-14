"""
Text-based fraud detection model training script.
Uses TF-IDF vectorization with Logistic Regression for baseline classification.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.preprocessing import LabelEncoder
import pickle
import os
import re
import string
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import nltk

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class TextFraudDetector:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95
        )
        self.model = LogisticRegression(
            random_state=42,
            max_iter=1000,
            class_weight='balanced'
        )
        self.label_encoder = LabelEncoder()
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        
    def preprocess_text(self, text):
        """Clean and preprocess text data."""
        if pd.isna(text):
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
    
    def load_data(self, csv_path):
        """Load and preprocess the dataset."""
        print(f"Loading data from {csv_path}...")
        df = pd.read_csv(csv_path)
        
        print(f"Dataset shape: {df.shape}")
        print(f"Label distribution:\n{df['label'].value_counts()}")
        
        # Preprocess text
        print("Preprocessing text data...")
        df['processed_text'] = df['text'].apply(self.preprocess_text)
        
        # Remove empty texts after preprocessing
        df = df[df['processed_text'].str.len() > 0]
        
        return df
    
    def train(self, csv_path):
        """Train the fraud detection model."""
        # Load data
        df = self.load_data(csv_path)
        
        # Prepare features and labels
        X = df['processed_text']
        y = df['label']
        
        # Encode labels
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
        )
        
        print(f"Training set size: {len(X_train)}")
        print(f"Test set size: {len(X_test)}")
        
        # Vectorize text
        print("Vectorizing text data...")
        X_train_vec = self.vectorizer.fit_transform(X_train)
        X_test_vec = self.vectorizer.transform(X_test)
        
        # Train model
        print("Training logistic regression model...")
        self.model.fit(X_train_vec, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test_vec)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\nModel Performance:")
        print(f"Accuracy: {accuracy:.4f}")
        print(f"\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=self.label_encoder.classes_))
        
        # Feature importance
        feature_names = self.vectorizer.get_feature_names_out()
        coefficients = self.model.coef_[0] if len(self.label_encoder.classes_) == 2 else self.model.coef_
        
        if len(self.label_encoder.classes_) == 2:
            # Binary classification
            top_fraud_features = np.argsort(coefficients)[-20:]
            top_safe_features = np.argsort(coefficients)[:20]
            
            print(f"\nTop fraud indicators:")
            for idx in reversed(top_fraud_features):
                print(f"  {feature_names[idx]}: {coefficients[idx]:.4f}")
                
            print(f"\nTop safe indicators:")
            for idx in top_safe_features:
                print(f"  {feature_names[idx]}: {coefficients[idx]:.4f}")
        
        return accuracy
    
    def save_model(self, model_dir):
        """Save the trained model and vectorizer."""
        os.makedirs(model_dir, exist_ok=True)
        
        # Save model
        model_path = os.path.join(model_dir, 'fraud_model.pkl')
        with open(model_path, 'wb') as f:
            pickle.dump(self.model, f)
        
        # Save vectorizer
        vectorizer_path = os.path.join(model_dir, 'vectorizer.pkl')
        with open(vectorizer_path, 'wb') as f:
            pickle.dump(self.vectorizer, f)
        
        # Save label encoder
        encoder_path = os.path.join(model_dir, 'label_encoder.pkl')
        with open(encoder_path, 'wb') as f:
            pickle.dump(self.label_encoder, f)
        
        print(f"Model saved to {model_dir}")
        
        # Save model info
        info_path = os.path.join(model_dir, 'model_info.txt')
        with open(info_path, 'w') as f:
            f.write(f"Text Fraud Detection Model\n")
            f.write(f"========================\n")
            f.write(f"Model: Logistic Regression\n")
            f.write(f"Vectorizer: TF-IDF\n")
            f.write(f"Features: {len(self.vectorizer.get_feature_names_out())}\n")
            f.write(f"Classes: {', '.join(self.label_encoder.classes_)}\n")
            f.write(f"Training completed successfully\n")

def main():
    """Main training function."""
    # Paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(current_dir, 'dataset.csv')
    model_dir = current_dir
    
    # Initialize detector
    detector = TextFraudDetector()
    
    # Train model
    try:
        accuracy = detector.train(csv_path)
        detector.save_model(model_dir)
        
        print(f"\n✅ Training completed successfully!")
        print(f"Model accuracy: {accuracy:.4f}")
        print(f"Model files saved to: {model_dir}")
        
    except Exception as e:
        print(f"❌ Training failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()
