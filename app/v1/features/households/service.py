"""
Households Service - Business Logic Layer
"""
from typing import Optional

from fastapi import HTTPException

from app.v1.features.auth.models import User
from app.core.models import UserRole
from app.v1.features.households.repository import HouseholdsRepository
from app.v1.features.households.models import (
    HouseholdCreate, 
    HouseholdUpdate, 
    HouseholdsPublic,
    HouseholdPublic
)
from app.core.models import Message


class HouseholdsService:
    def __init__(self, repository: HouseholdsRepository):
        import logging
        logger = logging.getLogger(__name__)
        logger.info("🏠 HouseholdsService initialized")
        self.repository = repository

    def get_households(
        self,
        skip: int = 0,
        limit: int = 100,
        building: Optional[str] = None,
        building_id: Optional[int] = None,
        status: Optional[str] = None,
    ) -> HouseholdsPublic:
        """Get households with optional filtering"""
        households, count = self.repository.get_households(
            skip=skip, limit=limit, building=building, building_id=building_id, status=status
        )
        # Convert Household objects to HouseholdPublic objects
        household_publics = [self._convert_to_public(household) for household in households]
        return HouseholdsPublic(data=household_publics, count=count)

    def create_household(self, household_in: HouseholdCreate) -> dict:
        """Create new household"""
        # Check if household code already exists
        existing_household = self.repository.get_household_by_code(code=household_in.code)
        if existing_household:
            raise HTTPException(
                status_code=400,
                detail="Hộ gia đình với mã này đã tồn tại",
            )

        household = self.repository.create_household(household_in=household_in)
        return self._convert_to_public(household)

    def get_household_by_building_and_id(self, building_id: int, household_id: int) -> dict:
        """Get household by building ID and household ID"""
        household = self.repository.get_household_by_building_and_id(
            building_id=building_id, household_id=household_id
        )
        if not household:
            raise HTTPException(status_code=404, detail="Không tìm thấy hộ gia đình")
        return self._convert_to_public(household)

    def get_household(self, household_id: int) -> dict:
        """Get household by ID"""
        household = self.repository.get_household(household_id=household_id)
        if not household:
            raise HTTPException(status_code=404, detail="Không tìm thấy hộ gia đình")
        return self._convert_to_public(household)

    def update_household_by_building_and_id(self, building_id: int, household_id: int, household_in: HouseholdUpdate) -> dict:
        """Update household by building ID and household ID"""
        household = self.repository.get_household_by_building_and_id(
            building_id=building_id, household_id=household_id
        )
        if not household:
            raise HTTPException(status_code=404, detail="Không tìm thấy hộ gia đình")

        # Check if new code conflicts with existing household
        if household_in.code and household_in.code != household.code:
            existing_household = self.repository.get_household_by_code(code=household_in.code)
            if existing_household:
                raise HTTPException(
                    status_code=400,
                    detail="Hộ gia đình với mã này đã tồn tại",
                )

        updated_household = self.repository.update_household(db_household=household, household_in=household_in)
        return self._convert_to_public(updated_household)

    def update_household(self, household_id: int, household_in: HouseholdUpdate) -> dict:
        """Update household"""
        household = self.repository.get_household(household_id=household_id)
        if not household:
            raise HTTPException(status_code=404, detail="Không tìm thấy hộ gia đình")

        # Check if new code conflicts with existing household
        if household_in.code and household_in.code != household.code:
            existing_household = self.repository.get_household_by_code(code=household_in.code)
            if existing_household:
                raise HTTPException(
                    status_code=400,
                    detail="Hộ gia đình với mã này đã tồn tại",
                )

        updated_household = self.repository.update_household(db_household=household, household_in=household_in)
        return self._convert_to_public(updated_household)

    def delete_household_by_building_and_id(self, building_id: int, household_id: int) -> Message:
        """Delete household by building ID and household ID"""
        household = self.repository.get_household_by_building_and_id(
            building_id=building_id, household_id=household_id
        )
        if not household:
            raise HTTPException(status_code=404, detail="Không tìm thấy hộ gia đình")

        # Check if household has residents
        if household.residents:
            raise HTTPException(
                status_code=400,
                detail="Không thể xóa hộ gia đình có cư dân. Vui lòng xóa cư dân trước.",
            )

        success = self.repository.delete_household(household_id=household_id)
        if not success:
            raise HTTPException(status_code=400, detail="Không thể xóa hộ gia đình")

        return Message(message="Household deleted successfully")

    def delete_household(self, household_id: int) -> Message:
        """Delete household"""
        household = self.repository.get_household(household_id=household_id)
        if not household:
            raise HTTPException(status_code=404, detail="Không tìm thấy hộ gia đình")

        # Check if household has residents
        if household.residents:
            raise HTTPException(
                status_code=400,
                detail="Không thể xóa hộ gia đình có cư dân. Vui lòng xóa cư dân trước.",
            )

        success = self.repository.delete_household(household_id=household_id)
        if not success:
            raise HTTPException(status_code=400, detail="Không thể xóa hộ gia đình")

        return Message(message="Household deleted successfully")

    def search_household_by_code(self, code: str) -> dict:
        """Search household by code"""
        household = self.repository.get_household_by_code(code=code)
        if not household:
            raise HTTPException(status_code=404, detail="Không tìm thấy hộ gia đình")
        return self._convert_to_public(household)

    def get_my_household_profile(self, current_user: User) -> dict:
        """Get current user's household profile"""
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f"🔍 Getting household profile for user: {current_user.username} (ID: {current_user.user_id})")
        logger.info(f"📊 User role: {current_user.role}")
        logger.info(f"📊 UserRole.RESIDENT: {UserRole.RESIDENT}")
        logger.info(f"📊 Role comparison: {current_user.role == UserRole.RESIDENT}")
        logger.info(f"📊 Role type: {type(current_user.role)}")
        logger.info(f"📊 UserRole.RESIDENT type: {type(UserRole.RESIDENT)}")
        logger.info(f"🏠 User household_id: {current_user.household_id}")
        logger.info(f"🏢 User building_id: {current_user.building_id}")
        
        if current_user.role != UserRole.RESIDENT:
            logger.warning(f"❌ Access denied: User {current_user.username} has role {current_user.role}, expected RESIDENT")
            raise HTTPException(
                status_code=403,
                detail="Chỉ cư dân mới có thể truy cập thông tin hộ gia đình",
            )

        if not current_user.household_id:
            logger.warning(f"❌ No household_id: User {current_user.username} has no household_id")
            raise HTTPException(
                status_code=404,
                detail="No household associated with this user",
            )

        logger.info(f"🔍 Fetching household with ID: {current_user.household_id}")
        household = self.repository.get_household(household_id=current_user.household_id)
        if not household:
            logger.error(f"❌ Household not found: No household with ID {current_user.household_id}")
            raise HTTPException(status_code=404, detail="Không tìm thấy hộ gia đình")

        logger.info(f"✅ Found household: {household.code} (Building: {household.building_id})")
        return self._convert_to_public(household)

    def _convert_to_public(self, household) -> HouseholdPublic:
        """Convert Household model to HouseholdPublic"""
        return HouseholdPublic(
            household_id=household.household_id,
            code=household.code,
            building=household.building_obj.name if household.building_obj else "",  # Full building name
            floor=household.floor,
            unit=household.unit,
            head_name=household.head_name,
            phone=household.phone,
            cccd=household.cccd,
            status=household.status,
            note=household.note,
            building_id=household.building_id,
            building_name=household.building_obj.name if household.building_obj else None,  # Full building name
            created_at=household.created_at,
            updated_at=household.updated_at
        )
