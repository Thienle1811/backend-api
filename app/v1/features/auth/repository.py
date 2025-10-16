"""
Authentication Repository - Data Access Layer
"""

import logging
from typing import Optional

from sqlalchemy.exc import IntegrityError
from sqlmodel import select, Session

from app.core.security import get_password_hash, verify_password
from app.v1.features.auth.models import User, UserCreate, UserUpdate

# Set up logging
logger = logging.getLogger(__name__)


class AuthRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_user(self, user_create: UserCreate) -> User:
        """Create a new user"""
        try:
            db_obj = User.model_validate(
                user_create,
                update={"password_hash": get_password_hash(user_create.password)},
            )
            self.session.add(db_obj)
            self.session.commit()
            self.session.refresh(db_obj)
            return db_obj
        except IntegrityError as e:
            self.session.rollback()
            if "username" in str(e.orig):
                raise ValueError("Username already exists")
            raise ValueError("User creation failed") from e

    def update_user(self, db_user: User, user_in: UserUpdate) -> User:
        """Update user"""
        try:
            user_data = user_in.model_dump(exclude_unset=True)
            extra_data = {}
            if "password" in user_data:
                password = user_data["password"]
                hashed_password = get_password_hash(password)
                extra_data["password_hash"] = hashed_password
            db_user.sqlmodel_update(user_data, update=extra_data)
            self.session.add(db_user)
            self.session.commit()
            self.session.refresh(db_user)
            return db_user
        except IntegrityError as e:
            self.session.rollback()
            if "username" in str(e.orig):
                raise ValueError("Username already exists")
            raise ValueError("User update failed") from e

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        logger.info(f"🔍 AuthRepository.get_user_by_username called for username: {username}")
        
        try:
            statement = select(User).where(User.username == username)
            logger.info(f"📊 Executing SQL query for username: {username}")
            
            user = self.session.exec(statement).first()
            
            if user:
                logger.info(f"✅ User found - ID: {user.user_id}, Role: {user.role}, Building ID: {user.building_id}")
            else:
                logger.warning(f"⚠️ User not found for username: {username}")
                
            return user
            
        except Exception as e:
            logger.error(f"❌ Database error when getting user by username: {username}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            logger.error(f"❌ Error message: {str(e)}")
            raise

    def authenticate(self, username: str, password: str) -> Optional[User]:
        """Authenticate user"""
        logger.info(f"🔐 AuthRepository.authenticate called for username: {username}")
        logger.info(f"📊 Password length: {len(password) if password else 0}")
        
        try:
            logger.info(f"🔍 Looking up user by username: {username}")
            db_user = self.get_user_by_username(username=username)
            
            if not db_user:
                logger.warning(f"⚠️ User not found for username: {username}")
                return None
                
            logger.info(f"✅ User found, verifying password for username: {username}")
            password_valid = verify_password(password, db_user.password_hash)
            
            if not password_valid:
                logger.warning(f"⚠️ Invalid password for username: {username}")
                return None
                
            logger.info(f"✅ Password verified successfully for username: {username}")
            logger.info(f"👤 Returning authenticated user - ID: {db_user.user_id}, Role: {db_user.role}")
            return db_user
            
        except Exception as e:
            logger.error(f"❌ Database error during authentication for username: {username}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            logger.error(f"❌ Error message: {str(e)}")
            raise

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.session.get(User, user_id)
