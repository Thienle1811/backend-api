"""
Households Dependencies
"""
from fastapi import Depends
from sqlmodel import Session

from app.core.deps import SessionDep
from app.v1.features.households.repository import HouseholdsRepository
from app.v1.features.households.service import HouseholdsService


def get_households_repository(session: SessionDep) -> HouseholdsRepository:
    """Get households repository"""
    return HouseholdsRepository(session=session)


def get_households_service(repository: HouseholdsRepository = Depends(get_households_repository)) -> HouseholdsService:
    """Get households service"""
    return HouseholdsService(repository=repository)
