#!/bin/bash
set -e

echo "🚀 Starting Railway deployment process..."

# Change to app directory
cd /app

echo "📊 Checking database connection..."
python -c "
from app.core.database import engine
from sqlalchemy import text
try:
    with engine.connect() as conn:
        result = conn.execute(text('SELECT 1'))
        print('✅ Database connection successful')
except Exception as e:
    print(f'❌ Database connection failed: {e}')
    exit(1)
"

echo "🗄️ Running database migrations..."
alembic upgrade head

echo "📋 Checking migration status..."
alembic current

echo "🏢 Creating initial data..."
python app/initial_data.py

echo "🚀 Starting FastAPI server..."
uvicorn app.main:app --host 0.0.0.0 --port $PORT
