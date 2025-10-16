import logging
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from passlib.context import CryptContext

from app.core.config import settings

# Set up logging
logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(subject: str | Any, expires_delta: timedelta) -> str:
    """Create an access token"""
    logger.info(f"🎫 Creating access token for subject: {subject}")
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode = {"exp": expire, "sub": str(subject)}
    logger.info(f"📊 Token expiration: {expire}")
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    logger.info("✅ Access token created successfully")
    return encoded_jwt


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password"""
    logger.info(f"🔐 Verifying password - plain length: {len(plain_password) if plain_password else 0}")
    logger.info(f"🔐 Hashed password length: {len(hashed_password) if hashed_password else 0}")
    
    try:
        result = pwd_context.verify(plain_password, hashed_password)
        logger.info(f"🔐 Password verification result: {result}")
        return result
    except Exception as e:
        logger.error(f"❌ Password verification error: {type(e).__name__}: {str(e)}")
        return False


def get_password_hash(password: str) -> str:
    """Get a password hash"""
    logger.info(f"🔐 Hashing password - length: {len(password) if password else 0}")
    result = pwd_context.hash(password)
    logger.info("✅ Password hashed successfully")
    return result


def verify_token(token: str) -> dict[str, Any]:
    """Verify a JWT token"""
    logger.info("🎫 Verifying JWT token")
    try:
        result = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        logger.info("✅ JWT token verified successfully")
        return result
    except Exception as e:
        logger.error(f"❌ JWT token verification failed: {type(e).__name__}: {str(e)}")
        raise
