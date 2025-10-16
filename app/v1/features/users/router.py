"""
Users Router - API Routes
"""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from app.core.deps import CurrentUser
from app.core.models import UserRole
from app.v1.features.users.dependencies import get_users_service
from app.v1.features.users.models import (
    UserCreate,
    UserUpdate,
    UsersPublic,
    UserPublic,
    Message,
    UpdatePassword,
)
from app.v1.features.users.service import UsersService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/", response_model=UsersPublic)
def read_users(
    skip: int = 0,
    limit: int = 100,
    building_id: int = None,
    users_service: UsersService = Depends(get_users_service),
) -> Any:
    """
    Retrieve users.
    """
    return users_service.get_users(skip=skip, limit=limit, building_id=building_id)


@router.post("/", response_model=UserPublic)
def create_user(
    user_in: UserCreate, users_service: UsersService = Depends(get_users_service)
) -> Any:
    """
    Create new user.
    """
    return users_service.create_user(user_create=user_in)


@router.patch("/me", response_model=UserPublic)
def update_user_me(
    user_in: UserUpdate,
    current_user: CurrentUser,
    users_service: UsersService = Depends(get_users_service),
) -> Any:
    """
    Update own user.
    """
    return users_service.update_user_me(current_user=current_user, user_in=user_in)


@router.patch("/me/password", response_model=Message)
def update_password_me(
    body: UpdatePassword,
    current_user: CurrentUser,
    users_service: UsersService = Depends(get_users_service),
) -> Any:
    """
    Update own password.
    """
    return users_service.update_password_me(current_user=current_user, body=body)


@router.get("/me", response_model=UserPublic)
def read_user_me(current_user: CurrentUser) -> Any:
    """
    Get current user.
    """
    return current_user


@router.delete("/me", response_model=Message)
def delete_user_me(
    current_user: CurrentUser, users_service: UsersService = Depends(get_users_service)
) -> Any:
    """
    Delete own user.
    """
    return users_service.delete_user_me(current_user=current_user)


@router.post("/signup", response_model=UserPublic)
def register_user(
    user_in: UserCreate, users_service: UsersService = Depends(get_users_service)
) -> Any:
    """
    Create new user without the need to be logged in.
    """
    return users_service.register_user(user_in=user_in)


@router.get("/{user_id}", response_model=UserPublic)
def read_user_by_id(
    user_id: int,
    current_user: CurrentUser,
    users_service: UsersService = Depends(get_users_service),
) -> Any:
    """
    Get a specific user by id.
    """
    user = users_service.get_user_by_id(user_id=user_id)
    if user == current_user:
        return user
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403,
            detail="Người dùng không có đủ quyền hạn",
        )
    return user


@router.patch("/{user_id}", response_model=UserPublic)
def update_user(
    user_id: int,
    user_in: UserUpdate,
    users_service: UsersService = Depends(get_users_service),
) -> Any:
    """
    Update a user.
    """
    return users_service.update_user(user_id=user_id, user_in=user_in)


@router.delete("/{user_id}", response_model=Message)
def delete_user(
    user_id: int,
    current_user: CurrentUser,
    users_service: UsersService = Depends(get_users_service),
) -> Any:
    """
    Delete a user.
    """
    return users_service.delete_user(user_id=user_id, current_user=current_user)


@router.get("/buildings/{building_id}/users", response_model=UsersPublic)
def get_users_by_building(
    building_id: int,
    skip: int = 0,
    limit: int = 100,
    users_service: UsersService = Depends(get_users_service),
) -> Any:
    """
    Get users filtered by building_id.
    """
    return users_service.get_users_by_building(building_id=building_id, skip=skip, limit=limit)


@router.get("/buildings/{building_id}/households/{household_id}/users", response_model=UsersPublic)
def get_users_by_building_and_household(
    building_id: int,
    household_id: int,
    skip: int = 0,
    limit: int = 100,
    users_service: UsersService = Depends(get_users_service),
) -> Any:
    """
    Get users filtered by building and household.
    """
    return users_service.get_users_by_building_and_household(
        building_id=building_id, 
        household_id=household_id, 
        skip=skip, 
        limit=limit
    )
