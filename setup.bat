@echo off
REM Setup script for AI Microservices project on Windows

echo 🚀 Setting up AI Microservices project...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is not installed. Please install Node.js 16+ first.
    exit /b 1
)

echo ✅ Prerequisites check passed

REM Setup Python virtual environment
echo 📦 Setting up Python virtual environment...
python -m venv venv

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install Python dependencies
echo 📦 Installing Python dependencies...
pip install -r requirements.txt

REM Setup environment file
if not exist .env (
    echo 📝 Creating environment file...
    copy .env.example .env
    echo ⚠️  Please edit .env file with your API keys and configuration
)

REM Setup frontend
echo 📦 Setting up frontend dependencies...
cd frontend
npm install
cd ..

REM Create necessary directories
echo 📁 Creating necessary directories...
if not exist data\vectordb mkdir data\vectordb
if not exist uploads mkdir uploads

echo ✅ Setup completed successfully!
echo.
echo 🎯 Next steps:
echo 1. Edit .env file with your API keys
echo 2. Start backend: cd backend ^&^& python main.py
echo 3. Start frontend: cd frontend ^&^& npm run dev
echo 4. Visit http://localhost:3000
echo.
echo 📚 Documentation: http://localhost:8000/docs
echo 🧪 Run tests: pytest tests/ -v

pause