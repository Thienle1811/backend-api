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
from app.v1.features.buildings.models import Building  # noqa: E402
from app.v1.features.households.models import Household  # noqa: E402
from app.v1.features.feedbacks.models import FeedbackCategory, FeedbackStatus  # noqa: E402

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
        household_id=household_id,
        building_id=None  # Admins don't belong to buildings
    )
    
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    
    logger.info(f"✅ Root admin user created: {db_user.username}")
    return db_user


def create_building(session: Session) -> Building:
    """Create the Khu Dân Cư Hồng Loan 5C building"""
    logger.info("🏢 Creating building...")
    
    # Check if building already exists
    statement = select(Building).where(Building.name == "Khu Dân Cư Hồng Loan 5C")
    existing_building = session.exec(statement).first()
    
    if existing_building:
        logger.info("✅ Building already exists")
        return existing_building
    
    building = Building(
        name="Khu Dân Cư Hồng Loan 5C",
        address="Đường Nguyễn Văn Linh, Phường Hưng Lợi, Quận Ninh Kiều, Cần Thơ",
        description="Khu dân cư hiện đại với đầy đủ tiện ích",
        total_floors=10,
        total_units_per_floor=20,
        is_active=True
    )
    
    session.add(building)
    session.commit()
    session.refresh(building)
    
    logger.info(f"✅ Building created: {building.name}")
    return building


def create_sample_households(session: Session, building_id: int) -> list[Household]:
    """Create 10 sample households"""
    logger.info("🏠 Creating sample households...")
    
    # Sample household data (Vietnamese names)
    households_data = [
        {"floor": 1, "unit": "01", "head": "Nguyễn Văn An", "phone": "0901234567", "cccd": "079123456789"},
        {"floor": 2, "unit": "05", "head": "Trần Thị Bình", "phone": "0912345678", "cccd": "079234567890"},
        {"floor": 3, "unit": "10", "head": "Lê Văn Cường", "phone": "0923456789", "cccd": "079345678901"},
        {"floor": 4, "unit": "15", "head": "Phạm Thị Dung", "phone": "0934567890", "cccd": "079456789012"},
        {"floor": 5, "unit": "02", "head": "Hoàng Văn Em", "phone": "0945678901", "cccd": "079567890123"},
        {"floor": 6, "unit": "08", "head": "Võ Thị Hoa", "phone": "0956789012", "cccd": "079678901234"},
        {"floor": 7, "unit": "12", "head": "Đặng Văn Giang", "phone": "0967890123", "cccd": "079789012345"},
        {"floor": 8, "unit": "18", "head": "Bùi Thị Hương", "phone": "0978901234", "cccd": "079890123456"},
        {"floor": 9, "unit": "06", "head": "Phan Văn Khoa", "phone": "0989012345", "cccd": "079901234567"},
        {"floor": 10, "unit": "20", "head": "Lý Thị Lan", "phone": "0990123456", "cccd": "079012345678"}
    ]
    
    created_households = []
    
    for data in households_data:
        code = f"HL5C-{data['floor']:02d}-{data['unit']}"
        
        # Check if household already exists
        statement = select(Household).where(Household.code == code)
        existing = session.exec(statement).first()
        
        if existing:
            logger.info(f"✅ Household {code} already exists")
            created_households.append(existing)
            continue
        
        household = Household(
            code=code,
            building="Khu Dân Cư Hồng Loan 5C",
            floor=data['floor'],
            unit=data['unit'],
            head_name=data['head'],
            phone=data['phone'],
            cccd=data['cccd'],
            status="active",
            building_id=building_id
        )
        
        session.add(household)
        session.commit()
        session.refresh(household)
        created_households.append(household)
        logger.info(f"✅ Household created: {code} - {data['head']}")
    
    return created_households


def create_sample_users(session: Session, households: list[Household], building_id: int) -> list[User]:
    """Create sample resident users for each household"""
    logger.info("👥 Creating sample users...")
    
    created_users = []
    password_hash = get_password_hash("Password@123")
    
    for household in households:
        # Extract floor and unit from household code (HL5C-01-01)
        parts = household.code.split('-')
        floor = parts[1]
        unit = parts[2]
        
        username = f"cudan{floor}{unit}@hongloan5c.vn"
        
        # Check if user already exists
        statement = select(User).where(User.username == username)
        existing = session.exec(statement).first()
        
        if existing:
            logger.info(f"✅ User {username} already exists")
            created_users.append(existing)
            continue
        
        user = User(
            username=username,
            password_hash=password_hash,
            role=UserRole.RESIDENT,
            household_id=household.household_id,
            building_id=building_id
        )
        
        session.add(user)
        session.commit()
        session.refresh(user)
        created_users.append(user)
        logger.info(f"✅ User created: {username} for {household.code}")
    
    return created_users


def create_feedback_categories(session: Session) -> list[FeedbackCategory]:
    """Create feedback categories"""
    logger.info("📂 Creating feedback categories...")
    
    categories_data = [
        "Bảo trì - Sửa chữa",
        "An ninh",
        "Vệ sinh"
    ]
    
    created_categories = []
    
    for name in categories_data:
        # Check if category already exists
        statement = select(FeedbackCategory).where(FeedbackCategory.name == name)
        existing = session.exec(statement).first()
        
        if existing:
            logger.info(f"✅ Category '{name}' already exists")
            created_categories.append(existing)
            continue
        
        category = FeedbackCategory(name=name)
        session.add(category)
        session.commit()
        session.refresh(category)
        created_categories.append(category)
        logger.info(f"✅ Category created: {name}")
    
    return created_categories


def create_feedback_statuses(session: Session) -> list[FeedbackStatus]:
    """Create feedback statuses"""
    logger.info("📊 Creating feedback statuses...")
    
    statuses_data = [
        "Đã tiếp nhận",
        "Đang xử lý",
        "Đã hoàn thành",
        "Đã đóng"
    ]
    
    created_statuses = []
    
    for name in statuses_data:
        # Check if status already exists
        statement = select(FeedbackStatus).where(FeedbackStatus.name == name)
        existing = session.exec(statement).first()
        
        if existing:
            logger.info(f"✅ Status '{name}' already exists")
            created_statuses.append(existing)
            continue
        
        status = FeedbackStatus(name=name)
        session.add(status)
        session.commit()
        session.refresh(status)
        created_statuses.append(status)
        logger.info(f"✅ Status created: {name}")
    
    return created_statuses


def create_initial_data():
    """Main function to create all initial data"""
    logger.info("🚀 Starting initial data creation...")
    
    try:
        with Session(engine) as session:
            logger.info("📊 Database session created successfully")
            
            # 1. Create root admin user
            logger.info("👤 Creating root admin user...")
            admin_user = create_root_admin_user(session)
            
            # 2. Create building
            logger.info("🏢 Creating building...")
            building = create_building(session)
            
            # 3. Create feedback categories
            logger.info("📂 Creating feedback categories...")
            categories = create_feedback_categories(session)
            
            # 4. Create feedback statuses
            logger.info("📊 Creating feedback statuses...")
            statuses = create_feedback_statuses(session)
            
            # 5. Create sample households
            logger.info("🏠 Creating sample households...")
            households = create_sample_households(session, building.building_id)
            
            # 6. Create sample users
            logger.info("👥 Creating sample users...")
            users = create_sample_users(session, households, building.building_id)
            
            logger.info("✅ Initial data creation completed successfully!")
            logger.info("📊 Summary:")
            logger.info("   - 1 admin user")
            logger.info(f"   - 1 building: {building.name}")
            logger.info(f"   - {len(households)} households")
            logger.info(f"   - {len(users)} resident users")
            logger.info(f"   - {len(categories)} feedback categories")
            logger.info(f"   - {len(statuses)} feedback statuses")
            
            return {
                "admin_user": admin_user,
                "building": building,
                "households": households,
                "users": users,
                "categories": categories,
                "statuses": statuses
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
