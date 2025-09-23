#!/usr/bin/env python3
"""
Local setup script for Apartment Management Backend API
Run this script to set up the database and run initial migrations
"""

import os
import sys
from pathlib import Path

def check_prerequisites():
    """Check if all prerequisites are installed"""
    print("🔍 Checking prerequisites...")
    
    # Check Python version
    if sys.version_info < (3, 10):
        print("❌ Python 3.10+ is required")
        return False
    print(f"✅ Python {sys.version.split()[0]} is installed")
    
    # Check if .env file exists
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found. Please create it with your configuration.")
        return False
    print("✅ .env file found")
    
    return True

def setup_database():
    """Set up the database with migrations"""
    print("\n🗄️ Setting up database...")
    
    try:
        # Run Alembic migrations
        os.system("alembic upgrade head")
        print("✅ Database migrations completed")
        return True
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Apartment Management Backend API - Local Setup")
    print("=" * 50)
    
    if not check_prerequisites():
        print("\n❌ Prerequisites check failed. Please install missing components.")
        return
    
    print("\n📝 Next steps:")
    print("1. Update your .env file with correct database credentials")
    print("2. Make sure PostgreSQL is running")
    print("3. Run: alembic upgrade head")
    print("4. Run: fastapi run app/main.py --reload")
    print("\n🌐 API will be available at: http://localhost:8000")
    print("📚 API docs will be available at: http://localhost:8000/docs")

if __name__ == "__main__":
    main()
