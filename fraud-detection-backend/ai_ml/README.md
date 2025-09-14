# Multi-Modal AI/ML Fraud Detection System

A comprehensive fraud detection system that analyzes text, audio, and video content to identify potential scams and fraudulent activities.

## 🚀 Features

### Text Analysis
- **TF-IDF + Logistic Regression** for text classification
- **500+ synthetic training samples** with fraud patterns
- **Real-time risk assessment** with confidence scores
- **Keyword detection** for common fraud indicators

### Audio Analysis
- **Speech-to-text conversion** with fraud keyword spotting
- **Audio feature extraction** (MFCC, spectral features)
- **Voice spoof detection** using audio characteristics
- **Multi-format support** (WAV, MP3, M4A)

### Video Analysis
- **Deepfake detection** using blink rate analysis
- **Lip-sync consistency** checking
- **Video quality assessment** for authenticity
- **Frame-by-frame analysis** with OpenCV

## 📁 Project Structure

```
ai_ml/
├── text_model/
│   ├── dataset.csv              # 500+ labeled text samples
│   ├── train_text_model.py      # Train NLP classifier
│   ├── predict_text.py          # Text prediction API
│   ├── fraud_model.pkl          # Trained model
│   ├── vectorizer.pkl           # TF-IDF vectorizer
│   └── label_encoder.pkl        # Label encoder
│
├── audio_model/
│   ├── dataset/                 # Audio sample metadata
│   ├── train_audio_model.py     # Train audio classifier
│   ├── predict_audio.py         # Audio prediction API
│   ├── audio_fraud_model.pkl    # Trained model
│   ├── audio_scaler.pkl         # Feature scaler
│   └── fraud_keywords.json      # Fraud keywords list
│
├── video_model/
│   ├── dataset/                 # Video sample metadata
│   ├── train_video_model.py     # Train video classifier
│   ├── predict_video.py         # Video prediction API
│   ├── video_deepfake_model.pkl # Trained model
│   └── video_scaler.pkl         # Feature scaler
│
├── utils/
│   ├── preprocess.py            # Data preprocessing utilities
│   └── augment.py               # Data augmentation tools
│
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🛠️ Installation

1. **Install Python dependencies:**
```bash
cd fraud-detection-backend/ai_ml
pip install -r requirements.txt
```

2. **Download NLTK data:**
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

3. **Install system dependencies:**
```bash
# For audio processing (Windows)
pip install pyaudio

# For video processing
# Download dlib shape predictor (optional for advanced features)
```

## 🎯 Quick Start

### Train Models

```bash
# Train text model
python text_model/train_text_model.py

# Train audio model
python audio_model/train_audio_model.py

# Train video model
python video_model/train_video_model.py
```

### Use Prediction APIs

```python
# Text fraud detection
from ai_ml.text_model.predict_text import predict_text_risk

result = predict_text_risk("Urgent! Your account has been compromised!")
print(result)
# Output: {"label": "fraudulent", "confidence": 0.94, "risk_level": "high"}

# Audio fraud detection
from ai_ml.audio_model.predict_audio import predict_audio_risk

result = predict_audio_risk("path/to/audio/file.wav")
print(result)
# Output: {"label": "fraudulent", "confidence": 0.89, "transcript": "..."}

# Video deepfake detection
from ai_ml.video_model.predict_video import predict_video_risk

result = predict_video_risk("path/to/video/file.mp4")
print(result)
# Output: {"label": "deepfake", "confidence": 0.91, "suspicious_indicators": [...]}
```

## 📊 Model Performance

### Text Model
- **Accuracy**: ~95% on synthetic dataset
- **Features**: 5000 TF-IDF features with n-grams
- **Classes**: safe, suspicious, fraudulent
- **Training Time**: ~30 seconds

### Audio Model
- **Accuracy**: ~90% on synthetic dataset
- **Features**: MFCC + spectral + speech analysis
- **Classes**: safe, fraudulent
- **Training Time**: ~1 minute

### Video Model
- **Accuracy**: ~88% on synthetic dataset
- **Features**: Blink rate + lip-sync + quality metrics
- **Classes**: real, deepfake
- **Training Time**: ~2 minutes

## 🔧 Configuration

### Text Model Parameters
```python
TfidfVectorizer(
    max_features=5000,
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.95
)

LogisticRegression(
    max_iter=1000,
    class_weight='balanced'
)
```

### Audio Model Parameters
```python
RandomForestClassifier(
    n_estimators=100,
    class_weight='balanced'
)

# Audio processing
target_sr=22050
max_duration=30  # seconds
n_mfcc=13
```

### Video Model Parameters
```python
RandomForestClassifier(
    n_estimators=100,
    class_weight='balanced'
)

# Video processing
target_fps=30
max_duration=60  # seconds
```

## 🎨 Data Augmentation

Generate additional training data:

```python
from ai_ml.utils.augment import MultiModalAugmenter

augmenter = MultiModalAugmenter()
dataset = augmenter.generate_comprehensive_dataset(
    text_samples=1000,
    audio_samples=100,
    video_samples=50
)
```

## 🔍 Preprocessing

Clean and prepare data for training:

```python
from ai_ml.utils.preprocess import MultiModalPreprocessor

processor = MultiModalPreprocessor()

# Text preprocessing
clean_text = processor.preprocess_text("Raw text input")

# Audio preprocessing
audio_features = processor.preprocess_audio("audio_file.wav")

# Video preprocessing
video_features = processor.preprocess_video("video_file.mp4")
```

## 📈 Integration with FastAPI

The prediction functions are designed for seamless integration with the FastAPI backend:

```python
# In your FastAPI routes
from ai_ml.text_model.predict_text import predict_text_risk

@app.post("/analyze/text")
async def analyze_text(text: str):
    result = predict_text_risk(text)
    return result
```

## 🚨 Fraud Detection Patterns

### Text Patterns
- **Urgency**: "urgent", "immediate", "now"
- **Money**: "$", "payment", "refund", "prize"
- **Threats**: "arrest", "suspend", "expire"
- **Verification**: "verify", "confirm", "update"

### Audio Patterns
- **Keyword Detection**: Fraud-related terms in speech
- **Voice Characteristics**: Synthetic voice indicators
- **Background Analysis**: Unusual audio environments

### Video Patterns
- **Blink Rate**: Unnatural blinking patterns
- **Lip-Sync**: Audio-visual synchronization issues
- **Quality Metrics**: Compression artifacts and inconsistencies

## 🔒 Security Considerations

- Models are trained on synthetic data to avoid privacy issues
- No personal information is stored or logged
- All processing happens locally
- Models can be retrained with domain-specific data

## 🤝 Contributing

1. Add new fraud patterns to training data
2. Improve model architectures
3. Add support for new file formats
4. Enhance preprocessing pipelines
5. Add evaluation metrics and benchmarks

## 📝 License

This fraud detection system is part of the ScamGuard project.

## 🆘 Troubleshooting

### Common Issues

1. **NLTK Data Missing**
   ```python
   import nltk
   nltk.download('all')
   ```

2. **Audio Processing Errors**
   ```bash
   # Install system audio libraries
   pip install pyaudio soundfile
   ```

3. **Video Processing Issues**
   ```bash
   # Install OpenCV
   pip install opencv-python
   ```

4. **Memory Issues**
   - Reduce batch sizes in training
   - Use smaller feature dimensions
   - Process files in chunks

### Performance Optimization

- Use GPU acceleration for deep learning models
- Implement caching for frequently analyzed content
- Batch process multiple files together
- Use asynchronous processing for real-time analysis

---

**Built with ❤️ for fraud prevention and user safety**
