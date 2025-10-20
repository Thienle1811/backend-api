#!/bin/bash
# setup_database.sh - Complete database setup script

echo "🚀 Starting database setup..."

# Navigate to app directory
cd /app

echo "📊 Running database migrations..."
alembic upgrade head

if [ $? -eq 0 ]; then
    echo "✅ Database migrations completed successfully"
    
    echo "📝 Creating initial data..."
    python app/initial_data_simple.py
    
    if [ $? -eq 0 ]; then
        echo "✅ Initial data creation completed successfully"
        echo "🚀 Starting FastAPI application..."
        uvicorn app.main:app --host 0.0.0.0 --port $PORT
    else
        echo "❌ Initial data creation failed"
        exit 1
    fi
else
    echo "❌ Database migrations failed"
    exit 1
fi
