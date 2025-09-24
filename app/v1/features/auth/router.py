"""
Authentication Router - API Routes
"""

from typing import Annotated, Any

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.core.deps import CurrentUser
from app.v1.features.auth.dependencies import get_auth_service
from app.v1.features.auth.schemas import Message, NewPassword, Token
from app.v1.features.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login/access-token")
def login_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    auth_service: AuthService = Depends(get_auth_service),
) -> Token:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    return auth_service.login(username=form_data.username, password=form_data.password)


@router.post("/login/test-token")
def test_token(current_user: CurrentUser) -> Any:
    """
    Test access token
    """
    return {
        "user_id": current_user.user_id,
        "username": current_user.username,
        "role": current_user.role,
        "household_id": current_user.household_id,
        "created_at": current_user.created_at,
        "updated_at": current_user.updated_at,
    }


@router.post("/password-recovery/{username}")
def recover_password(
    username: str,
    auth_service: AuthService = Depends(get_auth_service),
) -> Message:
    """
    Password Recovery - Returns reset token (email functionality removed)
    """
    return auth_service.recover_password(username=username)


@router.post("/reset-password/")
def reset_password(
    body: NewPassword,
    auth_service: AuthService = Depends(get_auth_service),
) -> Message:
    """
    Reset password
    """
    return auth_service.reset_password(body=body)
