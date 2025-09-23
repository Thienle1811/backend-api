# 🚀 Local Development Setup Guide

This guide will help you set up and run the Apartment Management Backend API without Docker.

## 📋 Prerequisites

### 1. **Python 3.10+**
- Download from [python.org](https://www.python.org/downloads/)
- Verify installation: `python --version`

### 2. **PostgreSQL Database**
- Download from [postgresql.org](https://www.postgresql.org/download/)
- During installation, remember the password for the `postgres` user
- Default port: 5432
- Create a database: `apartment_management`

### 3. **uv (Package Manager)**
```bash
pip install uv
```

## 🔧 Setup Steps

### Step 1: Install Dependencies
```bash
# Navigate to project directory
cd apartment-management-backend-api

# Install dependencies
uv sync

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

### Step 2: Configure Environment
The `.env` file has been created for you. Update it with your actual values:

```env
# Project Configuration
PROJECT_NAME="Apartment Management API"
ENVIRONMENT="local"
SECRET_KEY="your-secret-key-here-change-this"
FRONTEND_HOST="http://localhost:3000"

# Database Configuration
POSTGRES_SERVER="localhost"
POSTGRES_PORT=5432
POSTGRES_USER="postgres"
POSTGRES_PASSWORD="your-postgres-password"  # ← Change this!
POSTGRES_DB="apartment_management"

# First Superuser (Admin Account)
FIRST_SUPERUSER="admin@example.com"
FIRST_SUPERUSER_PASSWORD="admin123"

# CORS Origins
BACKEND_CORS_ORIGINS="http://localhost:3000,http://localhost:5173"
```

### Step 3: Database Setup
```bash
# Run database migrations
alembic upgrade head
```

### Step 4: Run the Application
```bash
# Development server with auto-reload
fastapi run app/main.py --reload
```

## 🌐 Access Points

- **API**: http://localhost:8000
- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc

## 🧪 Testing

```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=app --cov-report=html
```

## 🔑 Default Admin Account

After running migrations, you'll have a default admin account:
- **Email**: admin@example.com
- **Password**: admin123

## 📝 API Endpoints

### Authentication
- `POST /api/v1/login/access-token` - Login
- `POST /api/v1/login/test-token` - Test token
- `POST /api/v1/password-recovery/{email}` - Password recovery

### Users
- `GET /api/v1/users/` - List users (admin only)
- `POST /api/v1/users/` - Create user (admin only)
- `GET /api/v1/users/me` - Get current user
- `PATCH /api/v1/users/me` - Update current user
- `POST /api/v1/users/signup` - Register new user

### Items
- `GET /api/v1/items/` - List items
- `POST /api/v1/items/` - Create item
- `GET /api/v1/items/{item_id}` - Get item
- `PATCH /api/v1/items/{item_id}` - Update item
- `DELETE /api/v1/items/{item_id}` - Delete item

### Utils
- `GET /api/v1/utils/health-check/` - Health check

## 🛠️ Development Commands

```bash
# Format code
ruff format .

# Lint code
ruff check .

# Type checking
mypy app/

# Run all checks
ruff check . && ruff format --check . && mypy app/
```

## 🚨 Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running
- Check database credentials in `.env`
- Verify database exists: `apartment_management`

### Port Already in Use
- Change port: `fastapi run app/main.py --reload --port 8001`

### Import Errors
- Make sure virtual environment is activated
- Reinstall dependencies: `uv sync --reinstall`

## 📚 Next Steps

1. **Update Configuration**: Modify `.env` with your actual values
2. **Run Migrations**: `alembic upgrade head`
3. **Start Development**: `fastapi run app/main.py --reload`
4. **Test API**: Visit http://localhost:8000/docs
5. **Implement Features**: Add apartment management models and endpoints

## 🔄 Database Migrations

When you modify models in `app/models.py`:

```bash
# Create new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migration
alembic upgrade head

# Rollback migration
alembic downgrade -1
```
