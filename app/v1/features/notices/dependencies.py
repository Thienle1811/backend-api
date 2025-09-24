"""
Notices Dependencies
"""
from fastapi import Depends
from sqlmodel import Session

from app.core.deps import SessionDep
from app.v1.features.notices.repository import NoticesRepository
from app.v1.features.notices.service import NoticesService


def get_notices_repository(session: SessionDep) -> NoticesRepository:
    """Get notices repository"""
    return NoticesRepository(session=session)


def get_notices_service(repository: NoticesRepository = Depends(get_notices_repository)) -> NoticesService:
    """Get notices service"""
    return NoticesService(repository=repository)
