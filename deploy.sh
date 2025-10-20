#!/bin/bash
# Simple deployment script for Railway

echo "🚀 Starting deployment..."

# Navigate to app directory
cd /app

echo "📝 Creating initial data (includes table creation)..."
python app/initial_data_simple.py

if [ $? -eq 0 ]; then
    echo "✅ Initial data creation completed successfully"
    echo "🚀 Starting FastAPI application..."
    uvicorn app.main:app --host 0.0.0.0 --port $PORT
else
    echo "❌ Initial data creation failed"
    exit 1
fi
