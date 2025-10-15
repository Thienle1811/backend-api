"""
Initial Data Seeder
Creates default data for the apartment management system
"""

import sys
import logging
from pathlib import Path

# Add the project root to Python path
# When running from /app, the script is at /app/app/initial_data_simple.py
# So we need to go up one level to get to the project root
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import after path manipulation (required for script to work)
from sqlmodel import Session, select  # noqa: E402
from app.core.database import engine  # noqa: E402
from app.core.models import UserRole  # noqa: E402
from app.core.security import get_password_hash  # noqa: E402
from app.v1.features.auth.models import User  # noqa: E402

# Set up logging
logger = logging.getLogger(__name__)


def create_root_admin_user(session: Session) -> User:
    """Create the root admin user"""
    logger.info("🔐 Creating root admin user...")
    
    # Check if admin user already exists
    statement = select(User).where(User.username == "nhattan2409cantho@gmail.com")
    existing_user = session.exec(statement).first()
    
    if existing_user:
        logger.info("✅ Root admin user already exists")
        return existing_user
    
    # Create root admin user
    username = "nhattan2409cantho@gmail.com"
    password = "Abc@12345"
    role = UserRole.ADMIN
    household_id = None  # Admin doesn't belong to a household
    
    # Hash the password
    password_hash = get_password_hash(password)
    
    # Create user
    db_user = User(
        username=username,
        password_hash=password_hash,
        role=role,
        household_id=household_id
    )
    
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    
    logger.info(f"✅ Root admin user created: {db_user.username}")
    return db_user


def create_initial_data():
    """Main function to create all initial data"""
    logger.info("🚀 Starting initial data creation...")
    
    try:
        with Session(engine) as session:
            logger.info("📊 Database session created successfully")
            
            # Create root admin user only
            logger.info("👤 Creating root admin user...")
            admin_user = create_root_admin_user(session)
            logger.info(f"✅ Root admin user: {admin_user.username}")
            
            logger.info("✅ Initial data creation completed successfully!")
            logger.info(f"📊 Summary: 1 admin user created")
            
            return {
                "admin_user": admin_user
            }
            
    except Exception as e:
        logger.error(f"❌ Initial data creation failed: {e}")
        logger.error(f"❌ Error type: {type(e).__name__}")
        logger.error(f"❌ Error details: {str(e)}")
        import traceback
        logger.error(f"❌ Full traceback: {traceback.format_exc()}")
        raise


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run initial data creation
    create_initial_data()
