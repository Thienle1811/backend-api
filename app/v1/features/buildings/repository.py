"""
Buildings Repository
"""
from typing import Optional, Tuple

from sqlmodel import Session, select, func

from app.v1.features.buildings.models import Building, BuildingCreate, BuildingUpdate


class BuildingsRepository:
    """Repository for building operations"""

    def __init__(self, session: Session):
        self.session = session

    def create_building(self, building_data: BuildingCreate) -> Building:
        """Create a new building"""
        db_building = Building.model_validate(building_data)
        self.session.add(db_building)
        self.session.commit()
        self.session.refresh(db_building)
        return db_building

    def get_building_by_id(self, building_id: int) -> Optional[Building]:
        """Get building by ID"""
        return self.session.get(Building, building_id)

    def get_buildings(
        self, 
        skip: int = 0, 
        limit: int = 100,
        is_active: Optional[bool] = None
    ) -> Tuple[list[Building], int]:
        """Get buildings with pagination and filtering"""
        statement = select(Building)
        
        if is_active is not None:
            statement = statement.where(Building.is_active == is_active)
        
        # Get total count
        count_statement = select(func.count()).select_from(Building)
        if is_active is not None:
            count_statement = count_statement.where(Building.is_active == is_active)
        
        total_count = self.session.exec(count_statement).one()
        
        # Get paginated results
        statement = statement.offset(skip).limit(limit)
        buildings = self.session.exec(statement).all()
        
        return buildings, total_count

    def update_building(self, building_id: int, building_data: BuildingUpdate) -> Optional[Building]:
        """Update building"""
        db_building = self.session.get(Building, building_id)
        if not db_building:
            return None
        
        building_dict = building_data.model_dump(exclude_unset=True)
        for field, value in building_dict.items():
            setattr(db_building, field, value)
        
        self.session.add(db_building)
        self.session.commit()
        self.session.refresh(db_building)
        return db_building

    def delete_building(self, building_id: int) -> bool:
        """Delete building"""
        db_building = self.session.get(Building, building_id)
        if not db_building:
            return False
        
        self.session.delete(db_building)
        self.session.commit()
        return True

    def update_floor_plan(self, building_id: int, floor_plan_config: dict) -> Optional[Building]:
        """Update building floor plan configuration"""
        import json
        
        db_building = self.session.get(Building, building_id)
        if not db_building:
            return None
        
        # Convert dict to JSON string for storage
        db_building.floor_plan_config = json.dumps(floor_plan_config)
        self.session.add(db_building)
        self.session.commit()
        self.session.refresh(db_building)
        return db_building
