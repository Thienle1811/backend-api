"""
Authentication Dependencies
"""

from fastapi import Depends

from app.core.deps import SessionDep
from app.v1.features.auth.repository import AuthRepository
from app.v1.features.auth.service import AuthService


def get_auth_repository(session: SessionDep) -> AuthRepository:
    """Get authentication repository"""
    return AuthRepository(session=session)


def get_auth_service(
    repository: AuthRepository = Depends(get_auth_repository),
) -> AuthService:
    """Get authentication service"""
    return AuthService(repository=repository)
