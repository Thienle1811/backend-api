"""
Notices Router - API Routes
"""
from typing import Any

from fastapi import APIRouter, Depends, Query

from app.core.deps import CurrentAdminUser, CurrentUser
from app.v1.features.notices.dependencies import get_notices_service
from app.v1.features.notices.models import (
    NoticeCreate,
    NoticePublic,
    NoticesPublic,
    NoticeUpdate,
    NotificationTargetCreate,
    NotificationTargetPublic,
)
from app.core.models import Message
from app.v1.features.notices.service import NoticesService

router = APIRouter(prefix="/notices", tags=["notices"])


# =============================================================================
# ADMIN NOTICE MANAGEMENT
# =============================================================================


@router.get("/admin/", response_model=NoticesPublic)
def read_notices_admin(
    current_user: CurrentAdminUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Retrieve all notices for admin management.
    Admin only.
    """
    return notices_service.get_notices_admin(skip=skip, limit=limit)


@router.post("/admin/", response_model=NoticePublic)
def create_notice(
    notice_in: NoticeCreate,
    current_user: CurrentAdminUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Create new notice.
    Admin only.
    """
    return notices_service.create_notice(
        notice_in=notice_in, created_by_user_id=current_user.user_id
    )


@router.get("/admin/{notice_id}", response_model=NoticePublic)
def read_notice_admin(
    notice_id: int,
    current_user: CurrentAdminUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Get notice by ID for admin.
    Admin only.
    """
    return notices_service.get_notice_admin(notice_id=notice_id)


@router.patch("/admin/{notice_id}", response_model=NoticePublic)
def update_notice(
    notice_id: int,
    notice_in: NoticeUpdate,
    current_user: CurrentAdminUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Update notice.
    Admin only.
    """
    return notices_service.update_notice(notice_id=notice_id, notice_in=notice_in)


@router.delete("/admin/{notice_id}", response_model=Message)
def delete_notice(
    notice_id: int,
    current_user: CurrentAdminUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Delete notice.
    Admin only.
    """
    return notices_service.delete_notice(notice_id=notice_id)


# =============================================================================
# NOTIFICATION TARGET MANAGEMENT
# =============================================================================


@router.post("/admin/{notice_id}/targets", response_model=NotificationTargetPublic)
def add_notification_target(
    notice_id: int,
    target_in: NotificationTargetCreate,
    current_user: CurrentAdminUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Add notification target to notice.
    Admin only.
    """
    return notices_service.add_notification_target(notice_id=notice_id, target_in=target_in)


@router.get("/admin/{notice_id}/targets", response_model=list[NotificationTargetPublic])
def get_notification_targets(
    notice_id: int,
    current_user: CurrentAdminUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Get notification targets for a notice.
    Admin only.
    """
    return notices_service.get_notification_targets(notice_id=notice_id)


@router.post("/admin/{notice_id}/broadcast")
def broadcast_notice_to_all_households(
    notice_id: int,
    current_user: CurrentAdminUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Broadcast notice to all active households.
    Admin only.
    """
    return notices_service.broadcast_notice_to_all_households(notice_id=notice_id)


# =============================================================================
# RESIDENT NOTICE VIEWING
# =============================================================================


@router.get("/buildings/{building_id}/notices/", response_model=NoticesPublic)
def read_notices_resident(
    building_id: int,
    current_user: CurrentUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Retrieve notices for current user's household in a specific building.
    Resident only.
    """
    return notices_service.get_notices_resident(
        building_id=building_id, current_user=current_user, skip=skip, limit=limit
    )


@router.get("/buildings/{building_id}/notices/{notice_id}", response_model=NoticePublic)
def read_notice_resident(
    building_id: int,
    notice_id: int,
    current_user: CurrentUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Get notice by ID for resident in a specific building.
    Resident only.
    """
    return notices_service.get_notice_resident(
        building_id=building_id, notice_id=notice_id, current_user=current_user
    )


@router.post("/buildings/{building_id}/notices/{notice_id}/mark-read", response_model=Message)
def mark_notice_as_read(
    building_id: int,
    notice_id: int,
    current_user: CurrentUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Mark notice as read by current user's household in a specific building.
    Resident only.
    """
    return notices_service.mark_notice_as_read(
        building_id=building_id, notice_id=notice_id, current_user=current_user
    )


# =============================================================================
# NOTICE STATISTICS
# =============================================================================


@router.get("/admin/{notice_id}/stats")
def get_notice_statistics(
    notice_id: int,
    current_user: CurrentAdminUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Get notice delivery and read statistics.
    Admin only.
    """
    return notices_service.get_notice_statistics(notice_id=notice_id)


@router.get("/buildings/{building_id}/notices", response_model=NoticesPublic)
def get_notices_by_building(
    building_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Get notices for a specific building.
    """
    return notices_service.get_notices_by_building(building_id=building_id, skip=skip, limit=limit)


@router.post("/admin/buildings/{building_id}/broadcast")
def broadcast_notice_to_building(
    building_id: int,
    notice_in: NoticeCreate,
    current_user: CurrentAdminUser,
    notices_service: NoticesService = Depends(get_notices_service),
) -> Any:
    """
    Broadcast notice to all households in a specific building.
    Admin only.
    """
    return notices_service.broadcast_notice_to_building(
        building_id=building_id, 
        notice_in=notice_in, 
        created_by_user_id=current_user.user_id
    )
