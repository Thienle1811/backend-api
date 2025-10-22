#!/usr/bin/env python3
"""
Debug script to check user data and help troubleshoot 403 errors
"""

import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlmodel import Session, select
from app.core.database import engine
from app.v1.features.auth.models import User, UserRole

def check_user_data():
    """Check user data in the database"""
    print("🔍 Checking user data in database...")
    
    with Session(engine) as session:
        # Get all users
        users = session.exec(select(User)).all()
        
        print(f"📊 Total users found: {len(users)}")
        print("\n" + "="*80)
        
        for user in users:
            print(f"👤 User: {user.username}")
            print(f"   ID: {user.user_id}")
            print(f"   Role: {user.role}")
            print(f"   Building ID: {user.building_id}")
            print(f"   Household ID: {user.household_id}")
            print(f"   Created: {user.created_at}")
            print(f"   Updated: {user.updated_at}")
            print("-" * 40)
        
        # Check specific test user
        test_user = session.exec(select(User).where(User.username == "cudan0101@hongloan5c.vn")).first()
        if test_user:
            print(f"\n🎯 Test User Details:")
            print(f"   Username: {test_user.username}")
            print(f"   User ID: {test_user.user_id}")
            print(f"   Role: {test_user.role}")
            print(f"   Building ID: {test_user.building_id}")
            print(f"   Household ID: {test_user.household_id}")
            print(f"   Is Resident: {test_user.role == UserRole.RESIDENT}")
            print(f"   Has Building ID: {test_user.building_id is not None}")
            print(f"   Has Household ID: {test_user.household_id is not None}")
        else:
            print("\n❌ Test user 'cudan0101@hongloan5c.vn' not found!")

if __name__ == "__main__":
    check_user_data()
