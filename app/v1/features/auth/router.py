"""
Authentication Router - API Routes
"""

import logging
from typing import Annotated, Any

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.core.deps import CurrentUser
from app.v1.features.auth.dependencies import get_auth_service
from app.v1.features.auth.models import Message, NewPassword, Token
from app.v1.features.auth.service import AuthService

# Set up logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login/access-token")
def login_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    auth_service: AuthService = Depends(get_auth_service),
) -> Token:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    logger.info(f"🔐 Login attempt for username: {form_data.username}")
    logger.info(f"📊 Request form data - username: {form_data.username}, password length: {len(form_data.password) if form_data.password else 0}")
    
    try:
        result = auth_service.login(username=form_data.username, password=form_data.password)
        logger.info(f"✅ Login successful for username: {form_data.username}")
        logger.info(f"🎫 Token generated successfully, type: {result.token_type}")
        return result
    except Exception as e:
        logger.error(f"❌ Login failed for username: {form_data.username}")
        logger.error(f"❌ Error type: {type(e).__name__}")
        logger.error(f"❌ Error message: {str(e)}")
        raise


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
