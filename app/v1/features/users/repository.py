"""
Users Repository - Data Access Layer
"""
from typing import Optional, Tuple

from sqlmodel import Session, select, func

from app.core.security import get_password_hash, verify_password
from app.v1.features.users.models import User, UserCreate, UserUpdate


class UsersRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_user(self, user_create: UserCreate) -> User:
        """Create a new user"""
        db_obj = User.model_validate(
            user_create, update={"password_hash": get_password_hash(user_create.password)}
        )
        self.session.add(db_obj)
        self.session.commit()
        self.session.refresh(db_obj)
        return db_obj

    def update_user(self, db_user: User, user_in: UserUpdate) -> User:
        """Update user"""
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

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        statement = select(User).where(User.username == username)
        return self.session.exec(statement).first()

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.session.get(User, user_id)

    def get_users(self, skip: int = 0, limit: int = 100) -> Tuple[list[User], int]:
        """Get users with pagination"""
        count_statement = select(func.count()).select_from(User)
        count = self.session.exec(count_statement).one()

        statement = select(User).offset(skip).limit(limit)
        users = self.session.exec(statement).all()

        return users, count

    def delete_user(self, user_id: int) -> bool:
        """Delete user"""
        user = self.session.get(User, user_id)
        if not user:
            return False
        self.session.delete(user)
        self.session.commit()
        return True

    def update_user_password(self, user: User, current_password: str, new_password: str) -> bool:
        """Update user password"""
        if not verify_password(current_password, user.password_hash):
            return False
        if current_password == new_password:
            return False
        
        hashed_password = get_password_hash(new_password)
        user.password_hash = hashed_password
        self.session.add(user)
        self.session.commit()
        return True
