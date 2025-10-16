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
        # Extract building_id from household if not provided
        user_data = user_create.model_dump()
        
        # If building_id is not provided but household_id is, get building_id from household
        if not user_data.get('building_id') and user_data.get('household_id'):
            from app.v1.features.households.models import Household
            household = self.session.get(Household, user_data['household_id'])
            if household:
                user_data['building_id'] = household.building_id
        
        db_obj = User.model_validate(
            user_data, update={"password_hash": get_password_hash(user_create.password)}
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

    def get_users(self, skip: int = 0, limit: int = 100, building_id: Optional[int] = None) -> Tuple[list[User], int]:
        """Get users with pagination"""
        count_statement = select(func.count()).select_from(User)
        statement = select(User)
        
        if building_id is not None:
            count_statement = count_statement.where(User.building_id == building_id)
            statement = statement.where(User.building_id == building_id)
        
        count = self.session.exec(count_statement).one()
        statement = statement.offset(skip).limit(limit)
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

    def get_users_by_building(self, building_id: int, skip: int, limit: int) -> Tuple[list[User], int]:
        """Get users filtered by building_id"""
        count_statement = select(func.count()).select_from(User).where(User.building_id == building_id)
        count = self.session.exec(count_statement).one()

        statement = select(User).where(User.building_id == building_id).offset(skip).limit(limit)
        users = self.session.exec(statement).all()

        return users, count

    def get_users_by_building_and_household(self, building_id: int, household_id: int, skip: int, limit: int) -> Tuple[list[User], int]:
        """Get users filtered by building and household"""
        count_statement = select(func.count()).select_from(User).where(
            User.building_id == building_id,
            User.household_id == household_id
        )
        count = self.session.exec(count_statement).one()

        statement = select(User).where(
            User.building_id == building_id,
            User.household_id == household_id
        ).offset(skip).limit(limit)
        users = self.session.exec(statement).all()

        return users, count
