"""
Initial Data Seeder
Creates default data for the apartment management system
"""

import sys
import logging
from pathlib import Path

# Add the project root to Python path
# When running from /app, the script is at /app/app/initial_data.py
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
from app.v1.features.households.models import Household, HouseholdCreate, HouseholdStatus  # noqa: E402
from app.v1.features.feedbacks.models import (  # noqa: E402
    FeedbackCategory, 
    FeedbackStatus
)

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
    
    # Create user object
    db_user = User(
        username=username,
        role=role,
        household_id=household_id,
        password_hash=password_hash
    )
    
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    
    logger.info(f"✅ Root admin user created: {db_user.username}")
    return db_user


def create_sample_buildings(session: Session) -> list[Building]:
    """Create sample buildings for testing"""
    logger.info("🏢 Creating sample buildings...")
    
    sample_buildings = [
        {
            "name": "Tòa A - Chung cư Trung Nguyên",
            "address": "123 Đường ABC, Quận 1, TP.HCM",
            "description": "Tòa nhà chung cư cao cấp với đầy đủ tiện ích",
            "total_floors": 20,
            "total_units_per_floor": 4,
            "is_active": True,
            "floor_plan_config": '{"floors": {"1": {"name": "Tầng 1", "units": {"101": {"type": "apartment", "area": 85.5}, "102": {"type": "apartment", "area": 75.0}, "103": {"type": "apartment", "area": 90.0}, "104": {"type": "apartment", "area": 80.0}}}}}}'
        },
        {
            "name": "Tòa B - Chung cư Trung Nguyên", 
            "address": "123 Đường ABC, Quận 1, TP.HCM",
            "description": "Tòa nhà chung cư cao cấp với đầy đủ tiện ích",
            "total_floors": 18,
            "total_units_per_floor": 6,
            "is_active": True,
            "floor_plan_config": '{"floors": {"1": {"name": "Tầng 1", "units": {"101": {"type": "apartment", "area": 95.0}, "102": {"type": "apartment", "area": 85.0}, "103": {"type": "apartment", "area": 100.0}, "104": {"type": "apartment", "area": 90.0}, "105": {"type": "apartment", "area": 88.0}, "106": {"type": "apartment", "area": 92.0}}}}}}'
        },
        {
            "name": "Tòa C - Chung cư Trung Nguyên",
            "address": "123 Đường ABC, Quận 1, TP.HCM", 
            "description": "Tòa nhà chung cư cao cấp với đầy đủ tiện ích",
            "total_floors": 15,
            "total_units_per_floor": 8,
            "is_active": True,
            "floor_plan_config": '{"floors": {"1": {"name": "Tầng 1", "units": {"101": {"type": "apartment", "area": 70.0}, "102": {"type": "apartment", "area": 75.0}, "103": {"type": "apartment", "area": 80.0}, "104": {"type": "apartment", "area": 85.0}, "105": {"type": "apartment", "area": 90.0}, "106": {"type": "apartment", "area": 95.0}, "107": {"type": "apartment", "area": 100.0}, "108": {"type": "apartment", "area": 105.0}}}}}}'
        }
    ]
    
    created_buildings = []
    
    for building_data in sample_buildings:
        # Check if building already exists
        statement = select(Building).where(Building.name == building_data["name"])
        existing_building = session.exec(statement).first()
        
        if existing_building:
            logger.info(f"✅ Building already exists: {building_data['name']}")
            created_buildings.append(existing_building)
            continue
        
        # Create building
        db_building = Building(**building_data)
        session.add(db_building)
        session.commit()
        session.refresh(db_building)
        
        logger.info(f"✅ Building created: {db_building.name}")
        created_buildings.append(db_building)
    
    return created_buildings


def create_sample_households(session: Session, buildings: list[Building]) -> list[Household]:
    """Create sample households for testing"""
    logger.info("🏠 Creating sample households...")
    logger.info(f"📊 Available buildings: {[{'id': b.building_id, 'name': b.name} for b in buildings]}")
    
    # Get building IDs as integers
    building_a_id = buildings[0].building_id if buildings else 1
    building_b_id = buildings[1].building_id if len(buildings) > 1 else 2
    logger.info(f"🏢 Using building IDs - A: {building_a_id}, B: {building_b_id}")
    
    sample_households = [
        {
            "code": "A-101",
            "building": "A",
            "unit": "01",
            "floor": 1,
            "head_name": "John Doe",
            "phone": "123-456-7890",
            "status": HouseholdStatus.ACTIVE,
            "note": "2-bedroom apartment",
            "building_id": building_a_id
        },
        {
            "code": "A-102",
            "building": "A", 
            "unit": "02",
            "floor": 1,
            "head_name": "Jane Smith",
            "phone": "098-765-4321",
            "status": HouseholdStatus.ACTIVE,
            "note": "2-bedroom apartment",
            "building_id": building_a_id
        },
        {
            "code": "B-201",
            "building": "B",
            "unit": "01", 
            "floor": 2,
            "head_name": "Vacant",
            "phone": "",
            "status": HouseholdStatus.VACANT,
            "note": "3-bedroom apartment",
            "building_id": building_b_id
        },
        {
            "code": "B-202",
            "building": "B",
            "unit": "02",
            "floor": 2,
            "head_name": "Alice Johnson",
            "phone": "111-222-3333",
            "status": HouseholdStatus.ACTIVE,
            "note": "3-bedroom apartment",
            "building_id": building_b_id
        }
    ]
    
    created_households = []
    
    for i, household_data in enumerate(sample_households):
        logger.info(f"🔄 Processing household {i+1}/{len(sample_households)}: {household_data['code']}")
        
        # Check if household already exists
        statement = select(Household).where(Household.code == household_data["code"])
        existing_household = session.exec(statement).first()
        
        if existing_household:
            logger.info(f"✅ Household {household_data['code']} already exists")
            created_households.append(existing_household)
            continue
        
        try:
            # Create household using HouseholdCreate and convert to dict to avoid relationship conflicts
            logger.info(f"📝 Creating household with data: {household_data}")
            logger.info(f"🔍 Data types: {[(k, type(v).__name__) for k, v in household_data.items()]}")
            
            household_create = HouseholdCreate(**household_data)
            logger.info(f"✅ HouseholdCreate object created successfully")
            
            household_dict = household_create.model_dump()
            logger.info(f"📋 HouseholdCreate dict: {household_dict}")
            
            # Remove any relationship fields that might cause conflicts
            household_dict.pop('building', None)  # Remove the string field to avoid conflict with relationship
            logger.info(f"🗑️ Removed 'building' field from dict")
            logger.info(f"📋 Final household dict: {household_dict}")
            
            # Create household without the conflicting 'building' field - we'll use building_id only
            logger.info(f"🏗️ Creating Household object without 'building' field...")
            db_household = Household(**household_dict)
            logger.info(f"✅ Household object created successfully")
            
            # Skip setting the building field to avoid SQLModel conflict
            # The building_id foreign key is sufficient for the relationship
            logger.info(f"ℹ️ Skipping 'building' field to avoid SQLModel conflict - using building_id: {household_data['building_id']}")
            
            logger.info(f"💾 Adding to session...")
            session.add(db_household)
            logger.info(f"✅ Added to session successfully")
            
            logger.info(f"💾 Committing to database...")
            session.commit()
            logger.info(f"✅ Committed successfully")
            
            logger.info(f"🔄 Refreshing object...")
            session.refresh(db_household)
            logger.info(f"✅ Refreshed successfully")
            
            logger.info(f"✅ Household created: {db_household.code}")
            created_households.append(db_household)
            
        except Exception as e:
            logger.error(f"❌ Error creating household {household_data['code']}: {e}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            logger.error(f"❌ Error details: {str(e)}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            raise
    
    return created_households


def create_feedback_categories(session: Session) -> list[FeedbackCategory]:
    """Create default feedback categories"""
    logger.info("📝 Creating feedback categories...")
    
    categories_data = [
        {"name": "Bảo trì", "description": "Yêu cầu bảo trì chung"},
        {"name": "Hệ thống nước", "description": "Vấn đề và sửa chữa hệ thống nước"},
        {"name": "Hệ thống điện", "description": "Vấn đề và sửa chữa điện"},
        {"name": "An ninh", "description": "Vấn đề và mối quan tâm về an ninh"},
        {"name": "Vệ sinh", "description": "Yêu cầu vệ sinh và làm sạch"},
        {"name": "Tiếng ồn", "description": "Khiếu nại về tiếng ồn"},
        {"name": "Khác", "description": "Các vấn đề khác"}
    ]
    
    created_categories = []
    
    for category_data in categories_data:
        # Check if category already exists
        statement = select(FeedbackCategory).where(FeedbackCategory.name == category_data["name"])
        existing_category = session.exec(statement).first()
        
        if existing_category:
            logger.info(f"✅ Category {category_data['name']} already exists")
            created_categories.append(existing_category)
            continue
        
        # Create category - only use name for now (description will be added after migration)
        category_create_data = {"name": category_data["name"]}
        db_category = FeedbackCategory(**category_create_data)
        session.add(db_category)
        session.commit()
        session.refresh(db_category)
        
        logger.info(f"✅ Category created: {db_category.name}")
        created_categories.append(db_category)
    
    return created_categories


def create_feedback_statuses(session: Session) -> list[FeedbackStatus]:
    """Create default feedback statuses"""
    logger.info("📊 Creating feedback statuses...")
    
    statuses_data = [
        {"name": "Open", "description": "Phản hồi mới được gửi", "color": "#FF6B6B"},
        {"name": "In Progress", "description": "Phản hồi đang được xử lý", "color": "#4ECDC4"},
        {"name": "Pending Review", "description": "Chờ quản trị viên xem xét", "color": "#45B7D1"},
        {"name": "Resolved", "description": "Phản hồi đã được giải quyết", "color": "#96CEB4"},
        {"name": "Closed", "description": "Phản hồi đã đóng", "color": "#FFEAA7"}
    ]
    
    created_statuses = []
    
    for status_data in statuses_data:
        # Check if status already exists
        statement = select(FeedbackStatus).where(FeedbackStatus.name == status_data["name"])
        existing_status = session.exec(statement).first()
        
        if existing_status:
            logger.info(f"✅ Status {status_data['name']} already exists")
            created_statuses.append(existing_status)
            continue
        
        # Create status - only use name for now (description will be added after migration)
        status_create_data = {"name": status_data["name"]}
        db_status = FeedbackStatus(**status_create_data)
        session.add(db_status)
        session.commit()
        session.refresh(db_status)
        
        logger.info(f"✅ Status created: {db_status.name}")
        created_statuses.append(db_status)
    
    return created_statuses


def create_initial_data():
    """Main function to create all initial data"""
    logger.info("🚀 Starting initial data creation...")
    
    try:
        with Session(engine) as session:
            logger.info("📊 Database session created successfully")
            
            # Create root admin user
            logger.info("👤 Creating root admin user...")
            admin_user = create_root_admin_user(session)
            logger.info(f"✅ Root admin user: {admin_user.username}")
            
            # Create sample buildings first
            logger.info("🏢 Creating sample buildings...")
            buildings = create_sample_buildings(session)
            logger.info(f"✅ Created {len(buildings)} buildings")
            
            # Create sample households with building references
            logger.info("🏠 Creating sample households...")
            households = create_sample_households(session, buildings)
            logger.info(f"✅ Created {len(households)} households")
            
            # Create feedback categories
            logger.info("📝 Creating feedback categories...")
            categories = create_feedback_categories(session)
            logger.info(f"✅ Created {len(categories)} feedback categories")
            
            # Create feedback statuses
            logger.info("📊 Creating feedback statuses...")
            statuses = create_feedback_statuses(session)
            logger.info(f"✅ Created {len(statuses)} feedback statuses")
            
            logger.info("✅ Initial data creation completed successfully!")
            logger.info(f"📊 Summary: 1 admin user, {len(buildings)} buildings, {len(households)} households, {len(categories)} categories, {len(statuses)} statuses")
            
            return {
                "admin_user": admin_user,
                "buildings": buildings,
                "households": households,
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
