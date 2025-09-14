# 🗄️ MongoDB Setup Guide

## Option 1: Install MongoDB Locally (Recommended for Development)

### Windows:
1. **Download MongoDB Community Server:**
   - Go to: https://www.mongodb.com/try/download/community
   - Select Windows and download the MSI installer

2. **Install MongoDB:**
   - Run the MSI installer
   - Choose "Complete" installation
   - Install MongoDB as a Windows Service

3. **Start MongoDB:**
   ```bash
   # MongoDB should start automatically as a Windows service
   # Or start manually:
   net start MongoDB
   ```

4. **Verify Installation:**
   ```bash
   # Open Command Prompt and run:
   mongod --version
   ```

### macOS:
```bash
# Using Homebrew
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb/brew/mongodb-community
```

### Linux (Ubuntu/Debian):
```bash
# Import MongoDB public key
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -

# Create list file
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list

# Update package database
sudo apt-get update

# Install MongoDB
sudo apt-get install -y mongodb-org

# Start MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod
```

## Option 2: Use MongoDB Atlas (Cloud)

1. **Create Free Account:**
   - Go to: https://www.mongodb.com/atlas
   - Sign up for a free account

2. **Create Cluster:**
   - Choose "Free" tier (M0)
   - Select your preferred region
   - Create cluster

3. **Get Connection String:**
   - Click "Connect" on your cluster
   - Choose "Connect your application"
   - Copy the connection string

4. **Set Environment Variable:**
   ```bash
   # Windows
   set MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
   
   # macOS/Linux
   export MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
   ```

## Option 3: Use Docker (Quick Setup)

```bash
# Run MongoDB in Docker container
docker run -d --name mongodb -p 27017:27017 mongo:latest

# Verify it's running
docker ps
```

## 🔧 Testing Your Setup

1. **Check if MongoDB is running:**
   ```bash
   # Windows
   net start | findstr MongoDB
   
   # macOS/Linux
   brew services list | grep mongodb
   # OR
   sudo systemctl status mongod
   ```

2. **Test connection:**
   ```bash
   # Connect to MongoDB shell
   mongosh
   
   # Or test from Python
   python -c "import pymongo; pymongo.MongoClient('mongodb://localhost:27017').admin.command('ping')"
   ```

## 🚀 Running the Application

Once MongoDB is set up:

1. **Start the server:**
   ```bash
   python start_server.py
   ```

2. **Test the API:**
   ```bash
   # Insert dummy data
   curl -X POST "http://127.0.0.1:8000/test/insert"
   
   # Get all data
   curl -X GET "http://127.0.0.1:8000/test/all"
   ```

## 🔍 Troubleshooting

### Common Issues:

1. **"No connection could be made"**
   - MongoDB is not running
   - Solution: Start MongoDB service

2. **"Authentication failed"**
   - Wrong username/password
   - Solution: Check connection string

3. **"Connection timeout"**
   - Network issues
   - Solution: Check firewall settings

### Quick Fixes:

```bash
# Windows - Restart MongoDB service
net stop MongoDB
net start MongoDB

# macOS - Restart MongoDB
brew services restart mongodb/brew/mongodb-community

# Linux - Restart MongoDB
sudo systemctl restart mongod
```

## 📝 Environment Variables

Create a `.env` file in your project root:

```env
# For local MongoDB
MONGO_URI=mongodb://localhost:27017

# For MongoDB Atlas
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/

# For custom MongoDB instance
MONGO_URI=mongodb://username:password@host:port/
```

## 🎉 Ready to Go!

Once MongoDB is running, your FastAPI backend will automatically connect and you can start using all the features!
