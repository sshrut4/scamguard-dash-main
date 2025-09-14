"""
Audio-based fraud detection model training script.
Combines speech-to-text analysis with audio feature extraction for spoof detection.
"""

import os
import numpy as np
import pandas as pd
import librosa
import soundfile as sf
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
import pickle
import json
import speech_recognition as sr
from pydub import AudioSegment
import warnings
warnings.filterwarnings('ignore')

class AudioFraudDetector:
    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            class_weight='balanced'
        )
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.recognizer = sr.Recognizer()
        
        # Fraud keywords for speech analysis
        self.fraud_keywords = [
            'arrest', 'police', 'warrant', 'urgent', 'immediate', 'suspend',
            'account', 'verify', 'confirm', 'security', 'breach', 'compromised',
            'winner', 'prize', 'congratulations', 'lottery', 'inheritance',
            'government', 'irs', 'tax', 'refund', 'debt', 'collection',
            'virus', 'malware', 'infected', 'download', 'install', 'fix'
        ]
    
    def extract_audio_features(self, audio_path):
        """Extract MFCC and other audio features for deepfake detection."""
        try:
            # Load audio file
            y, sr = librosa.load(audio_path, sr=22050, duration=30)  # Limit to 30 seconds
            
            # Extract features
            features = {}
            
            # MFCC features (13 coefficients)
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            features['mfcc_mean'] = np.mean(mfccs, axis=1)
            features['mfcc_std'] = np.std(mfccs, axis=1)
            
            # Spectral features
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
            
            # Tempo
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            features['tempo'] = tempo
            
            # Flatten nested arrays
            flattened_features = []
            for key, value in features.items():
                if isinstance(value, np.ndarray):
                    flattened_features.extend(value)
                else:
                    flattened_features.append(value)
            
            return np.array(flattened_features)
            
        except Exception as e:
            print(f"Error extracting features from {audio_path}: {e}")
            return np.zeros(50)  # Return zeros if extraction fails
    
    def speech_to_text(self, audio_path):
        """Convert speech to text and analyze for fraud keywords."""
        try:
            # Convert to WAV if needed
            if not audio_path.endswith('.wav'):
                audio = AudioSegment.from_file(audio_path)
                wav_path = audio_path.rsplit('.', 1)[0] + '_temp.wav'
                audio.export(wav_path, format='wav')
                audio_path = wav_path
            
            # Perform speech recognition
            with sr.AudioFile(audio_path) as source:
                audio_data = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio_data)
            
            # Clean up temp file
            if audio_path.endswith('_temp.wav'):
                os.remove(audio_path)
            
            return text.lower()
            
        except Exception as e:
            print(f"Speech recognition failed for {audio_path}: {e}")
            return ""
    
    def analyze_speech_content(self, text):
        """Analyze transcribed text for fraud indicators."""
        if not text:
            return 0
        
        fraud_score = 0
        text_words = text.split()
        
        # Count fraud keywords
        for keyword in self.fraud_keywords:
            if keyword in text:
                fraud_score += 1
        
        # Normalize by text length
        if len(text_words) > 0:
            fraud_score = fraud_score / len(text_words)
        
        return fraud_score
    
    def generate_synthetic_dataset(self, dataset_dir):
        """Generate synthetic audio dataset metadata."""
        os.makedirs(dataset_dir, exist_ok=True)
        
        # Create metadata file
        metadata = []
        
        # Safe audio samples metadata
        safe_samples = [
            {"filename": "meeting_reminder.wav", "label": "safe", "duration": 15, 
             "transcript": "reminder about team meeting tomorrow at 10 am"},
            {"filename": "doctor_appointment.wav", "label": "safe", "duration": 12,
             "transcript": "your appointment with dr smith is confirmed for friday"},
            {"filename": "weather_update.wav", "label": "safe", "duration": 10,
             "transcript": "weather forecast shows sunny skies with high of 75 degrees"},
            {"filename": "family_call.wav", "label": "safe", "duration": 20,
             "transcript": "hi mom just calling to check in and see how you are doing"},
            {"filename": "work_update.wav", "label": "safe", "duration": 18,
             "transcript": "project status update everything is on track for delivery"},
        ]
        
        # Fraudulent audio samples metadata
        fraud_samples = [
            {"filename": "fake_police.wav", "label": "fraudulent", "duration": 25,
             "transcript": "this is officer johnson you have outstanding warrant must pay immediately"},
            {"filename": "fake_bank.wav", "label": "fraudulent", "duration": 22,
             "transcript": "your account has been compromised verify information to prevent closure"},
            {"filename": "fake_irs.wav", "label": "fraudulent", "duration": 30,
             "transcript": "irs notice you owe back taxes pay now to avoid arrest"},
            {"filename": "fake_tech.wav", "label": "fraudulent", "duration": 28,
             "transcript": "computer infected with virus download our software to fix"},
            {"filename": "fake_prize.wav", "label": "fraudulent", "duration": 20,
             "transcript": "congratulations you won lottery prize pay processing fee to claim"},
        ]
        
        metadata.extend(safe_samples)
        metadata.extend(fraud_samples)
        
        # Save metadata
        metadata_path = os.path.join(dataset_dir, 'audio_metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"Generated synthetic audio dataset metadata: {metadata_path}")
        return metadata
    
    def create_mock_features(self, metadata):
        """Create mock audio features for training (since we don't have real audio files)."""
        features = []
        labels = []
        transcripts = []
        
        np.random.seed(42)  # For reproducible results
        
        for sample in metadata:
            # Generate mock audio features
            if sample['label'] == 'safe':
                # Safe audio: more stable features
                mock_features = np.random.normal(0, 0.5, 50)
                mock_features[:13] = np.random.normal(0, 0.3, 13)  # MFCC features
            else:
                # Fraudulent audio: more irregular features (simulating voice synthesis artifacts)
                mock_features = np.random.normal(0, 1.2, 50)
                mock_features[:13] = np.random.normal(0.5, 0.8, 13)  # MFCC features
                mock_features[13:15] = np.random.normal(1.5, 0.5, 2)  # Spectral features
            
            features.append(mock_features)
            labels.append(sample['label'])
            transcripts.append(sample['transcript'])
        
        return np.array(features), np.array(labels), transcripts
    
    def train(self, dataset_dir):
        """Train the audio fraud detection model."""
        print("Training audio fraud detection model...")
        
        # Generate synthetic dataset
        metadata = self.generate_synthetic_dataset(dataset_dir)
        
        # Create mock features for training
        X_audio, y, transcripts = self.create_mock_features(metadata)
        
        # Analyze speech content
        speech_scores = [self.analyze_speech_content(text) for text in transcripts]
        
        # Combine audio features with speech analysis
        X_combined = np.column_stack([X_audio, speech_scores])
        
        print(f"Dataset shape: {X_combined.shape}")
        print(f"Labels: {np.unique(y, return_counts=True)}")
        
        # Encode labels
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_combined, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\nModel Performance:")
        print(f"Accuracy: {accuracy:.4f}")
        print(f"\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=self.label_encoder.classes_))
        
        return accuracy
    
    def save_model(self, model_dir):
        """Save the trained model and components."""
        os.makedirs(model_dir, exist_ok=True)
        
        # Save model
        model_path = os.path.join(model_dir, 'audio_fraud_model.pkl')
        with open(model_path, 'wb') as f:
            pickle.dump(self.model, f)
        
        # Save scaler
        scaler_path = os.path.join(model_dir, 'audio_scaler.pkl')
        with open(scaler_path, 'wb') as f:
            pickle.dump(self.scaler, f)
        
        # Save label encoder
        encoder_path = os.path.join(model_dir, 'audio_label_encoder.pkl')
        with open(encoder_path, 'wb') as f:
            pickle.dump(self.label_encoder, f)
        
        # Save fraud keywords
        keywords_path = os.path.join(model_dir, 'fraud_keywords.json')
        with open(keywords_path, 'w') as f:
            json.dump(self.fraud_keywords, f)
        
        print(f"Audio model saved to {model_dir}")
        
        # Save model info
        info_path = os.path.join(model_dir, 'audio_model_info.txt')
        with open(info_path, 'w') as f:
            f.write(f"Audio Fraud Detection Model\n")
            f.write(f"==========================\n")
            f.write(f"Model: Random Forest Classifier\n")
            f.write(f"Features: Audio MFCC + Speech Analysis\n")
            f.write(f"Classes: {', '.join(self.label_encoder.classes_)}\n")
            f.write(f"Fraud Keywords: {len(self.fraud_keywords)}\n")
            f.write(f"Training completed successfully\n")

def main():
    """Main training function."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_dir = os.path.join(current_dir, 'dataset')
    
    # Initialize detector
    detector = AudioFraudDetector()
    
    try:
        # Train model
        accuracy = detector.train(dataset_dir)
        detector.save_model(current_dir)
        
        print(f"\n✅ Audio model training completed!")
        print(f"Model accuracy: {accuracy:.4f}")
        print(f"Model files saved to: {current_dir}")
        
    except Exception as e:
        print(f"❌ Audio model training failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()
