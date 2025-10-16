"""
Users Service - Business Logic Layer
"""

from fastapi import HTTPException

from app.v1.features.auth.models import User
from app.core.models import UserRole
from app.v1.features.users.repository import UsersRepository
from app.v1.features.users.models import (
    UserCreate,
    UserUpdate,
    UsersPublic,
    UpdatePassword,
)
from app.core.models import Message


class UsersService:
    def __init__(self, repository: UsersRepository):
        self.repository = repository

    def get_users(self, skip: int = 0, limit: int = 100, building_id: int = None) -> UsersPublic:
        """Get users with pagination"""
        users, count = self.repository.get_users(skip=skip, limit=limit, building_id=building_id)
        return UsersPublic(data=users, count=count)

    def create_user(self, user_create: UserCreate) -> User:
        """Create new user"""
        # Check if username already exists
        existing_user = self.repository.get_user_by_username(
            username=user_create.username
        )
        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Người dùng với tên đăng nhập này đã tồn tại trong hệ thống.",
            )

        # Validate building_id matches household's building when both are provided
        if user_create.building_id and user_create.household_id:
            from app.v1.features.households.models import Household
            household = self.repository.session.get(Household, user_create.household_id)
            if household and household.building_id != user_create.building_id:
                raise HTTPException(
                    status_code=400,
                    detail="building_id does not match household's building"
                )

        return self.repository.create_user(user_create=user_create)

    def get_user_by_id(self, user_id: int) -> User:
        """Get user by ID"""
        user = self.repository.get_user_by_id(user_id=user_id)
        if not user:
            raise HTTPException(
                status_code=404,
                detail="Người dùng với id này không tồn tại trong hệ thống",
            )
        return user

    def update_user(self, user_id: int, user_in: UserUpdate) -> User:
        """Update user"""
        db_user = self.repository.get_user_by_id(user_id=user_id)
        if not db_user:
            raise HTTPException(
                status_code=404,
                detail="Người dùng với id này không tồn tại trong hệ thống",
            )

        # Check username uniqueness if updating username
        if user_in.username and user_in.username != db_user.username:
            existing_user = self.repository.get_user_by_username(
                username=user_in.username
            )
            if existing_user and existing_user.user_id != user_id:
                raise HTTPException(
                    status_code=409, detail="Người dùng với tên đăng nhập này đã tồn tại"
                )

        return self.repository.update_user(db_user=db_user, user_in=user_in)

    def delete_user(self, user_id: int, current_user: User) -> Message:
        """Delete user"""
        user = self.repository.get_user_by_id(user_id=user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Không tìm thấy người dùng")

        if user == current_user:
            raise HTTPException(
                status_code=403, detail="Người dùng không được phép xóa chính mình"
            )

        success = self.repository.delete_user(user_id=user_id)
        if not success:
            raise HTTPException(status_code=400, detail="Không thể xóa người dùng")

        return Message(message="User deleted successfully")

    def update_user_me(self, current_user: User, user_in: UserUpdate) -> User:
        """Update own user"""
        # Check username uniqueness if updating username
        if user_in.username and user_in.username != current_user.username:
            existing_user = self.repository.get_user_by_username(
                username=user_in.username
            )
            if existing_user and existing_user.user_id != current_user.user_id:
                raise HTTPException(
                    status_code=409, detail="Người dùng với tên đăng nhập này đã tồn tại"
                )

        user_data = user_in.model_dump(exclude_unset=True)
        current_user.sqlmodel_update(user_data)
        self.repository.session.add(current_user)
        self.repository.session.commit()
        self.repository.session.refresh(current_user)
        return current_user

    def update_password_me(self, current_user: User, body: UpdatePassword) -> Message:
        """Update own password"""
        if not self.repository.update_user_password(
            user=current_user,
            current_password=body.current_password,
            new_password=body.new_password,
        ):
            raise HTTPException(
                status_code=400,
                detail="Mật khẩu không đúng hoặc mật khẩu mới không thể giống mật khẩu hiện tại",
            )

        return Message(message="Password updated successfully")

    def delete_user_me(self, current_user: User) -> Message:
        """Delete own user"""
        if current_user.role == UserRole.ADMIN:
            raise HTTPException(
                status_code=403,
                detail="Người dùng quản trị không được phép xóa chính mình",
            )

        self.repository.session.delete(current_user)
        self.repository.session.commit()
        return Message(message="User deleted successfully")

    def register_user(self, user_in: UserCreate) -> User:
        """Register new user without authentication"""
        # Check if username already exists
        existing_user = self.repository.get_user_by_username(username=user_in.username)
        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="The user with this username already exists in the system",
            )

        return self.repository.create_user(user_create=user_in)

    def get_users_by_building(self, building_id: int, skip: int, limit: int) -> UsersPublic:
        """Get users filtered by building_id"""
        users, count = self.repository.get_users_by_building(building_id=building_id, skip=skip, limit=limit)
        return UsersPublic(data=users, count=count)

    def get_users_by_building_and_household(self, building_id: int, household_id: int, skip: int, limit: int) -> UsersPublic:
        """Get users filtered by building and household"""
        users, count = self.repository.get_users_by_building_and_household(
            building_id=building_id, 
            household_id=household_id, 
            skip=skip, 
            limit=limit
        )
        return UsersPublic(data=users, count=count)
