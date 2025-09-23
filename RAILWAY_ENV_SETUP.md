# 🚂 Railway Environment Variables Setup

## ✅ **Deployment Status**
Your app is successfully deployed! The error you're seeing is just missing environment variables.

## 🔧 **Required Environment Variables**

Set these in your Railway dashboard:

### **1. Go to Railway Dashboard**
- Visit your project: https://railway.app/project/[your-project-id]
- Click on your service
- Go to "Variables" tab

### **2. Add These Variables (Optional - Defaults Provided)**

```bash
# Project Configuration (has default: "Apartment Management API")
PROJECT_NAME=Apartment Management API
ENVIRONMENT=production

# Database Configuration (Railway provides these automatically)
POSTGRES_SERVER=${{Postgres.POSTGRES_HOST}}
POSTGRES_PORT=5432
POSTGRES_USER=${{Postgres.POSTGRES_USER}}
POSTGRES_PASSWORD=${{Postgres.POSTGRES_PASSWORD}}
POSTGRES_DB=${{Postgres.POSTGRES_DB}}

# Admin Account (has defaults: admin@example.com / changethis)
FIRST_SUPERUSER=admin@yourdomain.com
FIRST_SUPERUSER_PASSWORD=your-secure-password-here

# Optional
FRONTEND_HOST=https://your-frontend.vercel.app
CORS_ORIGINS=https://your-frontend.vercel.app,http://localhost:3000
LOG_LEVEL=INFO
```

**Note**: The app now has default values for all required fields, so it will start even without environment variables!

### **3. Railway CLI Method (Alternative)**

```bash
# Set variables via CLI
railway variables set PROJECT_NAME="Apartment Management API"
railway variables set ENVIRONMENT="production"
railway variables set FIRST_SUPERUSER="admin@yourdomain.com"
railway variables set FIRST_SUPERUSER_PASSWORD="your-secure-password"

# Database variables (Railway auto-provides these)
railway variables set POSTGRES_SERVER="${{Postgres.POSTGRES_HOST}}"
railway variables set POSTGRES_USER="${{Postgres.POSTGRES_USER}}"
railway variables set POSTGRES_PASSWORD="${{Postgres.POSTGRES_PASSWORD}}"
railway variables set POSTGRES_DB="${{Postgres.POSTGRES_DB}}"
```

## 🗄️ **Database Setup**

### **1. Add PostgreSQL Service**
- In Railway dashboard, click "New Service"
- Select "Database" → "PostgreSQL"
- Railway will automatically provide database connection variables

### **2. Run Database Migrations**
```bash
# Connect to Railway environment
railway shell

# Run migrations
alembic upgrade head
```

## 🚀 **After Setting Variables**

1. **Redeploy**: Railway will automatically redeploy when you add variables
2. **Check Logs**: Monitor the deployment logs
3. **Test API**: Visit `https://your-app.railway.app/docs`

## 🔍 **Troubleshooting**

### **If Still Getting Errors**:
1. Check all required variables are set
2. Verify database service is running
3. Check Railway logs for specific errors

### **Common Issues**:
- **Missing SECRET_KEY**: Add `SECRET_KEY=your-secret-key-here`
- **Database Connection**: Ensure PostgreSQL service is running
- **CORS Issues**: Set `CORS_ORIGINS` properly

## 📊 **Success Indicators**

✅ **Build Successful**: Dependencies installed without errors  
✅ **App Starting**: Uvicorn server starting  
✅ **Environment Loaded**: No more validation errors  
✅ **Database Connected**: Migrations run successfully  
✅ **API Accessible**: `/docs` endpoint works  

Your deployment is working perfectly! Just need to configure the environment variables. 🎯
