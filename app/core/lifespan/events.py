"""
Application Lifecycle Events
"""
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from sqlalchemy import text

from app.core.database import engine
from app.core.models import SQLModel

# Set up logging
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager
    Handles startup and shutdown events
    """
    # Startup
    logger.info("🚀 Starting Apartment Management API...")
    print("🚀 Starting Apartment Management API...")
    
    # Test database connection first
    try:
        logger.info("🔍 Testing database connection...")
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            logger.info("✅ Database connection test successful")
    except Exception as e:
        logger.error(f"❌ Database connection test failed: {e}")
        print(f"❌ Database connection test failed: {e}")
        print("Please ensure PostgreSQL is running and the database exists")
        raise
    
    # Create database tables
    try:
        logger.info("📋 Creating database tables...")
        SQLModel.metadata.create_all(engine)
        logger.info("✅ Database tables created/verified")
        print("✅ Database tables created/verified")
    except Exception as e:
        logger.error(f"❌ Database table creation failed: {e}")
        print(f"❌ Database table creation failed: {e}")
        print("Please ensure PostgreSQL is running and the database exists")
        raise
    
    # Add any other startup tasks here
    # e.g., initialize caches, load configuration, etc.
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Apartment Management API...")
    print("🛑 Shutting down Apartment Management API...")
    
    # Add any cleanup tasks here
    # e.g., close connections, save state, etc.
    
    logger.info("✅ Shutdown complete")
    print("✅ Shutdown complete")
