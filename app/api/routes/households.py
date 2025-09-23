from typing import Any

from fastapi import APIRouter, HTTPException, Query

from app import crud
from app.api.deps import CurrentAdminUser, CurrentUser, SessionDep
from app.models import (
    HouseholdCreate,
    HouseholdPublic,
    HouseholdsPublic,
    HouseholdUpdate,
    Message,
    UserRole,
)

router = APIRouter(prefix="/households", tags=["households"])


@router.get("/", response_model=HouseholdsPublic)
def read_households(
    session: SessionDep,
    current_user: CurrentAdminUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    building: str | None = Query(None, description="Filter by building/block"),
    status: str | None = Query(None, description="Filter by status (active/vacant)"),
) -> Any:
    """
    Retrieve households with optional filtering.
    Admin only.
    """
    households, count = crud.get_households(
        session=session,
        skip=skip,
        limit=limit,
        building=building,
        status=status,
    )
    return HouseholdsPublic(data=households, count=count)


@router.post("/", response_model=HouseholdPublic)
def create_household(
    *,
    session: SessionDep,
    household_in: HouseholdCreate,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Create new household.
    Admin only.
    """
    # Check if household code already exists
    existing_household = crud.get_household_by_code(
        session=session, code=household_in.code
    )
    if existing_household:
        raise HTTPException(
            status_code=400,
            detail="Household with this code already exists",
        )

    household = crud.create_household(session=session, household_in=household_in)
    return household


@router.get("/{household_id}", response_model=HouseholdPublic)
def read_household(
    *,
    session: SessionDep,
    household_id: int,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Get household by ID.
    Admin only.
    """
    household = crud.get_household(session=session, household_id=household_id)
    if not household:
        raise HTTPException(status_code=404, detail="Household not found")
    return household


@router.patch("/{household_id}", response_model=HouseholdPublic)
def update_household(
    *,
    session: SessionDep,
    household_id: int,
    household_in: HouseholdUpdate,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Update household.
    Admin only.
    """
    household = crud.get_household(session=session, household_id=household_id)
    if not household:
        raise HTTPException(status_code=404, detail="Household not found")

    # Check if new code conflicts with existing household
    if household_in.code and household_in.code != household.code:
        existing_household = crud.get_household_by_code(
            session=session, code=household_in.code
        )
        if existing_household:
            raise HTTPException(
                status_code=400,
                detail="Household with this code already exists",
            )

    household = crud.update_household(
        session=session, db_household=household, household_in=household_in
    )
    return household


@router.delete("/{household_id}", response_model=Message)
def delete_household(
    *,
    session: SessionDep,
    household_id: int,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Delete household.
    Admin only.
    """
    household = crud.get_household(session=session, household_id=household_id)
    if not household:
        raise HTTPException(status_code=404, detail="Household not found")

    # Check if household has residents
    if household.residents:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete household with residents. Please remove residents first.",
        )

    success = crud.delete_household(session=session, household_id=household_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to delete household")

    return Message(message="Household deleted successfully")


@router.get("/search/code/{code}", response_model=HouseholdPublic)
def search_household_by_code(
    *,
    session: SessionDep,
    code: str,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Search household by code.
    Admin only.
    """
    household = crud.get_household_by_code(session=session, code=code)
    if not household:
        raise HTTPException(status_code=404, detail="Household not found")
    return household


@router.get("/me/profile", response_model=HouseholdPublic)
def read_my_household_profile(
    *,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Get current user's household profile.
    Resident only.
    """
    if current_user.role != UserRole.RESIDENT:
        raise HTTPException(
            status_code=403,
            detail="Only residents can access household profile",
        )

    if not current_user.household_id:
        raise HTTPException(
            status_code=404,
            detail="No household associated with this user",
        )

    household = crud.get_household(
        session=session, household_id=current_user.household_id
    )
    if not household:
        raise HTTPException(status_code=404, detail="Household not found")

    return household
