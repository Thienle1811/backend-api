"""
Buildings Repository
"""
from typing import Optional, Tuple

from sqlmodel import Session, select, func

from app.v1.features.buildings.models import Building, BuildingCreate, BuildingUpdate
from app.v1.features.households.models import Household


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
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f"🏢 BuildingsRepository.update_floor_plan called - Building ID: {building_id}")
        logger.info(f"📊 Floor plan config received: {floor_plan_config}")
        logger.info(f"📊 Floor plan config type: {type(floor_plan_config)}")
        
        try:
            # Get building from database
            db_building = self.session.get(Building, building_id)
            if not db_building:
                logger.error(f"❌ Building {building_id} not found in database")
                return None
            
            logger.info(f"✅ Building found in database - ID: {db_building.building_id}, Name: {db_building.name}")
            logger.info(f"📊 Current floor_plan_config before update: {db_building.floor_plan_config}")
            logger.info(f"📊 Current floor_plan_config type: {type(db_building.floor_plan_config)}")
            
            # Convert dict to JSON string for storage
            json_string = json.dumps(floor_plan_config)
            logger.info(f"📊 JSON string to store: {json_string}")
            logger.info(f"📊 JSON string length: {len(json_string)}")
            
            # Update the building
            db_building.floor_plan_config = json_string
            logger.info("📊 Set floor_plan_config to JSON string")
            
            # Add to session
            self.session.add(db_building)
            logger.info("📊 Added building to session")
            
            # Commit transaction
            self.session.commit()
            logger.info("✅ Database transaction committed successfully")
            
            # Refresh to get updated data
            self.session.refresh(db_building)
            logger.info("✅ Building refreshed from database")
            logger.info(f"📊 Final floor_plan_config after refresh: {db_building.floor_plan_config}")
            logger.info(f"📊 Final floor_plan_config type: {type(db_building.floor_plan_config)}")
            
            return db_building
            
        except Exception as e:
            logger.error(f"❌ Database error in update_floor_plan for building {building_id}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            logger.error(f"❌ Error message: {str(e)}")
            # Rollback transaction on error
            self.session.rollback()
            logger.error("🔄 Transaction rolled back due to error")
            raise

    def get_building_with_households(self, building_id: int) -> Optional[Tuple[Building, list[Household]]]:
        """Get building with all its households for floor plan generation"""
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f"🏢 BuildingsRepository.get_building_with_households called - Building ID: {building_id}")
        
        try:
            # Get building
            building = self.session.get(Building, building_id)
            if not building:
                logger.error(f"❌ Building {building_id} not found in database")
                return None
            
            logger.info(f"✅ Building found - ID: {building.building_id}, Name: {building.name}")
            logger.info(f"📊 Building total_floors: {building.total_floors}")
            logger.info(f"📊 Building total_units_per_floor: {building.total_units_per_floor}")
            
            # Get all households for this building
            households_statement = select(Household).where(Household.building_id == building_id)
            households = self.session.exec(households_statement).all()
            
            logger.info(f"📊 Found {len(households)} households for building {building_id}")
            
            # Log household details
            for household in households:
                logger.info(f"📊 Household {household.household_id}: {household.code} - Floor {household.floor}, Unit {household.unit}")
            
            return building, households
            
        except Exception as e:
            logger.error(f"❌ Database error in get_building_with_households for building {building_id}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            logger.error(f"❌ Error message: {str(e)}")
            raise
