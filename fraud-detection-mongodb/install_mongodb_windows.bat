@echo off
echo Installing MongoDB on Windows...
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Running as Administrator - Good!
) else (
    echo Please run this script as Administrator
    echo Right-click and select "Run as administrator"
    pause
    exit /b 1
)

echo.
echo Step 1: Downloading MongoDB Community Server...
echo.

REM Create temp directory
if not exist "C:\temp" mkdir "C:\temp"
cd /d "C:\temp"

REM Download MongoDB (you may need to update this URL for the latest version)
echo Downloading MongoDB Community Server...
powershell -Command "Invoke-WebRequest -Uri 'https://fastdl.mongodb.org/windows/mongodb-windows-x86_64-7.0.4-signed.msi' -OutFile 'mongodb-windows-x86_64-7.0.4-signed.msi'"

if exist "mongodb-windows-x86_64-7.0.4-signed.msi" (
    echo Download successful!
) else (
    echo Download failed. Please download manually from: https://www.mongodb.com/try/download/community
    pause
    exit /b 1
)

echo.
echo Step 2: Installing MongoDB...
echo.

REM Install MongoDB
msiexec /i "mongodb-windows-x86_64-7.0.4-signed.msi" /quiet /norestart

echo.
echo Step 3: Creating MongoDB data directory...
echo.

REM Create data directory
if not exist "C:\data\db" mkdir "C:\data\db"

echo.
echo Step 4: Starting MongoDB service...
echo.

REM Start MongoDB service
net start MongoDB

echo.
echo Step 5: Testing MongoDB connection...
echo.

REM Test connection
timeout /t 5 /nobreak >nul
mongod --version

echo.
echo MongoDB installation completed!
echo.
echo To verify MongoDB is running:
echo 1. Open Command Prompt as Administrator
echo 2. Run: net start MongoDB
echo 3. Run: mongosh
echo.
echo Your FastAPI backend should now connect to MongoDB!
echo.
pause
