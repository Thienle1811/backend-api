"""
Users Dependencies
"""

from fastapi import Depends

from app.core.deps import SessionDep
from app.v1.features.users.repository import UsersRepository
from app.v1.features.users.service import UsersService


def get_users_repository(session: SessionDep) -> UsersRepository:
    """Get users repository"""
    return UsersRepository(session=session)


def get_users_service(
    repository: UsersRepository = Depends(get_users_repository),
) -> UsersService:
    """Get users service"""
    return UsersService(repository=repository)
