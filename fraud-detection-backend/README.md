# Multi-Channel Digital Fraud Detection System Backend

A FastAPI-based backend service for detecting fraud across text, audio, and video channels using AI/ML models.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. **Navigate to the backend directory:**
   ```bash
   cd fraud-detection-backend
   ```

2. **Start the server (Windows - Recommended):**
   ```bash
   # Double-click start_server.bat
   # OR run in command prompt:
   start_server.bat
   ```

3. **Manual Installation:**
   ```bash
   # Create a virtual environment
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Start the development server
   uvicorn main:app --reload
   ```

4. **Access the API documentation:**
   - Swagger UI: http://127.0.0.1:8000/docs
   - ReDoc: http://127.0.0.1:8000/redoc
   - Home: http://127.0.0.1:8000/

## 📁 Project Structure

```
fraud-detection-backend/
├── main.py                     # FastAPI application entry point
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── routes/                     # API route handlers
│   ├── text_routes.py         # Text analysis endpoints
│   ├── audio_routes.py        # Audio analysis endpoints
│   ├── video_routes.py        # Video analysis endpoints
│   ├── report_routes.py       # User reporting endpoints
│   └── stats_routes.py        # Analytics endpoints
├── models/                     # Database models
│   ├── base.py                # SQLAlchemy base configuration
│   ├── scam_attempts.py       # Scam attempts table model
│   └── reports.py             # Reports table model
├── schemas/                    # Pydantic schemas
│   ├── text_schema.py         # Text analysis request/response schemas
│   ├── audio_schema.py        # Audio analysis schemas
│   ├── video_schema.py        # Video analysis schemas
│   └── report_schema.py       # Report schemas
├── services/                   # Business logic
│   ├── text_service.py        # NLP scam detection service
│   ├── audio_service.py       # Speech-to-text & spoof detection
│   ├── video_service.py       # Deepfake video detection
│   └── stats_service.py       # Analytics service
├── ml_models/                  # ML Models & data
│   ├── text_model.pkl         # Text scam detection model
│   ├── audio_model.pkl        # Voice spoofing detection model
│   ├── video_model.pkl        # Deepfake detection model
│   └── keyword_list.json      # Scam keywords database
├── database/                   # Database utilities
│   ├── db.py                  # Database connection & setup
│   └── seed.py                # Database seeding
└── utils/                      # Helper functions
    ├── alerts.py              # Alert formatting utilities
    ├── file_handler.py        # File processing utilities
    └── explainability.py      # ML explainability tools
```

## 🔧 API Endpoints

### Text Analysis
- `POST /analyze/text` - Analyze text for scam indicators
- `GET /analyze/text/keywords` - Get list of scam keywords

### Audio Analysis
- `POST /analyze/audio` - Analyze audio file for voice spoofing
- `POST /analyze/audio/transcribe` - Transcribe audio to text

### Video Analysis
- `POST /analyze/video` - Analyze video for deepfake detection
- `POST /analyze/video/frames` - Analyze specific video frames

### Reports
- `POST /report/manual` - Submit manual fraud report
- `GET /report/history` - Get user's report history

### Analytics
- `GET /stats/overview` - Get fraud detection statistics
- `GET /stats/trends` - Get trend analysis
- `GET /stats/keywords` - Get top scam keywords

## 🤖 AI/ML Features

### Text Detection
- Keyword-based scam detection
- Sentiment analysis for urgency indicators
- Pattern recognition for common scam phrases

### Audio Processing
- Speech-to-text transcription
- Voice spoofing detection
- Audio quality analysis

### Video Processing
- Deepfake detection using facial analysis
- Lip-sync verification
- Blink pattern analysis

## 📊 Response Format

All analysis endpoints return standardized responses:

```json
{
  "risk_score": 85,
  "risk_level": "High",
  "highlighted_indicators": ["urgent", "verify account", "click here"],
  "recommendation": "This message contains multiple scam indicators. Do not click any links or provide personal information.",
  "confidence": 0.92,
  "analysis_details": {
    "keywords_found": 3,
    "urgency_score": 0.8,
    "suspicious_patterns": ["phishing", "urgent_action"]
  }
}
```

## 🗄️ Database

The system uses SQLite for the proof-of-concept with the following tables:

- **scam_attempts**: Stores detected scam attempts
- **reports**: Stores user-submitted reports

**Note**: The database starts **empty** - no demo data is included. Users enter their own data through the API endpoints, and the system builds up a comprehensive database over time.

## 🔒 Security Features

- CORS enabled for React frontend
- Input validation using Pydantic
- File upload security checks
- Rate limiting (can be added)

## 🚀 Deployment

For production deployment:

1. Set up a PostgreSQL database
2. Configure environment variables
3. Use a production WSGI server like Gunicorn
4. Set up proper logging and monitoring

## 📝 Development

To add new features:

1. Create new schemas in `schemas/`
2. Implement business logic in `services/`
3. Add API routes in `routes/`
4. Update database models if needed
5. Add tests for new functionality

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.
