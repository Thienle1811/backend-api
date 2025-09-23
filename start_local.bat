@echo off
echo 🚀 Starting Apartment Management Backend API
echo ==========================================

REM Check if virtual environment exists
if not exist ".venv" (
    echo ❌ Virtual environment not found. Please run: uv sync
    pause
    exit /b 1
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call .venv\Scripts\activate

REM Check if .env file exists
if not exist ".env" (
    echo ❌ .env file not found. Please create it with your configuration.
    pause
    exit /b 1
)

REM Run database migrations
echo 🗄️ Running database migrations...
alembic upgrade head

REM Start the FastAPI server
echo 🌐 Starting FastAPI server...
echo.
echo 📍 API will be available at: http://localhost:8000
echo 📚 API docs will be available at: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

fastapi run app/main.py --reload
