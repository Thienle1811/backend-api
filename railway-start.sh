#!/bin/bash
# Railway startup script for Apartment Management API

set -e

echo "🚂 Starting Apartment Management API on Railway..."

# Check if we're in Railway environment
if [ -n "$RAILWAY_ENVIRONMENT" ]; then
    echo "📍 Running in Railway environment: $RAILWAY_ENVIRONMENT"
fi

# Wait for database to be ready
echo "⏳ Waiting for database connection..."
python -c "
import time
import os
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError

max_retries = 30
retry_count = 0

while retry_count < max_retries:
    try:
        engine = create_engine(os.getenv('DATABASE_URL'))
        with engine.connect() as conn:
            conn.execute('SELECT 1')
        print('✅ Database connection successful!')
        break
    except OperationalError as e:
        retry_count += 1
        print(f'⏳ Database not ready, retrying... ({retry_count}/{max_retries})')
        time.sleep(2)
else:
    print('❌ Database connection failed after maximum retries')
    exit(1)
"

# Run database migrations
echo "🔄 Running database migrations..."
uv run alembic upgrade head

# Create initial data if needed
echo "🌱 Creating initial data..."
uv run python -c "
from app.initial_data import create_initial_data
try:
    create_initial_data()
    print('✅ Initial data created successfully!')
except Exception as e:
    print(f'⚠️  Initial data creation failed: {e}')
    print('Continuing without initial data...')
"

# Start the FastAPI application
echo "🚀 Starting FastAPI server..."
exec uv run fastapi run app/main.py --host 0.0.0.0 --port $PORT
