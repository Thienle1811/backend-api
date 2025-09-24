"""
Notices Repository - Data Access Layer
"""
from typing import Optional, Tuple

from sqlmodel import Session, select, func

from app.v1.features.notices.models import (
    Notice,
    NoticeCreate,
    NoticeUpdate,
    NotificationTarget,
    NotificationTargetCreate,
)


class NoticesRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_notice(self, notice_in: NoticeCreate, created_by_user_id: int) -> Notice:
        """Create a new notice"""
        db_notice = Notice.model_validate(
            notice_in, update={"created_by_user_id": created_by_user_id}
        )
        self.session.add(db_notice)
        self.session.commit()
        self.session.refresh(db_notice)
        return db_notice

    def get_notice(self, notice_id: int) -> Optional[Notice]:
        """Get notice by ID"""
        return self.session.get(Notice, notice_id)

    def get_notices(self, skip: int = 0, limit: int = 100) -> Tuple[list[Notice], int]:
        """Get notices ordered by newest first"""
        statement = select(Notice).order_by(Notice.created_at.desc())
        count_statement = select(func.count()).select_from(Notice)

        count = self.session.exec(count_statement).one()
        notices = self.session.exec(statement.offset(skip).limit(limit)).all()

        return notices, count

    def update_notice(self, db_notice: Notice, notice_in: NoticeUpdate) -> Notice:
        """Update notice"""
        notice_data = notice_in.model_dump(exclude_unset=True)
        db_notice.sqlmodel_update(notice_data)
        self.session.add(db_notice)
        self.session.commit()
        self.session.refresh(db_notice)
        return db_notice

    def delete_notice(self, notice_id: int) -> bool:
        """Delete notice"""
        notice = self.session.get(Notice, notice_id)
        if not notice:
            return False
        self.session.delete(notice)
        self.session.commit()
        return True

    def create_notification_target(self, target_in: NotificationTargetCreate) -> NotificationTarget:
        """Create notification target"""
        db_target = NotificationTarget.model_validate(target_in)
        self.session.add(db_target)
        self.session.commit()
        self.session.refresh(db_target)
        return db_target

    def get_notification_targets_by_notice(self, notice_id: int) -> list[NotificationTarget]:
        """Get notification targets for a notice"""
        statement = select(NotificationTarget).where(
            NotificationTarget.notice_id == notice_id
        )
        return self.session.exec(statement).all()

    def get_notification_targets_by_household(self, household_id: int) -> list[NotificationTarget]:
        """Get notification targets for a household"""
        statement = select(NotificationTarget).where(
            NotificationTarget.household_id == household_id
        )
        return self.session.exec(statement).all()

    def mark_notice_as_read(self, notice_id: int, household_id: int) -> bool:
        """Mark notice as read by household"""
        target = self.session.exec(
            select(NotificationTarget).where(
                NotificationTarget.notice_id == notice_id,
                NotificationTarget.household_id == household_id,
            )
        ).first()

        if not target:
            return False

        target.read_at = func.now()
        self.session.add(target)
        self.session.commit()
        return True

    def get_notices_for_household(self, household_id: int, skip: int = 0, limit: int = 100) -> Tuple[list[Notice], int]:
        """Get notices targeted to a specific household"""
        # Get notice IDs targeted to household
        target_notice_ids = self.session.exec(
            select(NotificationTarget.notice_id).where(
                NotificationTarget.household_id == household_id
            )
        ).all()

        if not target_notice_ids:
            return [], 0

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

        count = self.session.exec(count_statement).one()
        notices = self.session.exec(statement.offset(skip).limit(limit)).all()

        return notices, count

    def is_notice_targeted_to_household(self, notice_id: int, household_id: int) -> bool:
        """Check if notice is targeted to household"""
        target = self.session.exec(
            select(NotificationTarget).where(
                NotificationTarget.notice_id == notice_id,
                NotificationTarget.household_id == household_id,
            )
        ).first()
        return target is not None

    def get_notice_statistics(self, notice_id: int) -> dict:
        """Get notice delivery and read statistics"""
        # Get total targets
        total_targets = self.session.exec(
            select(func.count())
            .select_from(NotificationTarget)
            .where(NotificationTarget.notice_id == notice_id)
        ).one()

        # Get delivered count
        delivered_count = self.session.exec(
            select(func.count())
            .select_from(NotificationTarget)
            .where(
                NotificationTarget.notice_id == notice_id,
                NotificationTarget.delivered_at.is_not(None),
            )
        ).one()

        # Get read count
        read_count = self.session.exec(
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
            "delivery_rate": (delivered_count / total_targets * 100) if total_targets > 0 else 0,
            "read_rate": (read_count / total_targets * 100) if total_targets > 0 else 0,
        }
