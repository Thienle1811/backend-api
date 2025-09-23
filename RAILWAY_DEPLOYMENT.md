# 🚂 Railway Deployment Guide

## 📋 **Overview**

This guide helps you deploy the Apartment Management API to Railway using configuration-as-code.

## 🚀 **Quick Start**

### **1. Install Railway CLI**
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login to Railway
railway login
```

### **2. Initialize Railway Project**
```bash
# Initialize Railway project
railway init

# Link to existing project (if you have one)
railway link [project-id]
```

### **3. Deploy**
```bash
# Deploy to Railway
railway up

# Or deploy specific environment
railway up --environment production
```

## ⚙️ **Configuration Details**

### **Railway Configuration Files**

You can use either format:

#### **Option 1: railway.json (Recommended)**
```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT"
  }
}
```

#### **Option 2: railway.toml**
```toml
[build]
builder = "NIXPACKS"

[deploy]
startCommand = "uvicorn app.main:app --host 0.0.0.0 --port $PORT"
```

### **Configuration Details**

- **Builder**: NIXPACKS (automatic Python detection)
- **Dependencies**: `requirements.txt` (traditional pip approach)
- **Python Version**: `runtime.txt` specifies Python 3.12.7
- **Start Command**: Uvicorn server with proper host/port
- **Health Check**: `/api/v1/utils/health-check/` (optional)
- **Services**: PostgreSQL database (optional)

**Note**: Using `requirements.txt` avoids Python 3.13 compatibility issues with httptools.

### **Environment Variables**

Set these in Railway dashboard or via CLI:

```bash
# Required
railway variables set SECRET_KEY="your-super-secret-key-here"
railway variables set FIRST_SUPERUSER="admin@yourdomain.com"
railway variables set FIRST_SUPERUSER_PASSWORD="secure-admin-password"

# Optional
railway variables set FRONTEND_HOST="https://your-frontend.vercel.app"
railway variables set CORS_ORIGINS="https://your-frontend.vercel.app,http://localhost:3000"
railway variables set SENTRY_DSN="your-sentry-dsn"
```

## 🗄️ **Database Setup**

### **Automatic Database Creation**
Railway automatically creates a PostgreSQL database and sets:
- `DATABASE_URL`
- `DATABASE_USER`
- `DATABASE_PASSWORD`
- `DATABASE_NAME`

### **Run Migrations**
```bash
# Connect to Railway environment
railway shell

# Run database migrations
uv run alembic upgrade head

# Create initial data (optional)
uv run python -c "from app.initial_data import create_initial_data; create_initial_data()"
```

## 🔧 **Advanced Configuration**

### **Custom Domains**
```bash
# Add custom domain
railway domain add your-api.yourdomain.com
```

### **Environment-Specific Deployments**
```bash
# Deploy to staging
railway up --environment staging

# Deploy to production
railway up --environment production
```

### **Scaling**
```bash
# Scale horizontally
railway scale --replicas 3

# Scale vertically
railway scale --memory 1GB --cpu 1
```

## 📊 **Monitoring & Logs**

### **View Logs**
```bash
# Real-time logs
railway logs

# Logs with follow
railway logs --follow
```

### **Health Monitoring**
- **Health Check**: `GET /api/v1/utils/health-check/`
- **Metrics**: Available in Railway dashboard
- **Alerts**: Configure in Railway dashboard

## 🔐 **Security Best Practices**

### **Environment Variables**
- ✅ Use Railway's secret management
- ✅ Never commit secrets to code
- ✅ Use different secrets per environment

### **Database Security**
- ✅ Railway handles database encryption
- ✅ Use connection pooling
- ✅ Regular backups (automatic with Railway)

### **API Security**
- ✅ HTTPS enforced by Railway
- ✅ CORS properly configured
- ✅ JWT tokens for authentication

## 🚨 **Troubleshooting**

### **Common Issues**

#### **1. Build Failures**
```bash
# Check build logs
railway logs --build

# Common fixes:
# - Ensure pyproject.toml has correct dependencies
# - Check Python version compatibility
# - Verify uv.lock is up to date
```

#### **1.1. Cache Mount Format Error**
If you see: `Cache mounts MUST be in the format --mount=type=cache,id=<cache-id>`

**Solution**: Remove explicit `buildCommand` from `railway.toml`:
```toml
[build]
builder = "RAILPACK"
# Remove this line: buildCommand = "uv sync --frozen"
```

Railway's RAILPACK builder automatically handles uv installation and dependency management.

#### **2. Database Connection Issues**
```bash
# Check database variables
railway variables

# Test database connection
railway shell
uv run python -c "from app.core.db import engine; print('DB connected!')"
```

#### **3. Health Check Failures**
```bash
# Check if app is running
railway logs

# Test health endpoint
curl https://your-app.railway.app/api/v1/utils/health-check/
```

### **Debug Commands**
```bash
# Connect to Railway shell
railway shell

# Run Python commands
uv run python -c "from app.main import app; print('App loaded!')"

# Check database
uv run alembic current
uv run alembic history
```

## 📈 **Performance Optimization**

### **Production Settings**
```bash
# Set production environment
railway variables set ENVIRONMENT=production

# Optimize for production
railway variables set LOG_LEVEL=WARNING
railway variables set WORKERS=4
```

### **Caching**
- Redis service included for caching
- Configure Redis connection in your app
- Use for session storage and API caching

## 🔄 **CI/CD Integration**

### **GitHub Actions**
```yaml
name: Deploy to Railway
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      - run: pip install railway
      - run: railway up --token ${{ secrets.RAILWAY_TOKEN }}
```

## 📚 **Additional Resources**

- [Railway Documentation](https://docs.railway.app/)
- [Railway CLI Reference](https://docs.railway.app/reference/cli)
- [Python on Railway](https://docs.railway.app/guides/python)
- [PostgreSQL on Railway](https://docs.railway.app/guides/postgresql)

## 🎯 **Next Steps**

1. **Deploy**: `railway up`
2. **Set Variables**: Configure environment variables
3. **Run Migrations**: Set up database schema
4. **Test**: Verify API endpoints work
5. **Monitor**: Set up logging and alerts
6. **Scale**: Configure for production load

Your Apartment Management API is now ready for Railway deployment! 🚂✨
