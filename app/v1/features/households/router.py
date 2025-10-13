"""
Households Router - API Routes
"""
from typing import Any

from fastapi import APIRouter, Depends, Query

from app.core.deps import CurrentAdminUser, CurrentUser
from app.v1.features.households.dependencies import get_households_service
from app.v1.features.households.models import (
    HouseholdCreate,
    HouseholdPublic,
    HouseholdsPublic,
    HouseholdUpdate,
)
from app.core.models import Message
from app.v1.features.households.service import HouseholdsService

router = APIRouter(prefix="/households", tags=["households"])


@router.get("/", response_model=HouseholdsPublic)
def read_households(
    current_user: CurrentAdminUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    building: str | None = Query(None, description="Filter by building/block"),
    building_id: int | None = Query(None, description="Filter by building ID"),
    status: str | None = Query(None, description="Filter by status (active/vacant)"),
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Retrieve households with optional filtering.
    Admin only.
    """
    return households_service.get_households(
        skip=skip, limit=limit, building=building, building_id=building_id, status=status
    )


@router.post("/", response_model=HouseholdPublic)
def create_household(
    household_in: HouseholdCreate,
    current_user: CurrentAdminUser,
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Create new household.
    Admin only.
    """
    return households_service.create_household(household_in=household_in)


@router.get("/{household_id}", response_model=HouseholdPublic)
def read_household(
    household_id: int,
    current_user: CurrentAdminUser,
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Get household by ID.
    Admin only.
    """
    return households_service.get_household(household_id=household_id)


@router.patch("/{household_id}", response_model=HouseholdPublic)
def update_household(
    household_id: int,
    household_in: HouseholdUpdate,
    current_user: CurrentAdminUser,
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Update household.
    Admin only.
    """
    return households_service.update_household(household_id=household_id, household_in=household_in)


@router.delete("/{household_id}", response_model=Message)
def delete_household(
    household_id: int,
    current_user: CurrentAdminUser,
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Delete household.
    Admin only.
    """
    return households_service.delete_household(household_id=household_id)


@router.get("/search/code/{code}", response_model=HouseholdPublic)
def search_household_by_code(
    code: str,
    current_user: CurrentAdminUser,
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Search household by code.
    Admin only.
    """
    return households_service.search_household_by_code(code=code)


@router.get("/me/profile", response_model=HouseholdPublic)
def read_my_household_profile(
    current_user: CurrentUser,
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Get current user's household profile.
    Resident only.
    """
    return households_service.get_my_household_profile(current_user=current_user)
