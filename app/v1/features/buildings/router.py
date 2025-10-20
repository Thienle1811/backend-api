"""
Buildings Router
"""
from typing import Any, Optional

from fastapi import APIRouter, Depends, Query

from app.core.deps import CurrentAdminUser
from app.v1.features.buildings.dependencies import get_buildings_service
from app.v1.features.buildings.models import (
    BuildingCreate, 
    BuildingUpdate, 
    BuildingPublic, 
    BuildingsPublic,
    FloorPlanUpdate
)
from app.v1.features.buildings.service import BuildingsService

router = APIRouter(prefix="/buildings", tags=["buildings"])


@router.post("/", response_model=BuildingPublic)
def create_building(
    current_user: CurrentAdminUser,
    building_data: BuildingCreate,
    buildings_service: BuildingsService = Depends(get_buildings_service)
) -> Any:
    """Create a new building (Admin only)"""
    return buildings_service.create_building(building_data)


@router.get("/", response_model=BuildingsPublic)
def read_buildings(
    current_user: CurrentAdminUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = Query(None),
    buildings_service: BuildingsService = Depends(get_buildings_service)
) -> Any:
    """Get buildings with pagination and filtering (Admin only)"""
    return buildings_service.get_buildings(skip=skip, limit=limit, is_active=is_active)


@router.get("/{building_id}", response_model=BuildingPublic)
def read_building(
    building_id: int,
    current_user: CurrentAdminUser,
    buildings_service: BuildingsService = Depends(get_buildings_service)
) -> Any:
    """Get building by ID (Admin only)"""
    return buildings_service.get_building_by_id(building_id)


@router.patch("/{building_id}", response_model=BuildingPublic)
def update_building(
    building_id: int,
    building_data: BuildingUpdate,
    current_user: CurrentAdminUser,
    buildings_service: BuildingsService = Depends(get_buildings_service)
) -> Any:
    """Update building (Admin only)"""
    return buildings_service.update_building(building_id, building_data)


@router.delete("/{building_id}")
def delete_building(
    building_id: int,
    current_user: CurrentAdminUser,
    buildings_service: BuildingsService = Depends(get_buildings_service)
) -> Any:
    """Delete building (Admin only)"""
    return buildings_service.delete_building(building_id)


@router.patch("/{building_id}/floor-plan", response_model=BuildingPublic)
def update_floor_plan(
    building_id: int,
    floor_plan_data: FloorPlanUpdate,
    current_user: CurrentAdminUser,
    buildings_service: BuildingsService = Depends(get_buildings_service)
) -> Any:
    """Update building floor plan configuration (Admin only)"""
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info(f"🏢 Floor Plan Update Request - Building ID: {building_id}")
    logger.info(f"👤 Requested by user: {current_user.username} (ID: {current_user.user_id})")
    logger.info(f"📊 Floor plan data received: {floor_plan_data}")
    
    try:
        # Convert to dict for logging
        floor_plan_dict = floor_plan_data.floor_plan_config.model_dump()
        logger.info(f"📋 Floor plan config dict: {floor_plan_dict}")
        logger.info(f"📋 Floor plan config type: {type(floor_plan_dict)}")
        
        # Call service
        result = buildings_service.update_floor_plan(building_id, floor_plan_dict)
        logger.info(f"✅ Floor plan update successful for building {building_id}")
        logger.info(f"📊 Result building ID: {result.building_id}")
        logger.info(f"📊 Result floor_plan_config: {result.floor_plan_config}")
        
        return result
        
    except Exception as e:
        logger.error(f"❌ Floor plan update failed for building {building_id}")
        logger.error(f"❌ Error type: {type(e).__name__}")
        logger.error(f"❌ Error message: {str(e)}")
        raise


@router.get("/{building_id}/floor-plan")
def get_floor_plan(
    building_id: int,
    current_user: CurrentAdminUser,
    buildings_service: BuildingsService = Depends(get_buildings_service)
) -> Any:
    """Get building floor plan configuration (Admin only)"""
    import logging
    import json
    logger = logging.getLogger(__name__)
    
    logger.info(f"🏢 Floor Plan Get Request - Building ID: {building_id}")
    logger.info(f"👤 Requested by user: {current_user.username} (ID: {current_user.user_id})")
    
    try:
        building = buildings_service.get_building_by_id(building_id)
        logger.info(f"✅ Building found - ID: {building.building_id}, Name: {building.name}")
        logger.info(f"📊 Building floor_plan_config raw: {building.floor_plan_config}")
        logger.info(f"📊 Building floor_plan_config type: {type(building.floor_plan_config)}")
        
        # Handle floor_plan_config - it might already be a dict or a JSON string
        floor_plan_config = None
        if building.floor_plan_config:
            if isinstance(building.floor_plan_config, dict):
                # Already a dictionary, use it directly
                floor_plan_config = building.floor_plan_config
                logger.info("✅ floor_plan_config is already a dictionary")
                logger.info(f"📊 floor_plan_config: {floor_plan_config}")
            elif isinstance(building.floor_plan_config, str):
                # It's a JSON string, parse it
                try:
                    floor_plan_config = json.loads(building.floor_plan_config)
                    logger.info("✅ Successfully parsed floor_plan_config JSON string to dict")
                    logger.info(f"📊 Parsed floor_plan_config: {floor_plan_config}")
                except (json.JSONDecodeError, TypeError) as e:
                    logger.error(f"❌ Failed to parse floor_plan_config JSON: {str(e)}")
                    logger.error(f"❌ Raw floor_plan_config: {building.floor_plan_config}")
                    floor_plan_config = None
            else:
                logger.error(f"❌ Unexpected floor_plan_config type: {type(building.floor_plan_config)}")
                floor_plan_config = None
        else:
            logger.warning(f"⚠️ Building {building_id} has no floor_plan_config (None/null)")
        
        result = {
            "building_id": building.building_id,
            "building_name": building.name,
            "floor_plan_config": floor_plan_config
        }
        
        logger.info(f"📤 Returning floor plan data: {result}")
        return result
        
    except Exception as e:
        logger.error(f"❌ Floor plan get failed for building {building_id}")
        logger.error(f"❌ Error type: {type(e).__name__}")
        logger.error(f"❌ Error message: {str(e)}")
        raise


@router.get("/{building_id}/floor-plan-dynamic")
def get_dynamic_floor_plan(
    building_id: int,
    current_user: CurrentAdminUser,
    buildings_service: BuildingsService = Depends(get_buildings_service)
) -> Any:
    """Get dynamic floor plan data generated from building structure and household data (Admin only)"""
    return buildings_service.get_dynamic_floor_plan(building_id)
