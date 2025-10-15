"""
Buildings Router
"""
from typing import Any, Optional

from fastapi import APIRouter, Depends, Query, HTTPException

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
    return buildings_service.update_floor_plan(building_id, floor_plan_data.floor_plan_config.model_dump())


@router.get("/{building_id}/floor-plan")
def get_floor_plan(
    building_id: int,
    current_user: CurrentAdminUser,
    buildings_service: BuildingsService = Depends(get_buildings_service)
) -> Any:
    """Get building floor plan configuration (Admin only)"""
    import json
    
    building = buildings_service.get_building_by_id(building_id)
    
    # Parse floor_plan_config from JSON string to dict
    floor_plan_config = None
    if building.floor_plan_config:
        try:
            floor_plan_config = json.loads(building.floor_plan_config)
        except (json.JSONDecodeError, TypeError):
            floor_plan_config = None
    
    return {
        "building_id": building.building_id,
        "building_name": building.name,
        "floor_plan_config": floor_plan_config
    }
