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

# Add logging to see if router is being called
import logging
logger = logging.getLogger(__name__)
logger.info("🏠 Households router initialized")


@router.get("/test")
def test_endpoint():
    """Test endpoint to verify router is working"""
    logger.info("🧪 Test endpoint called")
    return {"message": "Households router is working"}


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


@router.get("/{building_id}/{household_id}", response_model=HouseholdPublic)
def read_household(
    building_id: int,
    household_id: int,
    current_user: CurrentAdminUser,
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Get household by building ID and household ID.
    Admin only.
    """
    return households_service.get_household_by_building_and_id(
        building_id=building_id, household_id=household_id
    )


@router.patch("/{building_id}/{household_id}", response_model=HouseholdPublic)
def update_household(
    building_id: int,
    household_id: int,
    household_in: HouseholdUpdate,
    current_user: CurrentAdminUser,
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Update household by building ID and household ID.
    Admin only.
    """
    return households_service.update_household_by_building_and_id(
        building_id=building_id, household_id=household_id, household_in=household_in
    )


@router.delete("/{building_id}/{household_id}", response_model=Message)
def delete_household(
    building_id: int,
    household_id: int,
    current_user: CurrentAdminUser,
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Delete household by building ID and household ID.
    Admin only.
    """
    return households_service.delete_household_by_building_and_id(
        building_id=building_id, household_id=household_id
    )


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


@router.get("/test-profile")
def test_profile_endpoint(
    current_user: CurrentUser,
) -> Any:
    """
    Test profile endpoint with different path
    """
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info(f"🧪 Test profile endpoint reached for user {current_user.username}")
    logger.info(f"📊 User details - ID: {current_user.user_id}, Role: {current_user.role}, Building: {current_user.building_id}, Household: {current_user.household_id}")
    
    return {
        "message": "Test profile endpoint reached",
        "user_id": current_user.user_id,
        "username": current_user.username,
        "role": str(current_user.role),
        "building_id": current_user.building_id,
        "household_id": current_user.household_id
    }


@router.get("/profile", response_model=HouseholdPublic)
def read_my_household_profile(
    current_user: CurrentUser,
    households_service: HouseholdsService = Depends(get_households_service),
) -> Any:
    """
    Get current user's household profile.
    Resident only.
    """
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info(f"🏠 Household router: Getting profile for user {current_user.username}")
    logger.info(f"📊 User details - ID: {current_user.user_id}, Role: {current_user.role}, Building: {current_user.building_id}, Household: {current_user.household_id}")
    
    try:
        result = households_service.get_my_household_profile(current_user=current_user)
        logger.info(f"✅ Household profile retrieved successfully for user {current_user.username}")
        return result
    except Exception as e:
        logger.error(f"❌ Error in household router for user {current_user.username}: {str(e)}")
        raise
