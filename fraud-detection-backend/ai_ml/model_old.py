"""
ML Model Training Module for Fraud Detection

This module handles training a machine learning model for text-based fraud detection
using scikit-learn's TfidfVectorizer and LogisticRegression.
"""

import pandas as pd
import numpy as np
import pickle
import os
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.pipeline import Pipeline
import joblib

from utils import preprocess_text, validate_dataset, create_train_test_split


class FraudDetectionModel:
    """
    Fraud Detection Model class that handles training, evaluation, and saving.
    """
    
    def __init__(self):
        """Initialize the fraud detection model."""
        self.vectorizer = TfidfVectorizer(
            max_features=5000,          # Limit vocabulary size
            ngram_range=(1, 2),         # Use unigrams and bigrams
            stop_words='english',       # Remove common English stop words
            lowercase=True,             # Convert to lowercase
            min_df=2,                   # Ignore terms that appear in less than 2 documents
            max_df=0.95                 # Ignore terms that appear in more than 95% of documents
        )
        
        self.model = LogisticRegression(
            random_state=42,
            max_iter=1000,
            class_weight='balanced'     # Handle class imbalance
        )
        
        self.is_trained = False
        self.training_stats = {}
    
    def load_data(self, csv_path: str) -> pd.DataFrame:
        """
        Load and validate the training data.
        
        Args:
            csv_path (str): Path to the CSV file containing training data
            
        Returns:
            pd.DataFrame: Loaded and validated dataset
        """
        print(f"Loading data from {csv_path}...")
        
        try:
            df = pd.read_csv(csv_path)
            print(f"Successfully loaded {len(df)} samples")
            
            # Validate required columns
            if 'text' not in df.columns or 'label' not in df.columns:
                raise ValueError("Dataset must contain 'text' and 'label' columns")
            
            # Remove any missing values
            df = df.dropna()
            
            # Validate dataset
            stats = validate_dataset(df)
            print("Dataset Statistics:")
            for key, value in stats.items():
                print(f"  {key}: {value}")
            
            return df
            
        except Exception as e:
            print(f"Error loading data: {str(e)}")
            raise
    
    def preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Preprocess the text data.
        
        Args:
            df (pd.DataFrame): Raw dataset
            
        Returns:
            pd.DataFrame: Preprocessed dataset
        """
        print("Preprocessing text data...")
        
        # Apply text preprocessing
        df['processed_text'] = df['text'].apply(preprocess_text)
        
        # Remove empty texts after preprocessing
        df = df[df['processed_text'].str.len() > 0]
        
        print(f"After preprocessing: {len(df)} samples remaining")
        return df
    
    def train(self, df: pd.DataFrame, test_size: float = 0.2) -> dict:
        """
        Train the fraud detection model.
        
        Args:
            df (pd.DataFrame): Training dataset
            test_size (float): Fraction of data to use for testing
            
        Returns:
            dict: Training statistics and metrics
        """
        print("Starting model training...")
        
        # Split the data
        X = df['processed_text']
        y = df['label']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        print(f"Training set: {len(X_train)} samples")
        print(f"Test set: {len(X_test)} samples")
        
        # Fit vectorizer on training data
        print("Fitting TF-IDF vectorizer...")
        X_train_vectorized = self.vectorizer.fit_transform(X_train)
        X_test_vectorized = self.vectorizer.transform(X_test)
        
        print(f"Vocabulary size: {len(self.vectorizer.vocabulary_)}")
        
        # Train the model
        print("Training logistic regression model...")
        self.model.fit(X_train_vectorized, y_train)
        
        # Make predictions
        y_pred = self.model.predict(X_test_vectorized)
        y_pred_proba = self.model.predict_proba(X_test_vectorized)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\nModel Performance:")
        print(f"Accuracy: {accuracy:.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        # Cross-validation
        print("Performing cross-validation...")
        cv_scores = cross_val_score(
            self.model, X_train_vectorized, y_train, cv=5, scoring='accuracy'
        )
        print(f"Cross-validation scores: {cv_scores}")
        print(f"Mean CV accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        # Store training statistics
        self.training_stats = {
            'accuracy': accuracy,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'training_samples': len(X_train),
            'test_samples': len(X_test),
            'vocabulary_size': len(self.vectorizer.vocabulary_),
            'training_date': datetime.now().isoformat(),
            'class_distribution': y_train.value_counts().to_dict()
        }
        
        self.is_trained = True
        
        return self.training_stats
    
    def save_model(self, model_dir: str = '.'):
        """
        Save the trained model and vectorizer.
        
        Args:
            model_dir (str): Directory to save the model files
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        os.makedirs(model_dir, exist_ok=True)
        
        # Save model
        model_path = os.path.join(model_dir, 'fraud_model.pkl')
        joblib.dump(self.model, model_path)
        print(f"Model saved to {model_path}")
        
        # Save vectorizer
        vectorizer_path = os.path.join(model_dir, 'vectorizer.pkl')
        joblib.dump(self.vectorizer, vectorizer_path)
        print(f"Vectorizer saved to {vectorizer_path}")
        
        # Save training statistics
        stats_path = os.path.join(model_dir, 'training_stats.pkl')
        with open(stats_path, 'wb') as f:
            pickle.dump(self.training_stats, f)
        print(f"Training statistics saved to {stats_path}")
    
    def predict_sample(self, text: str) -> dict:
        """
        Make a prediction on a single text sample.
        
        Args:
            text (str): Text to analyze
            
        Returns:
            dict: Prediction result with confidence scores
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Preprocess the text
        processed_text = preprocess_text(text)
        
        # Vectorize
        text_vectorized = self.vectorizer.transform([processed_text])
        
        # Predict
        prediction = self.model.predict(text_vectorized)[0]
        probabilities = self.model.predict_proba(text_vectorized)[0]
        
        # Get class names and probabilities
        classes = self.model.classes_
        prob_dict = {cls: prob for cls, prob in zip(classes, probabilities)}
        
        confidence = max(probabilities)
        
        return {
            'text': text,
            'processed_text': processed_text,
            'prediction': prediction,
            'confidence': confidence,
            'probabilities': prob_dict
        }


def main():
    """
    Main function to train and save the fraud detection model.
    """
    print("=== Fraud Detection Model Training ===\n")
    
    # Initialize model
    fraud_model = FraudDetectionModel()
    
    try:
        # Load data
        data_path = os.path.join('data', 'sample_dataset.csv')
        df = fraud_model.load_data(data_path)
        
        # Preprocess data
        df = fraud_model.preprocess_data(df)
        
        # Train model
        stats = fraud_model.train(df)
        
        # Save model
        fraud_model.save_model()
        
        print("\n=== Training Complete ===")
        print("Model and vectorizer saved successfully!")
        
        # Test with sample predictions
        print("\n=== Sample Predictions ===")
        test_samples = [
            "Congratulations! You won $10000! Click here now!",
            "Your meeting is scheduled for tomorrow at 3 PM",
            "URGENT: Your account will be suspended! Verify immediately!"
        ]
        
        for sample in test_samples:
            result = fraud_model.predict_sample(sample)
            print(f"\nText: {sample}")
            print(f"Prediction: {result['prediction']} (confidence: {result['confidence']:.3f})")
            
    except Exception as e:
        print(f"Error during training: {str(e)}")
        raise


if __name__ == "__main__":
    main()
