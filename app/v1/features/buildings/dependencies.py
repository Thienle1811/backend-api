"""
Buildings Dependencies
"""
from fastapi import Depends

from app.core.deps import SessionDep
from app.v1.features.buildings.repository import BuildingsRepository
from app.v1.features.buildings.service import BuildingsService


def get_buildings_repository(session: SessionDep) -> BuildingsRepository:
    """Get buildings repository"""
    return BuildingsRepository(session=session)


def get_buildings_service(repository: BuildingsRepository = Depends(get_buildings_repository)) -> BuildingsService:
    """Get buildings service"""
    return BuildingsService(repository=repository)
