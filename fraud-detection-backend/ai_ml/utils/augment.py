"""
Data augmentation utilities for fraud detection datasets.
Generates synthetic data to improve model training and robustness.
"""

import random
import numpy as np
import pandas as pd
import re
from typing import List, Dict, Tuple
import json
import os

class TextDataAugmenter:
    """Text data augmentation for fraud detection training."""
    
    def __init__(self):
        # Fraud-related vocabulary for augmentation
        self.fraud_templates = {
            'urgency': [
                "URGENT: {action} required immediately!",
                "FINAL NOTICE: {action} within 24 hours!",
                "IMMEDIATE ACTION: {action} now or face consequences!",
                "TIME SENSITIVE: {action} before it's too late!",
                "LAST CHANCE: {action} expires today!"
            ],
            'prize_scam': [
                "Congratulations! You've won {amount}!",
                "WINNER: You're our {ordinal} visitor! Claim {prize}!",
                "LOTTERY ALERT: You've won {amount} in {lottery}!",
                "PRIZE NOTIFICATION: {prize} waiting for you!",
                "JACKPOT: You've hit {amount}! Click to claim!"
            ],
            'tech_support': [
                "Your {device} has been infected with {threat}!",
                "SECURITY ALERT: {threat} detected on your {device}!",
                "Your {software} license has expired!",
                "VIRUS WARNING: {threat} found! Download {solution}!",
                "System compromised! Install {solution} immediately!"
            ],
            'financial': [
                "Your {account} has been {action}!",
                "Suspicious activity detected on {account}!",
                "Your {card} was used for ${amount} purchase!",
                "Account verification required for {account}!",
                "Your payment of ${amount} failed!"
            ],
            'government': [
                "IRS NOTICE: You owe ${amount} in back taxes!",
                "Social Security Administration: Your benefits suspended!",
                "Government refund of ${amount} available!",
                "Tax refund processing: ${amount} ready for deposit!",
                "Medicare enrollment deadline approaching!"
            ]
        }
        
        self.safe_templates = {
            'appointments': [
                "Reminder: {appointment} scheduled for {time}",
                "Your appointment with {provider} is confirmed",
                "Meeting reminder: {meeting} at {time}",
                "Dental cleaning appointment tomorrow at {time}",
                "Doctor visit scheduled for {date} at {time}"
            ],
            'deliveries': [
                "Your {item} order has been shipped",
                "Package delivery scheduled for {date}",
                "Your {store} order is ready for pickup",
                "Delivery confirmation: {item} arrived",
                "Shipping update: {item} out for delivery"
            ],
            'services': [
                "Your {service} bill is ${amount}",
                "Monthly statement available for {service}",
                "Service reminder: {service} due on {date}",
                "Thank you for your {service} payment",
                "Your {service} subscription renewed"
            ],
            'social': [
                "Happy birthday! Hope you have a great day!",
                "Dinner tonight at {time}? Let me know!",
                "Thanks for the great meeting today!",
                "Looking forward to seeing you {date}!",
                "Hope you're having a wonderful day!"
            ]
        }
        
        # Replacement vocabularies
        self.replacements = {
            'amount': ['$500', '$1,000', '$5,000', '$10,000', '$50,000'],
            'prize': ['iPhone 15', 'new car', 'vacation package', 'cash prize', 'gift card'],
            'ordinal': ['1 millionth', '100,000th', '500,000th', 'lucky', 'special'],
            'lottery': ['European Lottery', 'Mega Millions', 'Publishers Clearing House', 'International Lottery'],
            'device': ['computer', 'iPhone', 'Android phone', 'laptop', 'tablet'],
            'threat': ['virus', 'malware', 'trojan', 'spyware', 'ransomware'],
            'software': ['Windows', 'antivirus', 'Microsoft Office', 'Adobe', 'Norton'],
            'solution': ['our security software', 'antivirus program', 'system cleaner', 'protection suite'],
            'account': ['bank account', 'credit card', 'PayPal account', 'checking account', 'savings account'],
            'action': ['suspended', 'compromised', 'locked', 'frozen', 'flagged'],
            'card': ['credit card', 'debit card', 'Visa card', 'MasterCard', 'bank card'],
            'appointment': ['doctor appointment', 'dentist visit', 'meeting', 'consultation'],
            'provider': ['Dr. Smith', 'your dentist', 'the specialist', 'your doctor'],
            'meeting': ['team standup', 'project review', 'client meeting', 'conference call'],
            'time': ['2 PM', '10 AM', '3:30 PM', '9 AM', '1 PM'],
            'date': ['tomorrow', 'Friday', 'next week', 'Monday', 'this afternoon'],
            'item': ['Amazon order', 'package', 'delivery', 'purchase', 'shipment'],
            'store': ['Target', 'Walmart', 'Amazon', 'Best Buy', 'grocery'],
            'service': ['electricity', 'internet', 'phone', 'cable', 'water']
        }
    
    def generate_fraudulent_text(self, num_samples: int = 100) -> List[Tuple[str, str]]:
        """Generate synthetic fraudulent text samples."""
        samples = []
        
        for _ in range(num_samples):
            # Choose random category and template
            category = random.choice(list(self.fraud_templates.keys()))
            template = random.choice(self.fraud_templates[category])
            
            # Replace placeholders
            text = self._fill_template(template)
            samples.append((text, 'fraudulent'))
        
        return samples
    
    def generate_safe_text(self, num_samples: int = 100) -> List[Tuple[str, str]]:
        """Generate synthetic safe text samples."""
        samples = []
        
        for _ in range(num_samples):
            # Choose random category and template
            category = random.choice(list(self.safe_templates.keys()))
            template = random.choice(self.safe_templates[category])
            
            # Replace placeholders
            text = self._fill_template(template)
            samples.append((text, 'safe'))
        
        return samples
    
    def _fill_template(self, template: str) -> str:
        """Fill template placeholders with random values."""
        # Find all placeholders
        placeholders = re.findall(r'\{(\w+)\}', template)
        
        filled_template = template
        for placeholder in placeholders:
            if placeholder in self.replacements:
                replacement = random.choice(self.replacements[placeholder])
                filled_template = filled_template.replace(f'{{{placeholder}}}', replacement)
        
        return filled_template
    
    def augment_existing_text(self, text: str, label: str, num_variations: int = 3) -> List[Tuple[str, str]]:
        """Create variations of existing text samples."""
        variations = [(text, label)]  # Include original
        
        for _ in range(num_variations):
            # Apply random augmentation techniques
            augmented = text
            
            # Random synonym replacement (simplified)
            if random.random() < 0.3:
                augmented = self._synonym_replacement(augmented)
            
            # Random insertion of common words
            if random.random() < 0.2:
                augmented = self._random_insertion(augmented)
            
            # Random deletion of non-critical words
            if random.random() < 0.2:
                augmented = self._random_deletion(augmented)
            
            variations.append((augmented, label))
        
        return variations
    
    def _synonym_replacement(self, text: str) -> str:
        """Replace words with synonyms (simplified version)."""
        synonyms = {
            'urgent': 'immediate',
            'now': 'immediately',
            'click': 'press',
            'call': 'phone',
            'account': 'profile',
            'verify': 'confirm',
            'suspend': 'freeze',
            'winner': 'champion',
            'prize': 'reward'
        }
        
        words = text.split()
        for i, word in enumerate(words):
            if word.lower() in synonyms and random.random() < 0.3:
                words[i] = synonyms[word.lower()]
        
        return ' '.join(words)
    
    def _random_insertion(self, text: str) -> str:
        """Insert random common words."""
        insertion_words = ['please', 'kindly', 'today', 'now', 'here']
        words = text.split()
        
        if len(words) > 2 and random.random() < 0.5:
            insert_pos = random.randint(1, len(words) - 1)
            insert_word = random.choice(insertion_words)
            words.insert(insert_pos, insert_word)
        
        return ' '.join(words)
    
    def _random_deletion(self, text: str) -> str:
        """Delete random non-critical words."""
        words = text.split()
        if len(words) <= 3:
            return text
        
        # Don't delete important fraud indicators
        important_words = ['urgent', 'winner', 'prize', 'account', 'suspended', 'virus']
        
        filtered_words = []
        for word in words:
            if word.lower() in important_words or random.random() > 0.2:
                filtered_words.append(word)
        
        return ' '.join(filtered_words) if filtered_words else text

class AudioDataAugmenter:
    """Audio data augmentation for fraud detection training."""
    
    def __init__(self):
        self.fraud_scenarios = [
            "This is officer Johnson from the police department. You have an outstanding warrant.",
            "Your computer has been infected with a dangerous virus. Download our software immediately.",
            "Congratulations! You've won a million dollars in our lottery. Pay the processing fee now.",
            "This is the IRS. You owe back taxes and must pay immediately to avoid arrest.",
            "Your bank account has been compromised. Verify your information right now."
        ]
        
        self.safe_scenarios = [
            "Hi, this is a reminder about your doctor appointment tomorrow at 2 PM.",
            "Your package has been delivered to your front door. Thank you for your order.",
            "This is Sarah from the office. The meeting has been moved to 3 PM.",
            "Your prescription is ready for pickup at the pharmacy.",
            "Happy birthday! Hope you have a wonderful celebration today."
        ]
    
    def generate_audio_metadata(self, num_samples: int = 50) -> List[Dict]:
        """Generate synthetic audio sample metadata."""
        metadata = []
        
        # Generate fraudulent samples
        for i in range(num_samples // 2):
            sample = {
                'filename': f'fraud_sample_{i:03d}.wav',
                'label': 'fraudulent',
                'duration': random.randint(15, 45),
                'transcript': random.choice(self.fraud_scenarios),
                'speaker_type': random.choice(['synthetic', 'voice_changer', 'robotic']),
                'background_noise': random.choice(['none', 'office', 'street', 'static']),
                'quality': random.choice(['low', 'medium', 'high'])
            }
            metadata.append(sample)
        
        # Generate safe samples
        for i in range(num_samples // 2):
            sample = {
                'filename': f'safe_sample_{i:03d}.wav',
                'label': 'safe',
                'duration': random.randint(10, 30),
                'transcript': random.choice(self.safe_scenarios),
                'speaker_type': 'human',
                'background_noise': random.choice(['none', 'home', 'office']),
                'quality': random.choice(['medium', 'high'])
            }
            metadata.append(sample)
        
        return metadata

class VideoDataAugmenter:
    """Video data augmentation for fraud detection training."""
    
    def __init__(self):
        self.deepfake_scenarios = [
            "CEO announcing fake company merger",
            "Politician making fabricated policy statement",
            "Celebrity endorsing fraudulent product",
            "Government official giving false information",
            "Expert providing fake testimony"
        ]
        
        self.real_scenarios = [
            "Genuine job interview video call",
            "Authentic business presentation",
            "Real family video conversation",
            "Legitimate news reporter segment",
            "Actual educational tutorial"
        ]
    
    def generate_video_metadata(self, num_samples: int = 30) -> List[Dict]:
        """Generate synthetic video sample metadata."""
        metadata = []
        
        # Generate deepfake samples
        for i in range(num_samples // 2):
            sample = {
                'filename': f'deepfake_{i:03d}.mp4',
                'label': 'deepfake',
                'duration': random.randint(30, 180),
                'description': random.choice(self.deepfake_scenarios),
                'resolution': random.choice(['720p', '1080p', '480p']),
                'fps': random.choice([24, 25, 30]),
                'compression': random.choice(['high', 'medium', 'low']),
                'artifacts': random.choice(['visible', 'subtle', 'none'])
            }
            metadata.append(sample)
        
        # Generate real samples
        for i in range(num_samples // 2):
            sample = {
                'filename': f'real_{i:03d}.mp4',
                'label': 'real',
                'duration': random.randint(60, 300),
                'description': random.choice(self.real_scenarios),
                'resolution': random.choice(['720p', '1080p']),
                'fps': random.choice([25, 30]),
                'compression': random.choice(['medium', 'low']),
                'artifacts': 'none'
            }
            metadata.append(sample)
        
        return metadata

class MultiModalAugmenter:
    """Combined augmenter for multi-modal fraud detection."""
    
    def __init__(self):
        self.text_augmenter = TextDataAugmenter()
        self.audio_augmenter = AudioDataAugmenter()
        self.video_augmenter = VideoDataAugmenter()
    
    def generate_comprehensive_dataset(self, 
                                     text_samples: int = 500,
                                     audio_samples: int = 50,
                                     video_samples: int = 30) -> Dict:
        """Generate a comprehensive multi-modal dataset."""
        
        # Generate text data
        fraud_texts = self.text_augmenter.generate_fraudulent_text(text_samples // 2)
        safe_texts = self.text_augmenter.generate_safe_text(text_samples // 2)
        
        # Generate audio metadata
        audio_metadata = self.audio_augmenter.generate_audio_metadata(audio_samples)
        
        # Generate video metadata
        video_metadata = self.video_augmenter.generate_video_metadata(video_samples)
        
        return {
            'text_data': fraud_texts + safe_texts,
            'audio_metadata': audio_metadata,
            'video_metadata': video_metadata,
            'statistics': {
                'total_text_samples': len(fraud_texts + safe_texts),
                'fraudulent_texts': len(fraud_texts),
                'safe_texts': len(safe_texts),
                'audio_samples': len(audio_metadata),
                'video_samples': len(video_metadata)
            }
        }
    
    def save_augmented_data(self, output_dir: str, dataset: Dict):
        """Save augmented dataset to files."""
        os.makedirs(output_dir, exist_ok=True)
        
        # Save text data as CSV
        text_df = pd.DataFrame(dataset['text_data'], columns=['text', 'label'])
        text_path = os.path.join(output_dir, 'augmented_text_dataset.csv')
        text_df.to_csv(text_path, index=False)
        
        # Save audio metadata as JSON
        audio_path = os.path.join(output_dir, 'augmented_audio_metadata.json')
        with open(audio_path, 'w') as f:
            json.dump(dataset['audio_metadata'], f, indent=2)
        
        # Save video metadata as JSON
        video_path = os.path.join(output_dir, 'augmented_video_metadata.json')
        with open(video_path, 'w') as f:
            json.dump(dataset['video_metadata'], f, indent=2)
        
        # Save statistics
        stats_path = os.path.join(output_dir, 'dataset_statistics.json')
        with open(stats_path, 'w') as f:
            json.dump(dataset['statistics'], f, indent=2)
        
        print(f"Augmented dataset saved to {output_dir}")
        return {
            'text_file': text_path,
            'audio_file': audio_path,
            'video_file': video_path,
            'stats_file': stats_path
        }

# Convenience functions
def augment_text_dataset(original_csv: str, output_csv: str, augmentation_factor: int = 2):
    """Augment existing text dataset."""
    augmenter = TextDataAugmenter()
    
    # Load original data
    df = pd.read_csv(original_csv)
    augmented_data = []
    
    for _, row in df.iterrows():
        variations = augmenter.augment_existing_text(
            row['text'], row['label'], augmentation_factor
        )
        augmented_data.extend(variations)
    
    # Save augmented dataset
    augmented_df = pd.DataFrame(augmented_data, columns=['text', 'label'])
    augmented_df.to_csv(output_csv, index=False)
    
    print(f"Augmented {len(df)} samples to {len(augmented_df)} samples")
    return output_csv

def generate_synthetic_dataset(output_dir: str):
    """Generate complete synthetic multi-modal dataset."""
    augmenter = MultiModalAugmenter()
    dataset = augmenter.generate_comprehensive_dataset()
    return augmenter.save_augmented_data(output_dir, dataset)

# Example usage
if __name__ == "__main__":
    print("Testing Data Augmentation Utilities")
    print("=" * 50)
    
    # Test text augmentation
    text_augmenter = TextDataAugmenter()
    
    print("Sample Fraudulent Texts:")
    fraud_samples = text_augmenter.generate_fraudulent_text(5)
    for text, label in fraud_samples:
        print(f"  {label}: {text}")
    
    print("\nSample Safe Texts:")
    safe_samples = text_augmenter.generate_safe_text(5)
    for text, label in safe_samples:
        print(f"  {label}: {text}")
    
    print("\nMulti-modal Dataset Generation:")
    augmenter = MultiModalAugmenter()
    dataset = augmenter.generate_comprehensive_dataset(
        text_samples=20, audio_samples=10, video_samples=6
    )
    
    print("Dataset Statistics:")
    for key, value in dataset['statistics'].items():
        print(f"  {key}: {value}")
