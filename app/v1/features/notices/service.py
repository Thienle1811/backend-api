"""
Notices Service - Business Logic Layer
"""
from typing import Dict, Any

from fastapi import HTTPException

from app.v1.features.auth.models import User
from app.core.models import UserRole
from app.v1.features.notices.repository import NoticesRepository
from app.v1.features.notices.models import (
    NoticeCreate,
    NoticeUpdate,
    NoticesPublic,
    NotificationTargetCreate,
    NotificationTargetPublic,
)
from app.core.models import Message


class NoticesService:
    def __init__(self, repository: NoticesRepository):
        self.repository = repository

    def get_notices_admin(self, skip: int = 0, limit: int = 100) -> NoticesPublic:
        """Get all notices for admin management"""
        notices, count = self.repository.get_notices(skip=skip, limit=limit)
        return NoticesPublic(data=notices, count=count)

    def create_notice(self, notice_in: NoticeCreate, created_by_user_id: int) -> dict:
        """Create new notice"""
        return self.repository.create_notice(
            notice_in=notice_in, created_by_user_id=created_by_user_id
        )

    def get_notice_admin(self, notice_id: int) -> dict:
        """Get notice by ID for admin"""
        notice = self.repository.get_notice(notice_id=notice_id)
        if not notice:
            raise HTTPException(status_code=404, detail="Không tìm thấy thông báo")
        return notice

    def update_notice(self, notice_id: int, notice_in: NoticeUpdate) -> dict:
        """Update notice"""
        notice = self.repository.get_notice(notice_id=notice_id)
        if not notice:
            raise HTTPException(status_code=404, detail="Không tìm thấy thông báo")

        return self.repository.update_notice(db_notice=notice, notice_in=notice_in)

    def delete_notice(self, notice_id: int) -> Message:
        """Delete notice"""
        notice = self.repository.get_notice(notice_id=notice_id)
        if not notice:
            raise HTTPException(status_code=404, detail="Không tìm thấy thông báo")

        success = self.repository.delete_notice(notice_id=notice_id)
        if not success:
            raise HTTPException(status_code=400, detail="Không thể xóa thông báo")

        return Message(message="Notice deleted successfully")

    def add_notification_target(self, notice_id: int, target_in: NotificationTargetCreate) -> dict:
        """Add notification target to notice"""
        # Verify notice exists
        notice = self.repository.get_notice(notice_id=notice_id)
        if not notice:
            raise HTTPException(status_code=404, detail="Không tìm thấy thông báo")

        # Set notice_id from URL
        target_data = target_in.model_dump()
        target_data["notice_id"] = notice_id

        # Auto-populate building_id from household if not provided
        if not target_data.get("building_id") and target_data.get("household_id"):
            from app.v1.features.households.models import Household
            household = self.repository.session.get(Household, target_data["household_id"])
            if household:
                target_data["building_id"] = household.building_id
            else:
                raise HTTPException(
                    status_code=400,
                    detail="Không tìm thấy hộ gia đình"
                )

        return self.repository.create_notification_target(
            target_in=NotificationTargetCreate(**target_data)
        )

    def get_notification_targets(self, notice_id: int) -> list[NotificationTargetPublic]:
        """Get notification targets for a notice"""
        targets = self.repository.get_notification_targets_by_notice(notice_id=notice_id)
        return targets

    def broadcast_notice_to_all_households(self, notice_id: int) -> Dict[str, Any]:
        """Broadcast notice to all active households"""
        from sqlmodel import select
        from app.v1.features.households.models import Household

        # Verify notice exists
        notice = self.repository.get_notice(notice_id=notice_id)
        if not notice:
            raise HTTPException(status_code=404, detail="Không tìm thấy thông báo")

        # Get all active households
        households = self.repository.session.exec(
            select(Household).where(Household.status == "active")
        ).all()

        # Create notification targets for all households
        created_targets = []
        for household in households:
            target_data = {
                "notice_id": notice_id,
                "household_id": household.household_id,
                "building_id": household.building_id,
                "delivered_at": None,
                "read_at": None,
            }
            target = self.repository.create_notification_target(
                target_in=NotificationTargetCreate(**target_data)
            )
            created_targets.append(target)

        return {
            "message": f"Notice broadcasted to {len(created_targets)} households",
            "targets_created": len(created_targets),
        }

    def get_notices_resident(self, building_id: int, current_user: User, skip: int = 0, limit: int = 100) -> NoticesPublic:
        """Get notices for current user's household in a specific building"""
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f"🔍 Getting notices for user: {current_user.username} (ID: {current_user.user_id})")
        logger.info(f"📊 User role: {current_user.role}")
        logger.info(f"🏠 User household_id: {current_user.household_id}")
        logger.info(f"🏢 User building_id: {current_user.building_id}")
        logger.info(f"🏢 Requested building_id: {building_id}")
        
        if current_user.role != UserRole.RESIDENT:
            logger.warning(f"❌ Access denied: User {current_user.username} has role {current_user.role}, expected RESIDENT")
            raise HTTPException(
                status_code=403,
                detail="Chỉ cư dân mới có thể truy cập thông báo",
            )

        if not current_user.household_id:
            logger.warning(f"❌ No household_id: User {current_user.username} has no household_id")
            raise HTTPException(
                status_code=404,
                detail="Không có hộ gia đình nào được liên kết với người dùng này",
            )

        # Validate building_id matches user's building
        if current_user.building_id != building_id:
            logger.warning(f"❌ Building access denied: User {current_user.username} (building_id: {current_user.building_id}) tried to access building {building_id}")
            raise HTTPException(
                status_code=403,
                detail="Không có quyền truy cập thông báo của tòa nhà này",
            )
        
        logger.info(f"✅ Building access granted for user: {current_user.username}")
        logger.info(f"🔍 Fetching notices for household_id: {current_user.household_id}")

        notices, count = self.repository.get_notices_for_household(
            household_id=current_user.household_id, skip=skip, limit=limit
        )
        
        logger.info(f"✅ Found {count} notices for household {current_user.household_id}")
        return NoticesPublic(data=notices, count=count)

    def get_notice_resident(self, building_id: int, notice_id: int, current_user: User) -> dict:
        """Get notice by ID for resident in a specific building"""
        if current_user.role != UserRole.RESIDENT:
            raise HTTPException(
                status_code=403,
                detail="Chỉ cư dân mới có thể truy cập thông báo",
            )

        if not current_user.household_id:
            raise HTTPException(
                status_code=404,
                detail="Không có hộ gia đình nào được liên kết với người dùng này",
            )

        # Validate building_id matches user's building
        if current_user.building_id != building_id:
            raise HTTPException(
                status_code=403,
                detail="Không có quyền truy cập thông báo của tòa nhà này",
            )

        # Verify notice exists and is targeted to user's household
        notice = self.repository.get_notice(notice_id=notice_id)
        if not notice:
            raise HTTPException(status_code=404, detail="Không tìm thấy thông báo")

        # Check if notice is targeted to user's household
        if not self.repository.is_notice_targeted_to_household(
            notice_id=notice_id, household_id=current_user.household_id
        ):
            raise HTTPException(
                status_code=403,
                detail="Thông báo không được gửi đến hộ gia đình của bạn",
            )

        return notice

    def mark_notice_as_read(self, building_id: int, notice_id: int, current_user: User) -> Message:
        """Mark notice as read by current user's household in a specific building"""
        if current_user.role != UserRole.RESIDENT:
            raise HTTPException(
                status_code=403,
                detail="Chỉ cư dân mới có thể đánh dấu thông báo đã đọc",
            )

        if not current_user.household_id:
            raise HTTPException(
                status_code=404,
                detail="Không có hộ gia đình nào được liên kết với người dùng này",
            )

        # Validate building_id matches user's building
        if current_user.building_id != building_id:
            raise HTTPException(
                status_code=403,
                detail="Không có quyền truy cập thông báo của tòa nhà này",
            )

        success = self.repository.mark_notice_as_read(
            notice_id=notice_id, household_id=current_user.household_id
        )

        if not success:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy thông báo hoặc thông báo không được gửi đến hộ gia đình của bạn",
            )

        return Message(message="Notice marked as read")

    def get_notice_statistics(self, notice_id: int) -> Dict[str, Any]:
        """Get notice delivery and read statistics"""
        # Verify notice exists
        notice = self.repository.get_notice(notice_id=notice_id)
        if not notice:
            raise HTTPException(status_code=404, detail="Không tìm thấy thông báo")

        return self.repository.get_notice_statistics(notice_id=notice_id)

    def get_notices_by_building(self, building_id: int, skip: int, limit: int) -> NoticesPublic:
        """Get notices for a specific building"""
        notices, count = self.repository.get_notices_by_building(building_id=building_id, skip=skip, limit=limit)
        return NoticesPublic(data=notices, count=count)

    def broadcast_notice_to_building(self, building_id: int, notice_in: NoticeCreate, created_by_user_id: int) -> Dict[str, Any]:
        """Broadcast notice to all households in a specific building"""
        from sqlmodel import select
        from app.v1.features.households.models import Household

        # Create the notice first
        notice = self.repository.create_notice(
            notice_in=notice_in, created_by_user_id=created_by_user_id
        )

        # Get all active households in the building
        households = self.repository.session.exec(
            select(Household).where(
                Household.building_id == building_id,
                Household.status == "active"
            )
        ).all()

        # Create notification targets for all households in the building
        created_targets = []
        for household in households:
            target_data = {
                "notice_id": notice.notice_id,
                "household_id": household.household_id,
                "building_id": household.building_id,
                "delivered_at": None,
                "read_at": None,
            }
            target = self.repository.create_notification_target(
                target_in=NotificationTargetCreate(**target_data)
            )
            created_targets.append(target)

        return {
            "message": f"Notice broadcasted to {len(created_targets)} households in building {building_id}",
            "targets_created": len(created_targets),
            "notice_id": notice.notice_id,
        }
