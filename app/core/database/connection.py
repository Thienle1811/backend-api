import logging
from sqlmodel import Session, create_engine, select

from app.core.config import settings
from app.v1.features.auth.models import User, UserCreate

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import all models for SQLModel metadata registration
from app.v1.features.auth.models import User
from app.v1.features.households.models import Household
from app.v1.features.buildings.models import Building
from app.v1.features.feedbacks.models import (
    Feedback,
    FeedbackCategory,
    FeedbackStatus,  # noqa: F401
    FeedbackAttachment,
)
from app.v1.features.notices.models import Notice, NotificationTarget  # noqa: F401
from app.v1.features.audit.models import AuditLog

# Log database connection details
logger.info("Database Configuration:")
logger.info(f"   Host: {settings.POSTGRES_SERVER}")
logger.info(f"   Port: {settings.POSTGRES_PORT}")
logger.info(f"   User: {settings.POSTGRES_USER}")
logger.info(f"   Database: {settings.POSTGRES_DB}")
logger.info(f"   Password: {'*' * len(settings.POSTGRES_PASSWORD)}")

# Create database engine
database_uri = str(settings.SQLALCHEMY_DATABASE_URI)
logger.info(f"Database URI: {database_uri.replace(settings.POSTGRES_PASSWORD, '***')}")

try:
    engine = create_engine(database_uri)
    logger.info("Database engine created successfully")
except Exception as e:
    logger.error(f"Failed to create database engine: {e}")
    raise


# make sure all SQLModel models are imported before initializing DB
# otherwise, SQLModel might fail to initialize relationships properly
# for more details: https://github.com/fastapi/full-stack-fastapi-template/issues/28


def init_db(session: Session) -> None:
    # Tables are created automatically by SQLModel.metadata.create_all()
    # But if you don't want to use migrations, create
    # the tables un-commenting the next lines
    # from sqlmodel import SQLModel

    # SQLModel.metadata.create_all(engine)

    # Check if superuser exists (using username instead of email)
    superuser_username = "admin"  # Default superuser username
    user = session.exec(select(User).where(User.username == superuser_username)).first()

    if not user:
        from app.core.security import get_password_hash
        from app.core.models import UserRole

        # Create superuser
        user_in = UserCreate(
            username=superuser_username,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            role=UserRole.ADMIN,
        )

        # Create user directly (no crud needed)
        user = User(
            username=user_in.username,
            password_hash=get_password_hash(user_in.password),
            role=user_in.role,
            household_id=user_in.household_id,
        )
        session.add(user)
        session.commit()
        session.refresh(user)
