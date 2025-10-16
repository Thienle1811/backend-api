"""
Authentication Service - Business Logic Layer
"""

import logging
from datetime import timedelta

from fastapi import HTTPException

from app.core.config import settings
from app.core.security import create_access_token, get_password_hash
from app.v1.features.auth.utils import (
    generate_password_reset_token,
    verify_password_reset_token,
)
from app.v1.features.auth.repository import AuthRepository
from app.v1.features.auth.models import Token, Message, NewPassword

# Set up logging
logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, repository: AuthRepository):
        self.repository = repository

    def login(self, username: str, password: str) -> Token:
        """Authenticate user and return access token"""
        logger.info(f"🔍 AuthService.login called for username: {username}")
        logger.info(f"📊 Password length: {len(password) if password else 0}")
        
        try:
            logger.info(f"🔐 Attempting to authenticate user: {username}")
            user = self.repository.authenticate(username=username, password=password)
            
            if not user:
                logger.warning(f"⚠️ Authentication failed for username: {username} - user not found or invalid password")
                raise HTTPException(
                    status_code=400, detail="Tên đăng nhập hoặc mật khẩu không đúng"
                )

            logger.info(f"✅ User authenticated successfully: {username}")
            logger.info(f"👤 User details - ID: {user.user_id}, Role: {user.role}, Building ID: {user.building_id}")
            
            access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
            logger.info(f"⏰ Token expiration: {access_token_expires}")
            
            token = create_access_token(
                user.user_id, expires_delta=access_token_expires
            )
            logger.info(f"🎫 Access token created successfully for user ID: {user.user_id}")
            
            result = Token(access_token=token)
            logger.info("✅ Token response prepared successfully")
            return result
            
        except HTTPException:
            # Re-raise HTTP exceptions as they are already properly formatted
            raise
        except Exception as e:
            logger.error(f"❌ Unexpected error during login for username: {username}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            logger.error(f"❌ Error message: {str(e)}")
            raise HTTPException(
                status_code=500, detail="Lỗi hệ thống khi đăng nhập"
            )


    def recover_password(self, username: str) -> Message:
        """Generate password reset token"""
        user = self.repository.get_user_by_username(username=username)
        if not user:
            raise HTTPException(
                status_code=404,
                detail="Người dùng với tên đăng nhập này không tồn tại trong hệ thống.",
            )

        password_reset_token = generate_password_reset_token(username=username)
        return Message(message=f"Password reset token: {password_reset_token}")

    def reset_password(self, body: NewPassword) -> Message:
        """Reset password using token"""
        username = verify_password_reset_token(token=body.token)
        if not username:
            raise HTTPException(status_code=400, detail="Token không hợp lệ")

        user = self.repository.get_user_by_username(username=username)
        if not user:
            raise HTTPException(
                status_code=404,
                detail="Người dùng với tên đăng nhập này không tồn tại trong hệ thống.",
            )

        hashed_password = get_password_hash(password=body.new_password)
        user.password_hash = hashed_password
        self.repository.session.add(user)
        self.repository.session.commit()
        return Message(message="Password updated successfully")
