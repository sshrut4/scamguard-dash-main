@echo off
echo Starting MongoDB using Docker...
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorLevel% == 0 (
    echo Docker is installed!
) else (
    echo Docker is not installed. Please install Docker Desktop first.
    echo Download from: https://www.docker.com/products/docker-desktop/
    pause
    exit /b 1
)

echo.
echo Starting MongoDB container...
echo.

REM Stop existing MongoDB container if running
docker stop mongodb 2>nul
docker rm mongodb 2>nul

REM Start new MongoDB container
docker run -d --name mongodb -p 27017:27017 mongo:latest

echo.
echo Waiting for MongoDB to start...
timeout /t 10 /nobreak >nul

echo.
echo Testing MongoDB connection...
docker exec mongodb mongosh --eval "db.adminCommand('ping')"

if %errorLevel% == 0 (
    echo.
    echo ✅ MongoDB is running successfully!
    echo.
    echo MongoDB is now available at: mongodb://localhost:27017
    echo.
    echo You can now start your FastAPI backend:
    echo python start_server.py
    echo.
) else (
    echo.
    echo ❌ MongoDB failed to start. Please check Docker logs:
    echo docker logs mongodb
    echo.
)

echo.
echo To stop MongoDB later, run:
echo docker stop mongodb
echo.
pause
