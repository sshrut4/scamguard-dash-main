"""
Preprocessing utilities for text, audio, and video data in fraud detection system.
"""

import re
import os
import numpy as np
import pandas as pd
import librosa
import cv2
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize
import nltk
from pydub import AudioSegment
import warnings
warnings.filterwarnings('ignore')

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class TextPreprocessor:
    """Text preprocessing utilities for fraud detection."""
    
    def __init__(self):
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        
        # Common fraud-related patterns
        self.fraud_patterns = {
            'urgency': r'\b(urgent|immediate|asap|now|quickly|hurry)\b',
            'money': r'\$\d+|\b(money|cash|payment|pay|fund|dollar|euro|pound)\b',
            'threats': r'\b(arrest|jail|police|warrant|legal|court|sue)\b',
            'prizes': r'\b(won|winner|prize|lottery|jackpot|congratulations)\b',
            'verification': r'\b(verify|confirm|update|suspend|expire|activate)\b',
            'personal_info': r'\b(ssn|social security|password|pin|account number)\b'
        }
    
    def clean_text(self, text):
        """Basic text cleaning."""
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '[URL]', text, flags=re.MULTILINE)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '[EMAIL]', text)
        
        # Remove phone numbers but keep pattern
        text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE]', text)
        
        # Remove excessive punctuation
        text = re.sub(r'[!]{2,}', '!', text)
        text = re.sub(r'[?]{2,}', '?', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    def extract_features(self, text):
        """Extract fraud-related features from text."""
        if not isinstance(text, str):
            return {}
        
        text_lower = text.lower()
        features = {}
        
        # Pattern matching
        for pattern_name, pattern in self.fraud_patterns.items():
            matches = len(re.findall(pattern, text_lower, re.IGNORECASE))
            features[f'{pattern_name}_count'] = matches
        
        # Text statistics
        features['char_count'] = len(text)
        features['word_count'] = len(text.split())
        features['exclamation_count'] = text.count('!')
        features['question_count'] = text.count('?')
        features['caps_ratio'] = sum(1 for c in text if c.isupper()) / max(len(text), 1)
        features['digit_ratio'] = sum(1 for c in text if c.isdigit()) / max(len(text), 1)
        
        return features
    
    def tokenize_and_stem(self, text):
        """Tokenize and stem text."""
        if not isinstance(text, str):
            return []
        
        # Tokenize
        tokens = word_tokenize(text.lower())
        
        # Remove stopwords and stem
        stemmed_tokens = [
            self.stemmer.stem(token) 
            for token in tokens 
            if token.isalpha() and token not in self.stop_words and len(token) > 2
        ]
        
        return stemmed_tokens
    
    def preprocess_for_ml(self, text):
        """Complete preprocessing pipeline for ML models."""
        # Clean text
        cleaned = self.clean_text(text)
        
        # Tokenize and stem
        tokens = self.tokenize_and_stem(cleaned)
        
        # Join back to string
        processed_text = ' '.join(tokens)
        
        return processed_text

class AudioPreprocessor:
    """Audio preprocessing utilities for fraud detection."""
    
    def __init__(self, target_sr=22050, max_duration=30):
        self.target_sr = target_sr
        self.max_duration = max_duration
    
    def load_and_normalize(self, audio_path):
        """Load and normalize audio file."""
        try:
            # Load audio
            y, sr = librosa.load(audio_path, sr=self.target_sr, duration=self.max_duration)
            
            # Normalize amplitude
            y = librosa.util.normalize(y)
            
            return y, sr
        except Exception as e:
            print(f"Error loading audio {audio_path}: {e}")
            return np.array([]), self.target_sr
    
    def convert_to_wav(self, input_path, output_path=None):
        """Convert audio file to WAV format."""
        try:
            if output_path is None:
                output_path = input_path.rsplit('.', 1)[0] + '.wav'
            
            audio = AudioSegment.from_file(input_path)
            audio.export(output_path, format='wav')
            
            return output_path
        except Exception as e:
            print(f"Error converting audio: {e}")
            return None
    
    def extract_mfcc_features(self, y, sr, n_mfcc=13):
        """Extract MFCC features from audio."""
        try:
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc)
            
            # Statistical features
            features = {
                'mfcc_mean': np.mean(mfccs, axis=1),
                'mfcc_std': np.std(mfccs, axis=1),
                'mfcc_max': np.max(mfccs, axis=1),
                'mfcc_min': np.min(mfccs, axis=1)
            }
            
            return features
        except Exception as e:
            print(f"Error extracting MFCC: {e}")
            return {}
    
    def extract_spectral_features(self, y, sr):
        """Extract spectral features from audio."""
        try:
            features = {}
            
            # Spectral centroid
            spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
            features['spectral_centroid_mean'] = np.mean(spectral_centroids)
            features['spectral_centroid_std'] = np.std(spectral_centroids)
            
            # Zero crossing rate
            zcr = librosa.feature.zero_crossing_rate(y)[0]
            features['zcr_mean'] = np.mean(zcr)
            features['zcr_std'] = np.std(zcr)
            
            # Spectral rolloff
            rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
            features['rolloff_mean'] = np.mean(rolloff)
            features['rolloff_std'] = np.std(rolloff)
            
            # Chroma features
            chroma = librosa.feature.chroma_stft(y=y, sr=sr)
            features['chroma_mean'] = np.mean(chroma, axis=1)
            features['chroma_std'] = np.std(chroma, axis=1)
            
            return features
        except Exception as e:
            print(f"Error extracting spectral features: {e}")
            return {}
    
    def preprocess_for_ml(self, audio_path):
        """Complete preprocessing pipeline for ML models."""
        # Load and normalize
        y, sr = self.load_and_normalize(audio_path)
        
        if len(y) == 0:
            return np.array([])
        
        # Extract features
        mfcc_features = self.extract_mfcc_features(y, sr)
        spectral_features = self.extract_spectral_features(y, sr)
        
        # Combine features
        all_features = []
        
        # Add MFCC features
        for key in ['mfcc_mean', 'mfcc_std', 'mfcc_max', 'mfcc_min']:
            if key in mfcc_features:
                all_features.extend(mfcc_features[key])
        
        # Add spectral features
        for key, value in spectral_features.items():
            if isinstance(value, np.ndarray):
                all_features.extend(value)
            else:
                all_features.append(value)
        
        return np.array(all_features)

class VideoPreprocessor:
    """Video preprocessing utilities for fraud detection."""
    
    def __init__(self, target_fps=30, max_duration=60):
        self.target_fps = target_fps
        self.max_duration = max_duration
    
    def load_video_info(self, video_path):
        """Load basic video information."""
        try:
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                return {}
            
            info = {
                'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                'fps': cap.get(cv2.CAP_PROP_FPS),
                'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                'duration': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) / cap.get(cv2.CAP_PROP_FPS)
            }
            
            cap.release()
            return info
        except Exception as e:
            print(f"Error loading video info: {e}")
            return {}
    
    def extract_frames(self, video_path, num_frames=10):
        """Extract evenly spaced frames from video."""
        try:
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                return []
            
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            frames = []
            
            # Calculate frame indices
            if frame_count > num_frames:
                indices = np.linspace(0, frame_count - 1, num_frames, dtype=int)
            else:
                indices = range(frame_count)
            
            for idx in indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ret, frame = cap.read()
                if ret:
                    frames.append(frame)
            
            cap.release()
            return frames
        except Exception as e:
            print(f"Error extracting frames: {e}")
            return []
    
    def calculate_frame_quality(self, frame):
        """Calculate quality metrics for a frame."""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Blur detection using Laplacian variance
            blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            # Brightness
            brightness = np.mean(gray)
            
            # Contrast
            contrast = np.std(gray)
            
            return {
                'blur_score': blur_score,
                'brightness': brightness,
                'contrast': contrast
            }
        except Exception as e:
            print(f"Error calculating frame quality: {e}")
            return {'blur_score': 0, 'brightness': 128, 'contrast': 50}
    
    def preprocess_for_ml(self, video_path):
        """Complete preprocessing pipeline for ML models."""
        # Get video info
        info = self.load_video_info(video_path)
        
        if not info:
            return np.array([])
        
        # Extract frames
        frames = self.extract_frames(video_path, num_frames=5)
        
        if not frames:
            return np.array([])
        
        # Calculate quality metrics
        quality_metrics = []
        for frame in frames:
            metrics = self.calculate_frame_quality(frame)
            quality_metrics.append([
                metrics['blur_score'],
                metrics['brightness'],
                metrics['contrast']
            ])
        
        # Aggregate quality metrics
        quality_array = np.array(quality_metrics)
        aggregated_quality = [
            np.mean(quality_array[:, 0]),  # avg blur
            np.std(quality_array[:, 0]),   # blur variance
            np.mean(quality_array[:, 1]),  # avg brightness
            np.std(quality_array[:, 1]),   # brightness variance
            np.mean(quality_array[:, 2]),  # avg contrast
            np.std(quality_array[:, 2])    # contrast variance
        ]
        
        # Add video metadata
        features = [
            info.get('fps', 30),
            info.get('duration', 0),
            info.get('width', 640),
            info.get('height', 480)
        ]
        
        features.extend(aggregated_quality)
        
        return np.array(features)

class MultiModalPreprocessor:
    """Combined preprocessor for multi-modal fraud detection."""
    
    def __init__(self):
        self.text_processor = TextPreprocessor()
        self.audio_processor = AudioPreprocessor()
        self.video_processor = VideoPreprocessor()
    
    def preprocess_text(self, text):
        """Preprocess text data."""
        return self.text_processor.preprocess_for_ml(text)
    
    def preprocess_audio(self, audio_path):
        """Preprocess audio data."""
        return self.audio_processor.preprocess_for_ml(audio_path)
    
    def preprocess_video(self, video_path):
        """Preprocess video data."""
        return self.video_processor.preprocess_for_ml(video_path)
    
    def extract_text_features(self, text):
        """Extract comprehensive text features."""
        return self.text_processor.extract_features(text)
    
    def get_preprocessing_info(self):
        """Get information about preprocessing capabilities."""
        return {
            "text_features": [
                "Pattern matching (urgency, money, threats, etc.)",
                "Text statistics (length, caps ratio, etc.)",
                "Tokenization and stemming",
                "Stopword removal"
            ],
            "audio_features": [
                "MFCC coefficients (13 features)",
                "Spectral features (centroid, rolloff, etc.)",
                "Zero crossing rate",
                "Chroma features"
            ],
            "video_features": [
                "Frame quality metrics",
                "Video metadata (fps, duration, resolution)",
                "Blur detection",
                "Brightness and contrast analysis"
            ]
        }

# Convenience functions
def preprocess_text(text):
    """Quick text preprocessing."""
    processor = TextPreprocessor()
    return processor.preprocess_for_ml(text)

def preprocess_audio(audio_path):
    """Quick audio preprocessing."""
    processor = AudioPreprocessor()
    return processor.preprocess_for_ml(audio_path)

def preprocess_video(video_path):
    """Quick video preprocessing."""
    processor = VideoPreprocessor()
    return processor.preprocess_for_ml(video_path)

# Example usage
if __name__ == "__main__":
    print("Testing Preprocessing Utilities")
    print("=" * 50)
    
    # Test text preprocessing
    sample_text = "URGENT! Your account has been COMPROMISED! Call 555-1234 NOW!"
    text_processor = TextPreprocessor()
    
    print("Text Preprocessing:")
    print(f"Original: {sample_text}")
    print(f"Cleaned: {text_processor.clean_text(sample_text)}")
    print(f"Processed: {text_processor.preprocess_for_ml(sample_text)}")
    print(f"Features: {text_processor.extract_features(sample_text)}")
    
    print("\nMulti-modal Preprocessor Info:")
    multi_processor = MultiModalPreprocessor()
    info = multi_processor.get_preprocessing_info()
    for category, features in info.items():
        print(f"\n{category}:")
        for feature in features:
            print(f"  - {feature}")
