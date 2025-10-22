"""
Core Dependencies Module

This module provides FastAPI dependency functions for authentication, authorization,
and database session management. It handles JWT token validation, user authentication,
and role-based access control for the apartment management system.

Key Components:
- Database session management
- JWT token validation and user authentication
- Role-based access control (Admin vs Resident)
- OAuth2 password bearer token handling
"""

from collections.abc import Generator
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError
from sqlmodel import Session

from app.core.config import settings
from app.core.database import engine
from app.v1.features.auth.models import TokenPayload, User
from app.core.models import UserRole

# OAuth2 password bearer configuration
reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login/access-token"
)


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency.
    
    Provides a database session for dependency injection in FastAPI endpoints.
    Uses SQLModel's Session with proper context management to ensure sessions
    are properly closed after use.
    
    Yields:
        Session: SQLModel database session
        
    Example:
        @app.get("/users/")
        def get_users(session: SessionDep):
            return session.exec(select(User)).all()
    """
    with Session(engine) as session:
        yield session


# Type aliases for dependency injection
SessionDep = Annotated[Session, Depends(get_db)]
TokenDep = Annotated[str, Depends(reusable_oauth2)]


def get_current_user(session: SessionDep, token: TokenDep) -> User:
    """
    Get the current authenticated user from JWT token.
    
    Validates the JWT token, extracts user information, and returns the
    corresponding User object from the database. This is the base authentication
    function used by all protected endpoints.
    
    Args:
        session: Database session dependency
        token: JWT token from Authorization header
        
    Returns:
        User: Authenticated user object
        
    Raises:
        HTTPException: 403 if token is invalid or expired
        HTTPException: 404 if user is not found in database
        
    Example:
        @app.get("/profile")
        def get_profile(current_user: CurrentUser):
            return {"username": current_user.username}
    """
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info(f"🔐 Authenticating user with token: {token[:20]}...")
    
    try:
        # Decode and validate JWT token
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
        logger.info(f"✅ Token decoded successfully for user_id: {token_data.sub}")
    except (InvalidTokenError, ValidationError) as e:
        logger.error(f"❌ Token validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Không thể xác thực thông tin đăng nhập",
        )
    
    # Get user from database
    logger.info(f"🔍 Looking up user with ID: {token_data.sub}")
    user = session.get(User, token_data.sub)
    if not user:
        logger.error(f"❌ User not found in database: {token_data.sub}")
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng")
    
    logger.info(f"✅ User authenticated: {user.username} (Role: {user.role}, Building: {user.building_id}, Household: {user.household_id})")
    return user


# Type alias for current user dependency
CurrentUser = Annotated[User, Depends(get_current_user)]


def get_current_active_superuser(current_user: CurrentUser) -> User:
    """
    Get current user and verify they are an admin (superuser).
    
    This is a convenience function that takes an already authenticated user
    and verifies they have admin privileges. Use this when you need to
    check admin status after getting the current user.
    
    Args:
        current_user: Already authenticated user from get_current_user
        
    Returns:
        User: Admin user object
        
    Raises:
        HTTPException: 403 if user is not an admin
        
    Example:
        @app.get("/admin/dashboard")
        def admin_dashboard(current_user: CurrentUser):
            admin = get_current_active_superuser(current_user)
            return {"admin_data": "..."}
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403, detail="Người dùng không có đủ quyền hạn"
        )
    return current_user


def get_current_admin_user(session: SessionDep, token: TokenDep) -> User:
    """
    Get current user and verify they are an admin in one step.
    
    This function combines authentication and authorization in a single
    dependency. It's more efficient than using get_current_user followed
    by get_current_active_superuser when you know the endpoint requires
    admin privileges.
    
    Args:
        session: Database session dependency
        token: JWT token from Authorization header
        
    Returns:
        User: Admin user object
        
    Raises:
        HTTPException: 403 if token is invalid, expired, or user is not admin
        HTTPException: 404 if user is not found in database
        
    Example:
        @app.get("/admin/users")
        def get_all_users(current_admin: CurrentAdminUser):
            return session.exec(select(User)).all()
    """
    # Get authenticated user
    user = get_current_user(session=session, token=token)
    
    # Verify admin privileges
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403, detail="Người dùng không có đủ quyền hạn"
        )
    return user


# Type alias for admin user dependency
CurrentAdminUser = Annotated[User, Depends(get_current_admin_user)]
