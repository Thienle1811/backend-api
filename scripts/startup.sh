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

echo "🗄️ Checking current migration status..."
alembic current || echo "No migrations applied yet"

echo "🗄️ Running database migrations..."
echo "Executing: alembic upgrade head"
alembic upgrade head

echo "📋 Verifying migration status..."
alembic current

echo "🔍 Checking if buildings table exists..."
python -c "
from app.core.database import engine
from sqlalchemy import text
try:
    with engine.connect() as conn:
        result = conn.execute(text('SELECT 1 FROM buildings LIMIT 1'))
        print('✅ Buildings table exists')
except Exception as e:
    print(f'❌ Buildings table does not exist: {e}')
    print('Creating buildings table manually...')
    with engine.connect() as conn:
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS buildings (
                building_id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                address VARCHAR(255) NOT NULL,
                description VARCHAR(500),
                total_floors INTEGER NOT NULL,
                total_units_per_floor INTEGER NOT NULL,
                is_active BOOLEAN NOT NULL DEFAULT true,
                floor_plan_config VARCHAR(10000),
                created_at TIMESTAMP NOT NULL DEFAULT NOW(),
                updated_at TIMESTAMP NOT NULL DEFAULT NOW()
            )
        '''))
        conn.commit()
    print('✅ Buildings table created manually')
"

echo "🏢 Creating initial data..."
python app/initial_data.py

echo "🚀 Starting FastAPI server..."
uvicorn app.main:app --host 0.0.0.0 --port $PORT
