from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

from app.api.deps import SessionDep
from app.models import (
    UserCreate,
    UserPublic,
    UserRole,
)

router = APIRouter(tags=["private"], prefix="/private")


class PrivateUserCreate(BaseModel):
    username: str
    password: str
    role: UserRole = UserRole.RESIDENT


@router.post("/users/", response_model=UserPublic)
def create_user(user_in: PrivateUserCreate, session: SessionDep) -> Any:
    """
    Create a new user (development only).
    """
    from app import crud
    
    user_create = UserCreate(
        username=user_in.username,
        password=user_in.password,
        role=user_in.role,
    )
    
    user = crud.create_user(session=session, user_create=user_create)
    return user
