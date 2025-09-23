from typing import Any

from fastapi import APIRouter, HTTPException, Query

from app import crud
from app.api.deps import CurrentAdminUser, CurrentUser, SessionDep
from app.models import (
    Feedback,
    FeedbackCategoryCreate,
    FeedbackCategoryPublic,
    FeedbackCreate,
    FeedbackPublic,
    FeedbacksPublic,
    FeedbackStatusCreate,
    FeedbackStatusPublic,
    FeedbackUpdate,
    Message,
    UserRole,
)

router = APIRouter(prefix="/feedbacks", tags=["feedbacks"])


# =============================================================================
# FEEDBACK CATEGORIES
# =============================================================================


@router.get("/categories", response_model=list[FeedbackCategoryPublic])
def read_feedback_categories(session: SessionDep) -> Any:
    """
    Get all feedback categories.
    Public endpoint.
    """
    categories = crud.get_feedback_categories(session=session)
    return categories


@router.post("/categories", response_model=FeedbackCategoryPublic)
def create_feedback_category(
    *,
    session: SessionDep,
    category_in: FeedbackCategoryCreate,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Create feedback category.
    Admin only.
    """
    category = crud.create_feedback_category(session=session, category_in=category_in)
    return category


# =============================================================================
# FEEDBACK STATUSES
# =============================================================================


@router.get("/statuses", response_model=list[FeedbackStatusPublic])
def read_feedback_statuses(session: SessionDep) -> Any:
    """
    Get all feedback statuses.
    Public endpoint.
    """
    statuses = crud.get_feedback_statuses(session=session)
    return statuses


@router.post("/statuses", response_model=FeedbackStatusPublic)
def create_feedback_status(
    *,
    session: SessionDep,
    status_in: FeedbackStatusCreate,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Create feedback status.
    Admin only.
    """
    status = crud.create_feedback_status(session=session, status_in=status_in)
    return status


# =============================================================================
# FEEDBACKS
# =============================================================================


@router.get("/", response_model=FeedbacksPublic)
def read_feedbacks(
    session: SessionDep,
    current_user: CurrentAdminUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    household_id: int | None = Query(None, description="Filter by household"),
    status_id: int | None = Query(None, description="Filter by status"),
    category_id: int | None = Query(None, description="Filter by category"),
) -> Any:
    """
    Retrieve feedbacks with optional filtering.
    Admin only.
    """
    feedbacks, count = crud.get_feedbacks(
        session=session,
        skip=skip,
        limit=limit,
        household_id=household_id,
        status_id=status_id,
        category_id=category_id,
    )
    return FeedbacksPublic(data=feedbacks, count=count)


@router.post("/", response_model=FeedbackPublic)
def create_feedback(
    *,
    session: SessionDep,
    feedback_in: FeedbackCreate,
    current_user: CurrentUser,
) -> Any:
    """
    Create new feedback.
    Residents can create feedback for their household.
    """
    if current_user.role != UserRole.RESIDENT:
        raise HTTPException(
            status_code=403,
            detail="Only residents can create feedback",
        )

    if not current_user.household_id:
        raise HTTPException(
            status_code=400,
            detail="No household associated with this user",
        )

    # Verify the feedback is for the user's household
    if feedback_in.household_id != current_user.household_id:
        raise HTTPException(
            status_code=403,
            detail="Can only create feedback for your own household",
        )

    feedback = crud.create_feedback(
        session=session,
        feedback_in=feedback_in,
        created_by_user_id=current_user.user_id,
    )
    return feedback


@router.get("/{feedback_id}", response_model=FeedbackPublic)
def read_feedback(
    *,
    session: SessionDep,
    feedback_id: int,
    current_user: CurrentUser,
) -> Any:
    """
    Get feedback by ID.
    Residents can only see their own feedbacks.
    """
    feedback = crud.get_feedback(session=session, feedback_id=feedback_id)
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")

    # Residents can only see their own feedbacks
    if current_user.role == UserRole.RESIDENT:
        if feedback.household_id != current_user.household_id:
            raise HTTPException(
                status_code=403,
                detail="Can only view feedback for your own household",
            )

    return feedback


@router.patch("/{feedback_id}", response_model=FeedbackPublic)
def update_feedback(
    *,
    session: SessionDep,
    feedback_id: int,
    feedback_in: FeedbackUpdate,
    current_user: CurrentUser,
) -> Any:
    """
    Update feedback.
    Admins can update any feedback.
    Residents can only update their own feedbacks (limited fields).
    """
    feedback = crud.get_feedback(session=session, feedback_id=feedback_id)
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")

    if current_user.role == UserRole.RESIDENT:
        # Residents can only update their own feedbacks
        if feedback.household_id != current_user.household_id:
            raise HTTPException(
                status_code=403,
                detail="Can only update feedback for your own household",
            )

        # Residents can only update limited fields
        allowed_fields = {"title", "content", "priority"}
        update_data = feedback_in.model_dump(exclude_unset=True)
        restricted_data = {k: v for k, v in update_data.items() if k in allowed_fields}

        if restricted_data != update_data:
            raise HTTPException(
                status_code=403,
                detail="Residents can only update title, content, and priority",
            )

    feedback = crud.update_feedback(
        session=session, db_feedback=feedback, feedback_in=feedback_in
    )
    return feedback


@router.delete("/{feedback_id}", response_model=Message)
def delete_feedback(
    *,
    session: SessionDep,
    feedback_id: int,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Delete feedback.
    Admin only.
    """
    feedback = crud.get_feedback(session=session, feedback_id=feedback_id)
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")

    success = crud.delete_feedback(session=session, feedback_id=feedback_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to delete feedback")

    return Message(message="Feedback deleted successfully")


# =============================================================================
# RESIDENT-SPECIFIC ENDPOINTS
# =============================================================================


@router.get("/me/history", response_model=FeedbacksPublic)
def read_my_feedback_history(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
) -> Any:
    """
    Get current user's feedback history.
    Resident only.
    """
    if current_user.role != UserRole.RESIDENT:
        raise HTTPException(
            status_code=403,
            detail="Only residents can access feedback history",
        )

    if not current_user.household_id:
        raise HTTPException(
            status_code=404,
            detail="No household associated with this user",
        )

    feedbacks, count = crud.get_feedbacks(
        session=session,
        skip=skip,
        limit=limit,
        household_id=current_user.household_id,
    )
    return FeedbacksPublic(data=feedbacks, count=count)


# =============================================================================
# ADMIN-SPECIFIC ENDPOINTS
# =============================================================================


@router.get("/admin/dashboard/stats")
def get_feedback_dashboard_stats(
    session: SessionDep,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Get feedback statistics for dashboard.
    Admin only.
    """
    from sqlmodel import func, select

    # Get total feedbacks
    total_feedbacks = session.exec(select(func.count()).select_from(Feedback)).one()

    # Get feedbacks by status
    status_stats = {}
    statuses = crud.get_feedback_statuses(session=session)
    for status in statuses:
        count = session.exec(
            select(func.count())
            .select_from(Feedback)
            .where(Feedback.status_id == status.status_id)
        ).one()
        status_stats[status.name] = count

    # Get feedbacks by category
    category_stats = {}
    categories = crud.get_feedback_categories(session=session)
    for category in categories:
        count = session.exec(
            select(func.count())
            .select_from(Feedback)
            .where(Feedback.category_id == category.category_id)
        ).one()
        category_stats[category.name] = count

    return {
        "total_feedbacks": total_feedbacks,
        "by_status": status_stats,
        "by_category": category_stats,
    }
