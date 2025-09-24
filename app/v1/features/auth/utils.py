"""
Authentication Utilities
"""

import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from jwt.exceptions import InvalidTokenError

from app.core.config import settings


def generate_password_reset_token(username: str) -> str:
    """
    Generate a password reset token for the given username.

    Args:
        username: The username to generate token for

    Returns:
        A JWT token string for password reset
    """
    # Create token data
    token_data = {
        "sub": username,
        "type": "password_reset",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),  # Token expires in 1 hour
        "iat": datetime.now(timezone.utc),
        "jti": secrets.token_urlsafe(32),  # Unique token ID
    }

    # Generate JWT token
    token = jwt.encode(token_data, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return token


def verify_password_reset_token(token: str) -> Optional[str]:
    """
    Verify a password reset token and return the username if valid.

    Args:
        token: The JWT token to verify

    Returns:
        The username if token is valid, None otherwise
    """
    try:
        # Decode the token
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )

        # Check if it's a password reset token
        if payload.get("type") != "password_reset":
            return None

        # Check if token is not expired
        exp = payload.get("exp")
        if exp and datetime.now(timezone.utc) > datetime.fromtimestamp(exp, tz=timezone.utc):
            return None

        # Return the subject (username)
        return payload.get("sub")

    except InvalidTokenError:
        return None


