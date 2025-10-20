"""
Initial Data Seeder
Creates default data for the apartment management system
"""

import sys
import logging
from datetime import datetime, timezone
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
from app.v1.features.feedbacks.models import FeedbackCategory, FeedbackStatus, Feedback  # noqa: E402
from app.v1.features.notices.models import Notice, NotificationTarget  # noqa: E402
from app.core.models import PriorityLevel  # noqa: E402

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
    """Create the Khu Dân Cư Hồng Loan 5C building with ID = 1"""
    logger.info("🏢 Creating building...")
    
    # Check if building with ID 1 already exists
    existing_building = session.get(Building, 1)
    
    if existing_building:
        logger.info(f"✅ Building already exists: {existing_building.name} (ID: {existing_building.building_id})")
        return existing_building
    
    # Create building with explicit ID = 1
    building = Building(
        building_id=1,  # Force Building ID = 1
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
    
    logger.info(f"✅ Building created: {building.name} (ID: {building.building_id})")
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
    
    return created_users


def create_feedback_categories(session: Session) -> list[FeedbackCategory]:
    """Create feedback categories"""
    logger.info("📂 Creating feedback categories...")
    
    categories_data = [
        "Bảo trì - Sửa chữa",
        "An ninh",
        "Vệ sinh",
        "Điện nước",
        "Internet - WiFi",
        "Thang máy",
        "Bãi đỗ xe",
        "Tiếng ồn",
        "Khác"
    ]
    
    created_categories = []
    
    for name in categories_data:
        # Check if category already exists
        statement = select(FeedbackCategory).where(FeedbackCategory.name == name)
        existing = session.exec(statement).first()
        
        if existing:
            created_categories.append(existing)
            continue
        
        category = FeedbackCategory(name=name)
        session.add(category)
        session.commit()
        session.refresh(category)
        created_categories.append(category)
    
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
            created_statuses.append(existing)
            continue
        
        status = FeedbackStatus(name=name)
        session.add(status)
        session.commit()
        session.refresh(status)
        created_statuses.append(status)
    
    return created_statuses


def create_sample_feedbacks(session: Session, households: list[Household], categories: list[FeedbackCategory], statuses: list[FeedbackStatus], building_id: int, users: list[User]) -> list[Feedback]:
    """Create sample feedbacks with Vietnamese content"""
    logger.info("📝 Creating sample feedbacks...")
    
    # Sample feedback data (Vietnamese content)
    feedbacks_data = [
        {
            "title": "Thang máy bị hỏng",
            "content": "Thang máy ở tầng 1 không hoạt động từ sáng nay. Cần sửa chữa gấp để cư dân có thể di chuyển.",
            "priority": PriorityLevel.HIGH,
            "category": "Thang máy",
            "status": "Đã tiếp nhận",
            "household_code": "HL5C-01-01"
        },
        {
            "title": "Cửa ra vào bị hỏng khóa",
            "content": "Cửa chính của tòa nhà bị hỏng khóa, không thể đóng mở bình thường. Có thể gây mất an ninh.",
            "priority": PriorityLevel.HIGH,
            "category": "An ninh",
            "status": "Đang xử lý",
            "household_code": "HL5C-02-05"
        },
        {
            "title": "Hành lang bẩn",
            "content": "Hành lang tầng 3 có nhiều rác và bụi bẩn. Cần vệ sinh thường xuyên hơn.",
            "priority": PriorityLevel.MEDIUM,
            "category": "Vệ sinh",
            "status": "Đã hoàn thành",
            "household_code": "HL5C-03-10"
        },
        {
            "title": "Đèn hành lang không sáng",
            "content": "Nhiều đèn hành lang ở tầng 5 bị hỏng, gây khó khăn khi đi lại vào buổi tối.",
            "priority": PriorityLevel.MEDIUM,
            "category": "Bảo trì - Sửa chữa",
            "status": "Đã tiếp nhận",
            "household_code": "HL5C-04-15"
        },
        {
            "title": "Thùng rác đầy",
            "content": "Thùng rác ở sảnh chính đã đầy và có mùi hôi. Cần thu gom rác thường xuyên hơn.",
            "priority": PriorityLevel.LOW,
            "category": "Vệ sinh",
            "status": "Đang xử lý",
            "household_code": "HL5C-05-02"
        },
        {
            "title": "Mất nước",
            "content": "Căn hộ không có nước từ sáng nay. Có thể do đường ống nước bị hỏng.",
            "priority": PriorityLevel.HIGH,
            "category": "Điện nước",
            "status": "Đang xử lý",
            "household_code": "HL5C-06-08"
        },
        {
            "title": "WiFi chậm",
            "content": "Tốc độ internet rất chậm, không thể làm việc online. Cần kiểm tra hệ thống WiFi.",
            "priority": PriorityLevel.MEDIUM,
            "category": "Internet - WiFi",
            "status": "Đã tiếp nhận",
            "household_code": "HL5C-07-12"
        },
        {
            "title": "Xe máy bị trộm",
            "content": "Xe máy của tôi bị mất trong bãi đỗ xe tầng hầm. Cần tăng cường an ninh.",
            "priority": PriorityLevel.HIGH,
            "category": "An ninh",
            "status": "Đã tiếp nhận",
            "household_code": "HL5C-08-18"
        },
        {
            "title": "Tiếng ồn từ căn hộ trên",
            "content": "Căn hộ tầng trên có tiếng ồn lớn vào ban đêm, ảnh hưởng đến giấc ngủ.",
            "priority": PriorityLevel.MEDIUM,
            "category": "Tiếng ồn",
            "status": "Đang xử lý",
            "household_code": "HL5C-09-06"
        },
        {
            "title": "Bãi đỗ xe bị chiếm dụng",
            "content": "Có xe lạ đỗ ở vị trí của tôi trong bãi đỗ xe. Cần quản lý chặt chẽ hơn.",
            "priority": PriorityLevel.MEDIUM,
            "category": "Bãi đỗ xe",
            "status": "Đã hoàn thành",
            "household_code": "HL5C-10-20"
        },
        {
            "title": "Thang máy có mùi hôi",
            "content": "Thang máy có mùi hôi khó chịu, có thể do hệ thống thông gió bị hỏng.",
            "priority": PriorityLevel.LOW,
            "category": "Thang máy",
            "status": "Đã tiếp nhận",
            "household_code": "HL5C-01-01"
        },
        {
            "title": "Mất điện",
            "content": "Căn hộ bị mất điện từ chiều nay. Cần kiểm tra hệ thống điện.",
            "priority": PriorityLevel.HIGH,
            "category": "Điện nước",
            "status": "Đang xử lý",
            "household_code": "HL5C-02-05"
        },
        {
            "title": "Cửa sổ bị hỏng",
            "content": "Cửa sổ phòng khách bị hỏng khóa, không thể đóng được. Cần sửa chữa.",
            "priority": PriorityLevel.MEDIUM,
            "category": "Bảo trì - Sửa chữa",
            "status": "Đã tiếp nhận",
            "household_code": "HL5C-03-10"
        },
        {
            "title": "Nước rò rỉ từ trần",
            "content": "Có nước rò rỉ từ trần nhà, có thể do căn hộ trên bị rò nước.",
            "priority": PriorityLevel.HIGH,
            "category": "Điện nước",
            "status": "Đang xử lý",
            "household_code": "HL5C-04-15"
        },
        {
            "title": "WiFi không kết nối được",
            "content": "Không thể kết nối WiFi từ sáng nay. Cần kiểm tra router.",
            "priority": PriorityLevel.MEDIUM,
            "category": "Internet - WiFi",
            "status": "Đã hoàn thành",
            "household_code": "HL5C-05-02"
        }
    ]
    
    created_feedbacks = []
    
    for data in feedbacks_data:
        # Find household by code
        household = next((h for h in households if h.code == data['household_code']), None)
        if not household:
            logger.warning(f"⚠️ Household {data['household_code']} not found, skipping feedback")
            continue
        
        # Find category by name
        category = next((c for c in categories if c.name == data['category']), None)
        if not category:
            logger.warning(f"⚠️ Category {data['category']} not found, skipping feedback")
            continue
        
        # Find status by name
        status = next((s for s in statuses if s.name == data['status']), None)
        if not status:
            logger.warning(f"⚠️ Status {data['status']} not found, skipping feedback")
            continue
        
        # Find user by household
        user = next((u for u in users if u.household_id == household.household_id), None)
        if not user:
            logger.warning(f"⚠️ User for household {data['household_code']} not found, skipping feedback")
            continue
        
        # Check if feedback already exists
        statement = select(Feedback).where(
            Feedback.title == data['title'],
            Feedback.household_id == household.household_id
        )
        existing = session.exec(statement).first()
        
        if existing:
            created_feedbacks.append(existing)
            continue
        
        feedback = Feedback(
            title=data['title'],
            content=data['content'],
            priority=data['priority'],
            household_id=household.household_id,
            building_id=building_id,
            category_id=category.category_id,
            status_id=status.status_id,
            created_by_user_id=user.user_id
        )
        
        session.add(feedback)
        session.commit()
        session.refresh(feedback)
        created_feedbacks.append(feedback)
    
    return created_feedbacks


def create_sample_notices(session: Session, admin_user: User, households: list[Household], building_id: int) -> list[Notice]:
    """Create sample notices with Vietnamese content"""
    logger.info("📢 Creating sample notices...")
    
    # Sample notices data (Vietnamese content)
    notices_data = [
        {
            "title": "Thông báo bảo trì thang máy",
            "content": "Kính gửi quý cư dân,\n\nChúng tôi thông báo sẽ tiến hành bảo trì thang máy từ ngày 15/01/2024 đến ngày 17/01/2024. Trong thời gian này, thang máy có thể tạm ngưng hoạt động.\n\nMong quý cư dân thông cảm và sử dụng cầu thang bộ trong thời gian bảo trì.\n\nTrân trọng,\nBan quản lý tòa nhà"
        },
        {
            "title": "Thông báo về an ninh",
            "content": "Kính gửi quý cư dân,\n\nĐể đảm bảo an ninh cho toàn bộ tòa nhà, chúng tôi khuyến cáo:\n\n1. Luôn khóa cửa khi ra khỏi căn hộ\n2. Không cho người lạ vào tòa nhà\n3. Báo cáo ngay các hành vi đáng ngờ\n\nMọi thông tin liên hệ: 0901234567\n\nTrân trọng,\nBan quản lý tòa nhà"
        },
        {
            "title": "Thông báo thu phí dịch vụ",
            "content": "Kính gửi quý cư dân,\n\nThông báo thu phí dịch vụ tháng 01/2024:\n\n- Phí quản lý: 50,000 VNĐ/tháng\n- Phí vệ sinh: 30,000 VNĐ/tháng\n- Phí bảo trì: 20,000 VNĐ/tháng\n\nThời gian thu phí: Từ ngày 01/01/2024 đến 15/01/2024\nĐịa điểm: Văn phòng quản lý tầng 1\n\nTrân trọng,\nBan quản lý tòa nhà"
        },
        {
            "title": "Thông báo cắt điện",
            "content": "Kính gửi quý cư dân,\n\nThông báo cắt điện để bảo trì hệ thống điện:\n\n- Thời gian: 08:00 - 12:00 ngày 20/01/2024\n- Phạm vi: Toàn bộ tòa nhà\n\nMong quý cư dân chuẩn bị trước và thông cảm về sự bất tiện này.\n\nTrân trọng,\nBan quản lý tòa nhà"
        },
        {
            "title": "Thông báo về dịch vụ internet",
            "content": "Kính gửi quý cư dân,\n\nChúng tôi thông báo về việc nâng cấp hệ thống internet:\n\n- Tốc độ internet sẽ được tăng lên 100Mbps\n- Giá cước không thay đổi\n- Thời gian áp dụng: Từ ngày 25/01/2024\n\nMọi thắc mắc xin liên hệ: 0912345678\n\nTrân trọng,\nBan quản lý tòa nhà"
        }
    ]
    
    created_notices = []
    
    for data in notices_data:
        # Check if notice already exists
        statement = select(Notice).where(Notice.title == data['title'])
        existing = session.exec(statement).first()
        
        if existing:
            created_notices.append(existing)
            continue
        
        notice = Notice(
            title=data['title'],
            content=data['content'],
            created_by_user_id=admin_user.user_id
        )
        
        session.add(notice)
        session.commit()
        session.refresh(notice)
        created_notices.append(notice)
        
        # Create notification targets for all households
        for household in households:
            # Check if notification target already exists
            target_statement = select(NotificationTarget).where(
                NotificationTarget.notice_id == notice.notice_id,
                NotificationTarget.household_id == household.household_id
            )
            existing_target = session.exec(target_statement).first()
            
            if existing_target:
                continue
            
            notification_target = NotificationTarget(
                notice_id=notice.notice_id,
                household_id=household.household_id,
                building_id=building_id,
                delivered_at=datetime.now(timezone.utc)
            )
            
            session.add(notification_target)
        
        session.commit()
    
    return created_notices


def create_initial_data():
    """Main function to create all initial data"""
    logger.info("🚀 Starting initial data creation...")
    
    try:
        # Create all tables first
        logger.info("📊 Creating database tables...")
        from sqlmodel import SQLModel
        SQLModel.metadata.create_all(engine)
        logger.info("✅ Database tables created successfully")
        
        with Session(engine) as session:
            # 1. Create root admin user
            admin_user = create_root_admin_user(session)
            
            # 2. Create building
            building = create_building(session)
            
            # 3. Create feedback categories
            categories = create_feedback_categories(session)
            
            # 4. Create feedback statuses
            statuses = create_feedback_statuses(session)
            
            # 5. Create sample households
            households = create_sample_households(session, building.building_id)
            
            # 6. Create sample users
            users = create_sample_users(session, households, building.building_id)
            
            # 7. Create sample feedbacks
            feedbacks = create_sample_feedbacks(session, households, categories, statuses, building.building_id, users)
            
            # 8. Create sample notices
            notices = create_sample_notices(session, admin_user, households, building.building_id)
            
            logger.info("✅ Initial data creation completed successfully!")
            logger.info("📊 Summary:")
            logger.info(f"   - Building: {building.name} (ID: {building.building_id})")
            logger.info(f"   - {len(households)} households")
            logger.info(f"   - {len(users)} resident users")
            logger.info(f"   - {len(feedbacks)} sample feedbacks")
            logger.info(f"   - {len(notices)} sample notices")
            
            return {
                "admin_user": admin_user,
                "building": building,
                "households": households,
                "users": users,
                "categories": categories,
                "statuses": statuses,
                "feedbacks": feedbacks,
                "notices": notices
            }
            
    except Exception as e:
        logger.error(f"❌ Initial data creation failed: {e}")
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
