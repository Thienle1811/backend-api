"""
Buildings Service
"""
from typing import Optional, Dict, Any

from fastapi import HTTPException

from app.v1.features.buildings.models import Building, BuildingCreate, BuildingUpdate, BuildingPublic
from app.v1.features.buildings.repository import BuildingsRepository


class BuildingsService:
    """Service for building operations"""

    def __init__(self, repository: BuildingsRepository):
        self.repository = repository

    def create_building(self, building_data: BuildingCreate) -> BuildingPublic:
        """Create a new building"""
        try:
            building = self.repository.create_building(building_data)
            return self._convert_to_public(building)
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Không thể tạo tòa nhà: {str(e)}"
            )

    def get_building_by_id(self, building_id: int) -> BuildingPublic:
        """Get building by ID"""
        building = self.repository.get_building_by_id(building_id)
        if not building:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy tòa nhà"
            )
        return self._convert_to_public(building)

    def get_buildings(
        self, 
        skip: int = 0, 
        limit: int = 100,
        is_active: Optional[bool] = None
    ) -> Dict[str, Any]:
        """Get buildings with pagination and filtering"""
        buildings, total_count = self.repository.get_buildings(skip, limit, is_active)
        
        return {
            "data": [self._convert_to_public(building) for building in buildings],
            "count": total_count
        }

    def update_building(self, building_id: int, building_data: BuildingUpdate) -> BuildingPublic:
        """Update building"""
        building = self.repository.update_building(building_id, building_data)
        if not building:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy tòa nhà"
            )
        return self._convert_to_public(building)

    def delete_building(self, building_id: int) -> Dict[str, str]:
        """Delete building"""
        success = self.repository.delete_building(building_id)
        if not success:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy tòa nhà"
            )
        return {"message": "Tòa nhà đã được xóa thành công"}

    def update_floor_plan(self, building_id: int, floor_plan_config: dict) -> BuildingPublic:
        """Update building floor plan configuration"""
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f"🏢 BuildingsService.update_floor_plan called - Building ID: {building_id}")
        logger.info(f"📊 Floor plan config received: {floor_plan_config}")
        logger.info(f"📊 Floor plan config type: {type(floor_plan_config)}")
        
        try:
            building = self.repository.update_floor_plan(building_id, floor_plan_config)
            if not building:
                logger.error(f"❌ Building {building_id} not found in repository")
                raise HTTPException(
                    status_code=404,
                    detail="Không tìm thấy tòa nhà"
                )
            
            logger.info(f"✅ Repository update successful for building {building_id}")
            logger.info(f"📊 Updated building floor_plan_config: {building.floor_plan_config}")
            logger.info(f"📊 Updated building floor_plan_config type: {type(building.floor_plan_config)}")
            
            result = self._convert_to_public(building)
            logger.info("✅ Service conversion successful")
            logger.info(f"📊 Final result floor_plan_config: {result.floor_plan_config}")
            logger.info(f"📊 Final result floor_plan_config type: {type(result.floor_plan_config)}")
            
            return result
            
        except HTTPException:
            # Re-raise HTTP exceptions as they are already properly formatted
            raise
        except Exception as e:
            logger.error(f"❌ Unexpected error in update_floor_plan for building {building_id}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            logger.error(f"❌ Error message: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Lỗi hệ thống khi cập nhật sơ đồ tầng: {str(e)}"
            )

    def _convert_to_public(self, building: Building) -> BuildingPublic:
        """Convert Building model to BuildingPublic"""
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f"🔄 BuildingsService._convert_to_public called for building {building.building_id}")
        logger.info(f"📊 Input building floor_plan_config: {building.floor_plan_config}")
        logger.info(f"📊 Input building floor_plan_config type: {type(building.floor_plan_config)}")
        
        # Count households for this building
        from sqlmodel import select
        from app.v1.features.households.models import Household
        import json
        
        households_count = len(self.repository.session.exec(
            select(Household).where(Household.building_id == building.building_id)
        ).all())
        logger.info(f"📊 Households count: {households_count}")
        
        # Parse floor_plan_config from JSON string to dict
        floor_plan_config = None
        if building.floor_plan_config:
            try:
                floor_plan_config = json.loads(building.floor_plan_config)
                logger.info("✅ Successfully parsed floor_plan_config to dict")
                logger.info(f"📊 Parsed floor_plan_config: {floor_plan_config}")
            except (json.JSONDecodeError, TypeError) as e:
                logger.error(f"❌ Failed to parse floor_plan_config JSON: {str(e)}")
                logger.error(f"❌ Raw floor_plan_config: {building.floor_plan_config}")
                # If parsing fails, set to None
                floor_plan_config = None
        else:
            logger.warning(f"⚠️ Building {building.building_id} has no floor_plan_config (None/null)")
        
        result = BuildingPublic(
            building_id=building.building_id,
            name=building.name,
            address=building.address,
            description=building.description,
            total_floors=building.total_floors,
            total_units_per_floor=building.total_units_per_floor,
            is_active=building.is_active,
            floor_plan_config=floor_plan_config,
            created_at=building.created_at,
            updated_at=building.updated_at,
            total_households=households_count
        )
        
        logger.info("✅ BuildingPublic object created successfully")
        logger.info(f"📊 Final result floor_plan_config: {result.floor_plan_config}")
        logger.info(f"📊 Final result floor_plan_config type: {type(result.floor_plan_config)}")
        
        return result
