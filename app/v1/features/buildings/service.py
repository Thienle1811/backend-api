"""
Buildings Service
"""
from typing import Optional, Dict, Any

from fastapi import HTTPException

from app.v1.features.buildings.models import Building, BuildingCreate, BuildingUpdate, BuildingPublic
from app.v1.features.buildings.repository import BuildingsRepository
from app.core.models import HouseholdStatus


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
        building = self.repository.update_floor_plan(building_id, floor_plan_config)
        if not building:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy tòa nhà"
            )
        
        return self._convert_to_public(building)

    def get_dynamic_floor_plan(self, building_id: int) -> Dict[str, Any]:
        """Generate dynamic floor plan data from building structure and household data"""
        # Get building and households data
        result = self.repository.get_building_with_households(building_id)
        if not result:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy tòa nhà"
            )
        
        building, households = result
        
        # Generate floor plan data
        floor_plan_data = self._generate_floor_plan_data(building, households)
        
        return floor_plan_data

    def _generate_floor_plan_data(self, building, households) -> Dict[str, Any]:
        """Generate floor plan data structure"""
        # Create household lookup by floor and unit (only ACTIVE households occupy units)
        household_lookup = {}
        for household in households:
            key = f"{household.floor}-{household.unit}"
            if getattr(household, "status", None) == HouseholdStatus.ACTIVE:
                household_lookup[key] = household
        
        # Generate floors
        floors = {}
        for floor_num in range(1, building.total_floors + 1):
            floor_data = self._generate_floor_data(floor_num, building.total_units_per_floor, household_lookup)
            floors[str(floor_num)] = floor_data
        
        # Calculate canvas dimensions
        canvas_width, canvas_height = self._calculate_canvas_dimensions(building.total_units_per_floor)
        
        result = {
            "building_id": building.building_id,
            "building_name": building.name,
            "total_floors": building.total_floors,
            "total_units_per_floor": building.total_units_per_floor,
            "floors": floors,
            "building_layout": {
                "canvas_width": canvas_width,
                "canvas_height": canvas_height,
                "grid_size": 10
            }
        }
        
        return result

    def _generate_floor_data(self, floor_num: int, total_units_per_floor: int, household_lookup: Dict[str, Any]) -> Dict[str, Any]:
        """Generate data for a single floor"""
        units = []
        for unit_index in range(1, total_units_per_floor + 1):
            unit_data = self._generate_unit_data(floor_num, unit_index, household_lookup)
            units.append(unit_data)
        
        return {
            "floor_number": floor_num,
            "floor_name": f"Tầng {floor_num}",
            "units": units
        }

    def _generate_unit_data(self, floor_num: int, unit_index: int, household_lookup: Dict[str, Any]) -> Dict[str, Any]:
        """Generate data for a single unit"""
        # Calculate unit ID and name
        unit_number = str(unit_index).zfill(2)
        unit_id = f"{floor_num}{unit_number}"
        unit_name = f"Căn hộ {unit_id}"
        
        # Calculate position using grid algorithm
        position = self._calculate_unit_position(unit_index)
        
        # Find household for this unit
        household_key = f"{floor_num}-{unit_number}"
        household = household_lookup.get(household_key)
        
        if household:
            household_data = {
                "household_id": household.household_id,
                "code": household.code,
                "head_name": household.head_name,
                "status": household.status.value,
                "phone": household.phone
            }
            status = "occupied"
        else:
            household_data = None
            status = "vacant"
        
        return {
            "unit_id": unit_id,
            "unit_name": unit_name,
            "unit_type": "apartment",
            "position": position,
            "household": household_data,
            "status": status
        }

    def _calculate_unit_position(self, unit_index: int) -> Dict[str, int]:
        """Calculate unit position using 2x2 grid layout algorithm"""
        # Grid layout parameters
        cols = 2  # Fixed 2 columns
        unit_width = 80
        unit_height = 60
        padding = 20
        
        # Calculate grid position
        col = (unit_index - 1) % cols
        row = (unit_index - 1) // cols
        
        # Calculate pixel position
        x = padding + col * (unit_width + padding)
        y = padding + row * (unit_height + padding)
        
        return {
            "x": x,
            "y": y,
            "width": unit_width,
            "height": unit_height
        }

    def _calculate_canvas_dimensions(self, total_units_per_floor: int) -> tuple[int, int]:
        """Calculate canvas dimensions based on unit layout"""
        # Grid layout parameters
        cols = 4
        unit_width = 80
        unit_height = 60
        padding = 20
        
        # Calculate canvas size
        canvas_width = padding + cols * (unit_width + padding)
        canvas_height = padding + ((total_units_per_floor - 1) // cols + 1) * (unit_height + padding)
        
        return canvas_width, canvas_height

    def _convert_to_public(self, building: Building) -> BuildingPublic:
        """Convert Building model to BuildingPublic"""
        # Count households for this building
        from sqlmodel import select
        from app.v1.features.households.models import Household
        import json
        
        households_count = len(self.repository.session.exec(
            select(Household).where(Household.building_id == building.building_id)
        ).all())
        
        # Parse floor_plan_config from JSON string to dict
        floor_plan_config = None
        if building.floor_plan_config:
            try:
                floor_plan_config = json.loads(building.floor_plan_config)
            except (json.JSONDecodeError, TypeError):
                # If parsing fails, set to None
                floor_plan_config = None
        
        return BuildingPublic(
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
