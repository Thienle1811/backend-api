"""
Feedbacks Router - API Routes
"""
from typing import Any

from fastapi import APIRouter, Depends, Query

from app.core.deps import CurrentAdminUser, CurrentUser
from app.v1.features.feedbacks.dependencies import get_feedbacks_service
from app.v1.features.feedbacks.models import (
    FeedbackCreate,
    FeedbackPublic,
    FeedbacksPublic,
    FeedbackUpdate,
    FeedbackStatusUpdate,
    FeedbackCategoryCreate,
    FeedbackCategoryUpdate,
    FeedbackCategoryPublic,
    FeedbackStatusCreate,
    FeedbackStatusPublic,
)
from app.core.models import Message
from app.v1.features.feedbacks.service import FeedbacksService

router = APIRouter(prefix="/feedbacks", tags=["feedbacks"])


# =============================================================================
# FEEDBACK CATEGORIES
# =============================================================================


@router.get("/categories", response_model=list[FeedbackCategoryPublic])
def read_feedback_categories(
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service)
) -> Any:
    """
    Get all feedback categories.
    Public endpoint.
    """
    return feedbacks_service.get_feedback_categories()


@router.post("/categories", response_model=FeedbackCategoryPublic)
def create_feedback_category(
    category_in: FeedbackCategoryCreate,
    current_user: CurrentAdminUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Create feedback category.
    Admin only.
    """
    return feedbacks_service.create_feedback_category(category_in=category_in)


@router.patch("/categories/{category_id}", response_model=FeedbackCategoryPublic)
def update_feedback_category(
    category_id: int,
    category_in: FeedbackCategoryUpdate,
    current_user: CurrentAdminUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Update feedback category.
    Admin only.
    """
    return feedbacks_service.update_feedback_category(
        category_id=category_id, category_in=category_in, current_user=current_user
    )


@router.delete("/categories/{category_id}", response_model=Message)
def delete_feedback_category(
    category_id: int,
    current_user: CurrentAdminUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Delete feedback category.
    Admin only.
    Cannot delete categories that are being used by feedbacks.
    """
    return feedbacks_service.delete_feedback_category(
        category_id=category_id, current_user=current_user
    )


# =============================================================================
# FEEDBACK STATUSES
# =============================================================================


@router.get("/statuses", response_model=list[FeedbackStatusPublic])
def read_feedback_statuses(
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service)
) -> Any:
    """
    Get all feedback statuses.
    Public endpoint.
    """
    return feedbacks_service.get_feedback_statuses()


@router.post("/statuses", response_model=FeedbackStatusPublic)
def create_feedback_status(
    status_in: FeedbackStatusCreate,
    current_user: CurrentAdminUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Create feedback status.
    Admin only.
    """
    return feedbacks_service.create_feedback_status(status_in=status_in)


@router.delete("/statuses/{status_id}", response_model=Message)
def delete_feedback_status(
    status_id: int,
    current_user: CurrentAdminUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Delete feedback status.
    Admin only.
    """
    return feedbacks_service.delete_feedback_status(
        status_id=status_id, current_user=current_user
    )


# =============================================================================
# FEEDBACKS
# =============================================================================


@router.get("/", response_model=FeedbacksPublic)
def read_feedbacks(
    current_user: CurrentAdminUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    household_id: int | None = Query(None, description="Filter by household"),
    building_id: int | None = Query(None, description="Filter by building"),
    status_id: int | None = Query(None, description="Filter by status"),
    category_id: int | None = Query(None, description="Filter by category"),
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Retrieve feedbacks with optional filtering.
    Admin only.
    """
    return feedbacks_service.get_feedbacks(
        skip=skip, limit=limit, household_id=household_id,
        building_id=building_id, status_id=status_id, category_id=category_id
    )


@router.post("/buildings/{building_id}/feedbacks/", response_model=FeedbackPublic)
def create_feedback(
    building_id: int,
    feedback_in: FeedbackCreate,
    current_user: CurrentUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Create new feedback for a specific building.
    Residents can create feedback for their household.
    """
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info("🔍 Feedback creation request received")
    logger.info("📊 Building ID from URL: %s", building_id)
    logger.info("👤 Current user: %s (ID: %s)", current_user.username, current_user.user_id)
    logger.info("📝 Feedback data received:")
    logger.info(f"   - title: {getattr(feedback_in, 'title', 'NOT_PROVIDED')}")
    logger.info(f"   - content: {getattr(feedback_in, 'content', 'NOT_PROVIDED')}")
    logger.info(f"   - category_id: {getattr(feedback_in, 'category_id', 'NOT_PROVIDED')}")
    logger.info(f"   - household_id: {getattr(feedback_in, 'household_id', 'NOT_PROVIDED')}")
    logger.info(f"   - building_id: {getattr(feedback_in, 'building_id', 'NOT_PROVIDED')}")
    logger.info(f"   - priority: {getattr(feedback_in, 'priority', 'NOT_PROVIDED')}")
    
    try:
        result = feedbacks_service.create_feedback(
            building_id=building_id, feedback_in=feedback_in, current_user=current_user
        )
        logger.info("✅ Feedback created successfully")
        return result
    except Exception as e:
        logger.error(f"❌ Error creating feedback: {str(e)}")
        logger.error(f"❌ Error type: {type(e).__name__}")
        raise


@router.get("/buildings/{building_id}/feedbacks/{feedback_id}", response_model=FeedbackPublic)
def read_feedback(
    building_id: int,
    feedback_id: int,
    current_user: CurrentUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Get feedback by ID for a specific building.
    Residents can only see their own feedbacks.
    """
    return feedbacks_service.get_feedback(
        building_id=building_id, feedback_id=feedback_id, current_user=current_user
    )


@router.patch("/buildings/{building_id}/feedbacks/{feedback_id}", response_model=FeedbackPublic)
def update_feedback(
    building_id: int,
    feedback_id: int,
    feedback_in: FeedbackUpdate,
    current_user: CurrentUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Update feedback for a specific building.
    Admins can update any feedback.
    Residents can only update their own feedbacks (limited fields).
    """
    return feedbacks_service.update_feedback(
        building_id=building_id, feedback_id=feedback_id, feedback_in=feedback_in, current_user=current_user
    )


@router.patch("/{feedback_id}/status", response_model=FeedbackPublic)
def update_feedback_status(
    feedback_id: int,
    status_in: FeedbackStatusUpdate,
    current_user: CurrentAdminUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Update feedback status.
    Admin only.
    """
    return feedbacks_service.update_feedback_status(
        feedback_id=feedback_id, status_in=status_in, current_user=current_user
    )


@router.delete("/{feedback_id}", response_model=Message)
def delete_feedback(
    feedback_id: int,
    current_user: CurrentAdminUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Delete feedback.
    Admin only.
    """
    return feedbacks_service.delete_feedback(feedback_id=feedback_id)


# =============================================================================
# RESIDENT-SPECIFIC ENDPOINTS
# =============================================================================


@router.get("/me/history", response_model=FeedbacksPublic)
def read_my_feedback_history(
    current_user: CurrentUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Get current user's feedback history.
    Resident only.
    """
    return feedbacks_service.get_my_feedback_history(
        current_user=current_user, skip=skip, limit=limit
    )


# =============================================================================
# ADMIN-SPECIFIC ENDPOINTS
# =============================================================================


@router.get("/buildings/{building_id}/feedbacks", response_model=FeedbacksPublic)
def get_feedbacks_by_building(
    building_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Get feedbacks filtered by building_id.
    """
    return feedbacks_service.get_feedbacks_by_building(building_id=building_id, skip=skip, limit=limit)


@router.get("/buildings/{building_id}/households/{household_id}/feedbacks", response_model=FeedbacksPublic)
def get_feedbacks_by_building_and_household(
    building_id: int,
    household_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Get feedbacks filtered by building and household.
    """
    return feedbacks_service.get_feedbacks_by_building_and_household(
        building_id=building_id, 
        household_id=household_id, 
        skip=skip, 
        limit=limit
    )


@router.get("/admin/dashboard/stats")
def get_feedback_dashboard_stats(
    current_user: CurrentAdminUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Get feedback statistics for admin dashboard.
    Returns global stats across all buildings.
    Admin only.
    """
    return feedbacks_service.get_feedback_dashboard_stats()


@router.get("/buildings/{building_id}/dashboard/stats")
def get_building_feedback_dashboard_stats(
    building_id: int,
    current_user: CurrentAdminUser,
    feedbacks_service: FeedbacksService = Depends(get_feedbacks_service),
) -> Any:
    """
    Get feedback statistics for a specific building dashboard.
    Admin only.
    """
    return feedbacks_service.get_feedback_dashboard_stats_by_building(building_id)
