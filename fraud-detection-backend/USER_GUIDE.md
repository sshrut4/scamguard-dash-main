# 📝 User Guide - Fraud Detection System

## Getting Started

The Fraud Detection System is now ready for you to enter your own data! The system starts with empty tables and will populate as you use the various analysis features.

## 🚀 How to Use the System

### 1. Start the Server

**Windows:**
```bash
# Double-click start_server.bat
# OR run in command prompt:
start_server.bat
```

**Manual:**
```bash
# Install dependencies
pip install -r requirements.txt

# Start server
uvicorn main:app --reload
```

### 2. Access the API

- **API Documentation**: http://127.0.0.1:8000/docs
- **Health Check**: http://127.0.0.1:8000/health
- **Home**: http://127.0.0.1:8000/

## 📊 Available Analysis Features

### Text Analysis
Analyze text messages, emails, or any text content for scam indicators.

**Endpoint:** `POST /analyze/text/analyze`

**Example Request:**
```json
{
  "text": "URGENT: Your account will be suspended. Click here to verify immediately!",
  "sender": "noreply@bank-security.com",
  "context": "Received via email"
}
```

**Example Response:**
```json
{
  "risk_score": 85,
  "risk_level": "High",
  "highlighted_indicators": ["URGENT", "suspended", "click here", "verify"],
  "recommendation": "This message contains multiple scam indicators. Do not click any links or provide personal information.",
  "confidence": 0.92,
  "analysis_details": {
    "keywords_found": 4,
    "urgency_score": 0.9,
    "suspicious_patterns": ["phishing", "urgent_action"]
  },
  "processing_time": 0.15
}
```

### Audio Analysis
Analyze audio files for voice spoofing and scam indicators.

**Endpoint:** `POST /analyze/audio/analyze`

**Upload an audio file** (WAV, MP3, M4A, FLAC, OGG) and get:
- Voice spoofing detection
- Audio transcription
- Risk assessment
- Quality analysis

### Video Analysis
Analyze video files for deepfake detection and manipulation.

**Endpoint:** `POST /analyze/video/analyze`

**Upload a video file** (MP4, AVI, MOV, MKV, WEBM) and get:
- Deepfake detection
- Facial analysis
- Manipulation indicators
- Risk assessment

### Manual Reports
Submit manual fraud reports for review.

**Endpoint:** `POST /report/manual`

**Example Request:**
```json
{
  "user_input": "Received a suspicious call asking for my PIN number",
  "channel": "phone",
  "sender_info": "Unknown caller, blocked number",
  "incident_type": "voice_spoofing",
  "severity": "High"
}
```

## 📈 Viewing Your Data

### Statistics Dashboard
- **Overview**: `GET /stats/overview`
- **Trends**: `GET /stats/trends?days=30`
- **Keywords**: `GET /stats/keywords`
- **Channels**: `GET /stats/channels`

### Analysis History
- **Text History**: `GET /analyze/text/history`
- **Audio History**: `GET /analyze/audio/history`
- **Video History**: `GET /analyze/video/history`
- **Report History**: `GET /report/history`

## 🔧 Testing the System

Run the test script to verify everything works:
```bash
python test_api.py
```

## 📱 Frontend Integration

The system is designed to work with a React frontend. Key integration points:

1. **CORS enabled** for `localhost:3000`
2. **File upload support** for audio/video analysis
3. **Real-time statistics** for dashboard
4. **Consistent JSON responses** across all endpoints

## 🎯 Example Workflow

1. **Start the server** using `start_server.bat`
2. **Test text analysis** with a suspicious message
3. **Upload an audio file** for voice analysis
4. **Submit a manual report** about a suspicious incident
5. **View statistics** to see your data populate
6. **Check trends** to see patterns over time

## 📊 Understanding the Data

### Risk Levels
- **High (80-100)**: Multiple scam indicators detected
- **Medium (50-79)**: Some suspicious patterns found
- **Low (0-49)**: Minimal or no suspicious indicators

### Analysis Types
- **Text**: Keyword analysis, urgency detection, phishing patterns
- **Audio**: Voice spoofing, transcription, quality assessment
- **Video**: Deepfake detection, facial analysis, manipulation indicators

### Database Tables
- **scam_attempts**: Stores all analysis results
- **reports**: Stores user-submitted reports

## 🚨 Important Notes

- The system starts with **empty tables** - no demo data
- All analysis results are **automatically saved** to the database
- **File uploads** are stored in the `uploads/` directory
- The system uses **placeholder ML models** - replace with real models for production

## 🔄 Data Management

- **Reset database**: Delete `fraud_detection.db` and restart server
- **Export data**: Use the stats export endpoints
- **View logs**: Check console output for processing details

## 🎉 Ready to Use!

Your fraud detection system is now ready for real-world use. Start by analyzing some text content, then explore the audio and video analysis features. The system will build up a comprehensive database of your fraud detection activities over time.
