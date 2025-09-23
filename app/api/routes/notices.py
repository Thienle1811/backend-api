from typing import Any

from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select

from app import crud
from app.api.deps import CurrentAdminUser, CurrentUser, SessionDep
from app.models import (
    Message,
    Notice,
    NoticeCreate,
    NoticePublic,
    NoticesPublic,
    NoticeUpdate,
    NotificationTarget,
    NotificationTargetCreate,
    NotificationTargetPublic,
    UserRole,
)

router = APIRouter(prefix="/notices", tags=["notices"])


# =============================================================================
# ADMIN NOTICE MANAGEMENT
# =============================================================================


@router.get("/admin/", response_model=NoticesPublic)
def read_notices_admin(
    session: SessionDep,
    current_user: CurrentAdminUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
) -> Any:
    """
    Retrieve all notices for admin management.
    Admin only.
    """
    notices, count = crud.get_notices(session=session, skip=skip, limit=limit)
    return NoticesPublic(data=notices, count=count)


@router.post("/admin/", response_model=NoticePublic)
def create_notice(
    *,
    session: SessionDep,
    notice_in: NoticeCreate,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Create new notice.
    Admin only.
    """
    notice = crud.create_notice(
        session=session,
        notice_in=notice_in,
        created_by_user_id=current_user.user_id,
    )
    return notice


@router.get("/admin/{notice_id}", response_model=NoticePublic)
def read_notice_admin(
    *,
    session: SessionDep,
    notice_id: int,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Get notice by ID for admin.
    Admin only.
    """
    notice = crud.get_notice(session=session, notice_id=notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")
    return notice


@router.patch("/admin/{notice_id}", response_model=NoticePublic)
def update_notice(
    *,
    session: SessionDep,
    notice_id: int,
    notice_in: NoticeUpdate,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Update notice.
    Admin only.
    """
    notice = crud.get_notice(session=session, notice_id=notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    notice = crud.update_notice(session=session, db_notice=notice, notice_in=notice_in)
    return notice


@router.delete("/admin/{notice_id}", response_model=Message)
def delete_notice(
    *,
    session: SessionDep,
    notice_id: int,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Delete notice.
    Admin only.
    """
    notice = crud.get_notice(session=session, notice_id=notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    success = crud.delete_notice(session=session, notice_id=notice_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to delete notice")

    return Message(message="Notice deleted successfully")


# =============================================================================
# NOTIFICATION TARGET MANAGEMENT
# =============================================================================


@router.post("/admin/{notice_id}/targets", response_model=NotificationTargetPublic)
def add_notification_target(
    *,
    session: SessionDep,
    notice_id: int,
    target_in: NotificationTargetCreate,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Add notification target to notice.
    Admin only.
    """
    # Verify notice exists
    notice = crud.get_notice(session=session, notice_id=notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    # Set notice_id from URL
    target_data = target_in.model_dump()
    target_data["notice_id"] = notice_id

    target = crud.create_notification_target(
        session=session,
        target_in=NotificationTargetCreate(**target_data),
    )
    return target


@router.get("/admin/{notice_id}/targets", response_model=list[NotificationTargetPublic])
def get_notification_targets(
    *,
    session: SessionDep,
    notice_id: int,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Get notification targets for a notice.
    Admin only.
    """
    targets = crud.get_notification_targets_by_notice(
        session=session, notice_id=notice_id
    )
    return targets


@router.post("/admin/{notice_id}/broadcast")
def broadcast_notice_to_all_households(
    *,
    session: SessionDep,
    notice_id: int,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Broadcast notice to all active households.
    Admin only.
    """
    from sqlmodel import select

    # Verify notice exists
    notice = crud.get_notice(session=session, notice_id=notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    # Get all active households
    households = session.exec(
        select(crud.Household).where(crud.Household.status == "active")
    ).all()

    # Create notification targets for all households
    created_targets = []
    for household in households:
        target_data = {
            "notice_id": notice_id,
            "household_id": household.household_id,
            "delivered_at": None,
            "read_at": None,
        }
        target = crud.create_notification_target(
            session=session,
            target_in=NotificationTargetCreate(**target_data),
        )
        created_targets.append(target)

    return {
        "message": f"Notice broadcasted to {len(created_targets)} households",
        "targets_created": len(created_targets),
    }


# =============================================================================
# RESIDENT NOTICE VIEWING
# =============================================================================


@router.get("/", response_model=NoticesPublic)
def read_notices_resident(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
) -> Any:
    """
    Retrieve notices for current user's household.
    Resident only.
    """
    if current_user.role != UserRole.RESIDENT:
        raise HTTPException(
            status_code=403,
            detail="Only residents can access notices",
        )

    if not current_user.household_id:
        raise HTTPException(
            status_code=404,
            detail="No household associated with this user",
        )

    # Get notices targeted to user's household
    from sqlmodel import func, select

    # Get notice IDs targeted to user's household
    target_notice_ids = session.exec(
        select(NotificationTarget.notice_id).where(
            NotificationTarget.household_id == current_user.household_id
        )
    ).all()

    if not target_notice_ids:
        return NoticesPublic(data=[], count=0)

    # Get notices ordered by newest first
    statement = (
        select(Notice)
        .where(Notice.notice_id.in_(target_notice_ids))
        .order_by(Notice.created_at.desc())
    )
    count_statement = (
        select(func.count())
        .select_from(Notice)
        .where(Notice.notice_id.in_(target_notice_ids))
    )

    count = session.exec(count_statement).one()
    notices = session.exec(statement.offset(skip).limit(limit)).all()

    return NoticesPublic(data=notices, count=count)


@router.get("/{notice_id}", response_model=NoticePublic)
def read_notice_resident(
    *,
    session: SessionDep,
    notice_id: int,
    current_user: CurrentUser,
) -> Any:
    """
    Get notice by ID for resident.
    Resident only.
    """
    if current_user.role != UserRole.RESIDENT:
        raise HTTPException(
            status_code=403,
            detail="Only residents can access notices",
        )

    if not current_user.household_id:
        raise HTTPException(
            status_code=404,
            detail="No household associated with this user",
        )

    # Verify notice exists and is targeted to user's household
    notice = crud.get_notice(session=session, notice_id=notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    # Check if notice is targeted to user's household
    target = session.exec(
        select(NotificationTarget).where(
            NotificationTarget.notice_id == notice_id,
            NotificationTarget.household_id == current_user.household_id,
        )
    ).first()

    if not target:
        raise HTTPException(
            status_code=403,
            detail="Notice not targeted to your household",
        )

    return notice


@router.post("/{notice_id}/mark-read", response_model=Message)
def mark_notice_as_read(
    *,
    session: SessionDep,
    notice_id: int,
    current_user: CurrentUser,
) -> Any:
    """
    Mark notice as read by current user's household.
    Resident only.
    """
    if current_user.role != UserRole.RESIDENT:
        raise HTTPException(
            status_code=403,
            detail="Only residents can mark notices as read",
        )

    if not current_user.household_id:
        raise HTTPException(
            status_code=404,
            detail="No household associated with this user",
        )

    success = crud.mark_notice_as_read(
        session=session,
        notice_id=notice_id,
        household_id=current_user.household_id,
    )

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Notice not found or not targeted to your household",
        )

    return Message(message="Notice marked as read")


# =============================================================================
# NOTICE STATISTICS
# =============================================================================


@router.get("/admin/{notice_id}/stats")
def get_notice_statistics(
    *,
    session: SessionDep,
    notice_id: int,
    current_user: CurrentAdminUser,
) -> Any:
    """
    Get notice delivery and read statistics.
    Admin only.
    """
    from sqlmodel import func, select

    # Verify notice exists
    notice = crud.get_notice(session=session, notice_id=notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    # Get total targets
    total_targets = session.exec(
        select(func.count())
        .select_from(NotificationTarget)
        .where(NotificationTarget.notice_id == notice_id)
    ).one()

    # Get delivered count
    delivered_count = session.exec(
        select(func.count())
        .select_from(NotificationTarget)
        .where(
            NotificationTarget.notice_id == notice_id,
            NotificationTarget.delivered_at.is_not(None),
        )
    ).one()

    # Get read count
    read_count = session.exec(
        select(func.count())
        .select_from(NotificationTarget)
        .where(
            NotificationTarget.notice_id == notice_id,
            NotificationTarget.read_at.is_not(None),
        )
    ).one()

    return {
        "notice_id": notice_id,
        "total_targets": total_targets,
        "delivered": delivered_count,
        "read": read_count,
        "delivery_rate": (delivered_count / total_targets * 100)
        if total_targets > 0
        else 0,
        "read_rate": (read_count / total_targets * 100) if total_targets > 0 else 0,
    }
