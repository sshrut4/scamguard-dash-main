"""
Utility functions for text preprocessing and data augmentation.
"""

import re
import string
import pandas as pd
from typing import List, Dict
import random


def preprocess_text(text: str) -> str:
    """
    Preprocess text for ML model input.
    
    Args:
        text (str): Raw input text
        
    Returns:
        str: Cleaned and preprocessed text
    """
    if not isinstance(text, str):
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    
    # Remove excessive punctuation (more than 2 consecutive)
    text = re.sub(r'[.,!?]{3,}', '...', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def extract_features(text: str) -> Dict[str, float]:
    """
    Extract additional features from text that might indicate fraud.
    
    Args:
        text (str): Input text
        
    Returns:
        dict: Dictionary of extracted features
    """
    if not isinstance(text, str):
        return {}
    
    text_lower = text.lower()
    
    features = {
        'length': len(text),
        'word_count': len(text.split()),
        'exclamation_count': text.count('!'),
        'question_count': text.count('?'),
        'uppercase_ratio': sum(1 for c in text if c.isupper()) / max(len(text), 1),
        'digit_count': sum(1 for c in text if c.isdigit()),
        'has_url': bool(re.search(r'http[s]?://|www\.', text_lower)),
        'has_phone': bool(re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text)),
        'has_email': bool(re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)),
    }
    
    # Fraud-specific keywords
    fraud_keywords = [
        'urgent', 'congratulations', 'winner', 'lottery', 'prize', 'free',
        'limited time', 'act now', 'click here', 'verify', 'suspended',
        'frozen', 'expired', 'immediate', 'final notice', 'legal action',
        'inheritance', 'refund', 'tax', 'irs', 'social security', 'ssn',
        'credit score', 'loan approved', 'guaranteed', 'risk free',
        'double your money', 'work from home', 'earn money fast'
    ]
    
    features['fraud_keyword_count'] = sum(1 for keyword in fraud_keywords if keyword in text_lower)
    
    return features


def augment_dataset(df: pd.DataFrame, augmentation_factor: float = 0.3) -> pd.DataFrame:
    """
    Augment the dataset by creating variations of existing samples.
    
    Args:
        df (pd.DataFrame): Original dataset with 'text' and 'label' columns
        augmentation_factor (float): Fraction of original data to add as augmented samples
        
    Returns:
        pd.DataFrame: Augmented dataset
    """
    augmented_samples = []
    
    # Simple augmentation techniques
    augmentation_techniques = [
        lambda x: x.replace('!', '!!'),  # Add extra exclamation
        lambda x: x.upper(),  # Convert to uppercase
        lambda x: x.replace(' ', '  '),  # Add extra spaces
        lambda x: re.sub(r'(\d)', r'\1 ', x),  # Add spaces after digits
    ]
    
    num_augmentations = int(len(df) * augmentation_factor)
    
    for _ in range(num_augmentations):
        # Randomly select a sample
        original_idx = random.randint(0, len(df) - 1)
        original_text = df.iloc[original_idx]['text']
        original_label = df.iloc[original_idx]['label']
        
        # Apply random augmentation
        technique = random.choice(augmentation_techniques)
        augmented_text = technique(original_text)
        
        augmented_samples.append({
            'text': augmented_text,
            'label': original_label
        })
    
    # Combine original and augmented data
    augmented_df = pd.concat([df, pd.DataFrame(augmented_samples)], ignore_index=True)
    
    return augmented_df


def validate_dataset(df: pd.DataFrame) -> Dict[str, any]:
    """
    Validate the dataset and return statistics.
    
    Args:
        df (pd.DataFrame): Dataset to validate
        
    Returns:
        dict: Validation statistics
    """
    stats = {
        'total_samples': len(df),
        'label_distribution': df['label'].value_counts().to_dict(),
        'missing_values': df.isnull().sum().to_dict(),
        'average_text_length': df['text'].str.len().mean(),
        'unique_samples': len(df.drop_duplicates())
    }
    
    # Check for class imbalance
    label_counts = df['label'].value_counts()
    max_count = label_counts.max()
    min_count = label_counts.min()
    stats['class_imbalance_ratio'] = max_count / min_count if min_count > 0 else float('inf')
    
    return stats


def create_train_test_split(df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42) -> tuple:
    """
    Create train-test split ensuring balanced representation of classes.
    
    Args:
        df (pd.DataFrame): Dataset to split
        test_size (float): Fraction of data to use for testing
        random_state (int): Random seed for reproducibility
        
    Returns:
        tuple: (train_df, test_df)
    """
    from sklearn.model_selection import train_test_split
    
    # Stratified split to maintain class distribution
    train_df, test_df = train_test_split(
        df, 
        test_size=test_size, 
        random_state=random_state,
        stratify=df['label']
    )
    
    return train_df.reset_index(drop=True), test_df.reset_index(drop=True)


if __name__ == "__main__":
    # Test the utility functions
    sample_text = "URGENT!!! Your account will be SUSPENDED! Click here NOW!!!"
    
    print("Original text:", sample_text)
    print("Preprocessed text:", preprocess_text(sample_text))
    print("Extracted features:", extract_features(sample_text))
    
    # Test with sample dataset
    try:
        df = pd.read_csv('data/sample_dataset.csv')
        print("\nDataset validation:")
        stats = validate_dataset(df)
        for key, value in stats.items():
            print(f"{key}: {value}")
            
    except FileNotFoundError:
        print("Sample dataset not found. Run from the ai_ml directory.")
