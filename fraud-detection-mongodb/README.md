# 🚀 Fraud Detection System - MongoDB Backend

A FastAPI backend with MongoDB connection using the Motor async driver. Supports both local MongoDB and MongoDB Atlas.

## 📁 Project Structure

```
fraud-detection-mongodb/
├── main.py                     # FastAPI application entry point
├── requirements.txt            # Python dependencies
├── start_server.py            # Startup script
├── README.md                  # This file
│
├── database/
│   ├── mongo.py              # MongoDB connection setup
│   └── seed.py               # Optional mock data seeding
│
└── routes/
    └── test_routes.py        # Example API for MongoDB operations
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- MongoDB (local or Atlas)

### Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up MongoDB:**
   
   **Local MongoDB:**
   ```bash
   # MongoDB should be running on localhost:27017
   # Default connection string: mongodb://localhost:27017
   ```
   
   **MongoDB Atlas:**
   ```bash
   # Set environment variable
   export MONGO_URI="mongodb+srv://username:password@cluster.mongodb.net/"
   ```

3. **Start the server:**
   ```bash
   python start_server.py
   # OR
   uvicorn main:app --reload
   ```

4. **Access the API:**
   - API Documentation: http://127.0.0.1:8000/docs
   - Health Check: http://127.0.0.1:8000/health
   - Root: http://127.0.0.1:8000/

## 🗄️ Database Configuration

### Database: `fraud_detection`
### Collections:
- **scam_attempts**: Fraud detection analysis results
- **reports**: User-submitted fraud reports  
- **users**: User accounts and profiles

### Connection Options:
- **Local**: `mongodb://localhost:27017` (default)
- **Atlas**: Set `MONGO_URI` environment variable

## 🔧 API Endpoints

### Test Routes (`/test`)

- `POST /test/insert` - Insert dummy scam attempts data
- `GET /test/all` - Get all scam attempts
- `POST /test/insert-report` - Insert a new report
- `POST /test/insert-user` - Insert a new user
- `GET /test/reports` - Get all reports
- `GET /test/users` - Get all users
- `GET /test/stats` - Get database statistics
- `GET /test/health` - Check database health
- `DELETE /test/clear` - Clear all data (for testing)

### System Routes

- `GET /` - Root endpoint with system info
- `GET /health` - Health check
- `GET /info` - Application information

## 📊 Example Usage

### 1. Insert Dummy Data
```bash
curl -X POST "http://127.0.0.1:8000/test/insert"
```

### 2. Get All Scam Attempts
```bash
curl -X GET "http://127.0.0.1:8000/test/all"
```

### 3. Insert a Report
```bash
curl -X POST "http://127.0.0.1:8000/test/insert-report" \
  -H "Content-Type: application/json" \
  -d '{
    "user_input": "Received suspicious call asking for PIN",
    "channel": "phone",
    "severity": "High"
  }'
```

## 🔧 Environment Variables

- `MONGO_URI`: MongoDB connection string (default: mongodb://localhost:27017)

## 🏗️ Features

- ✅ **Async MongoDB Operations** using Motor driver
- ✅ **Local & Atlas Support** with environment configuration
- ✅ **Automatic Indexing** for better performance
- ✅ **Health Monitoring** with connection checks
- ✅ **CORS Enabled** for frontend integration
- ✅ **Comprehensive API Documentation** with Swagger UI
- ✅ **Error Handling** with proper HTTP status codes
- ✅ **Data Validation** using Pydantic models

## 🧪 Testing

The system includes comprehensive test routes for:
- Data insertion and retrieval
- Database health monitoring
- Collection statistics
- Error handling

## 🚀 Production Deployment

For production deployment:

1. **Set up MongoDB Atlas** or production MongoDB instance
2. **Configure environment variables**
3. **Use production WSGI server** (Gunicorn)
4. **Set up monitoring and logging**
5. **Configure proper security settings**

## 📝 Next Steps

1. **Start MongoDB** (local or Atlas)
2. **Install dependencies**: `pip install -r requirements.txt`
3. **Run the server**: `python start_server.py`
4. **Test the API**: Visit http://127.0.0.1:8000/docs
5. **Insert test data**: Use the test endpoints
6. **Build your application**: Extend the routes and models

## 🎉 Ready to Use!

Your MongoDB backend is now ready for fraud detection applications!
