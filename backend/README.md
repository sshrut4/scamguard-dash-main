# ScamGuard Fraud Detection Backend

A comprehensive Python FastAPI backend for fraud detection and report generation system.

## 🚀 Features

- **Fraud Report Submission**: Submit detailed fraud reports with evidence
- **Dual Storage**: MongoDB with JSON fallback for reliability
- **Report Generation**: Automatic PDF and Word document generation
- **AI Risk Analysis**: Intelligent risk scoring and recommendations
- **File Upload**: Evidence file upload support
- **RESTful API**: Complete CRUD operations for fraud reports

## 📂 Project Structure

```
backend/
├── main.py                  # FastAPI entry point
├── database.py              # MongoDB/JSON storage manager
├── models.py                # Pydantic data models
├── routes/
│   └── report_routes.py     # API endpoints for reports
├── services/
│   └── report_generator.py  # PDF/Word report generator
├── reports/                 # Generated reports storage
├── uploads/                 # Evidence files storage
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🛠️ Installation

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Optional: MongoDB Setup**
```bash
# Install MongoDB locally or use MongoDB Atlas
# The system will automatically fall back to JSON storage if MongoDB is unavailable
```

3. **Run the Server**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## 📋 API Endpoints

### Submit Fraud Report
```http
POST /report/submit
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "scam_type": "Phishing Email",
  "description": "Received fake bank email asking for OTP",
  "evidence_path": "/uploads/evidence.png",
  "location": "Mumbai, India",
  "amount_lost": 5000.0,
  "fraudster_contact": "fake@bank.com"
}
```

**Response:**
```json
{
  "message": "Report submitted successfully",
  "case_id": "CASE20240114ABC123",
  "pdf_report": "/report/download/pdf/CASE20240114ABC123",
  "docx_report": "/report/download/docx/CASE20240114ABC123",
  "ai_risk_score": 87
}
```

### Get Report Details
```http
GET /report/{case_id}
```

### Download Reports
```http
GET /report/download/pdf/{case_id}    # Download PDF
GET /report/download/docx/{case_id}   # Download Word document
```

### Upload Evidence
```http
POST /report/upload-evidence
Content-Type: multipart/form-data

file: [evidence file]
```

### Get All Reports (Admin)
```http
GET /report/all
```

### Update Report Status
```http
PUT /report/{case_id}/status?status=under_investigation
```

## 🔧 Configuration

### Database Configuration
The system automatically tries to connect to MongoDB at `mongodb://localhost:27017/`. If MongoDB is unavailable, it falls back to JSON file storage (`fraud_reports.json`).

### Supported Scam Types
- Phishing Email
- Phone Call Scam
- SMS Fraud
- Deepfake
- Transaction Fraud
- Investment Scam
- Romance Scam
- Tech Support Scam
- Cryptocurrency Scam
- Identity Theft

### AI Risk Scoring
The system generates intelligent risk scores (50-99%) based on:
- Scam type base scores
- Keyword analysis in descriptions
- Random variance for realistic scoring

## 📄 Report Generation

### PDF Reports
- Professional layout with tables and styling
- Case information, reporter details, incident analysis
- AI risk assessment and safety recommendations
- Generated using ReportLab library

### Word Documents
- Structured document with proper formatting
- Same content as PDF in Word format
- Compatible with Microsoft Word and LibreOffice
- Generated using python-docx library

## 🔒 Security Features

- Input validation using Pydantic models
- File upload restrictions and validation
- Error handling and logging
- CORS protection for frontend integration

## 🚀 Production Deployment

1. **Environment Variables**
```bash
export MONGODB_URL="your_mongodb_connection_string"
export API_HOST="0.0.0.0"
export API_PORT="8000"
```

2. **Docker Deployment** (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

3. **Run with Gunicorn**
```bash
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 📊 API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🧪 Testing

Test the API using curl or any HTTP client:

```bash
# Submit a test report
curl -X POST "http://localhost:8000/report/submit" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Test User",
       "scam_type": "Phishing Email",
       "description": "Test fraud report"
     }'

# Check health
curl http://localhost:8000/health
```

## 📝 Logging

The system includes comprehensive logging:
- Request/response logging
- Error tracking
- Database operation logs
- Report generation logs

Logs are output to console with timestamps and log levels.

## 🤝 Integration with Frontend

This backend is designed to work with the ScamGuard React frontend. Update the frontend API base URL to point to this backend:

```typescript
const API_BASE_URL = "http://localhost:8000";
```

## 📞 Support

For issues or questions:
1. Check the logs for error details
2. Verify MongoDB connection (if using MongoDB)
3. Ensure all dependencies are installed
4. Check file permissions for reports and uploads directories
