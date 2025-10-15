"""
Households Repository - Data Access Layer
"""
from typing import Optional, Tuple

from sqlmodel import Session, select, func

from app.v1.features.households.models import Household, HouseholdCreate, HouseholdUpdate


class HouseholdsRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_household(self, household_in: HouseholdCreate) -> Household:
        """Create a new household"""
        # Create household data dict, excluding the building string field
        household_data = household_in.model_dump()
        # Remove the 'building' field as it's not part of the Household table model
        household_data.pop('building', None)
        
        db_household = Household.model_validate(household_data)
        self.session.add(db_household)
        self.session.commit()
        self.session.refresh(db_household)
        return db_household

    def get_household(self, household_id: int) -> Optional[Household]:
        """Get household by ID"""
        return self.session.get(Household, household_id)

    def get_household_by_code(self, code: str) -> Optional[Household]:
        """Get household by code"""
        statement = select(Household).where(Household.code == code)
        return self.session.exec(statement).first()

    def get_households(
        self,
        skip: int = 0,
        limit: int = 100,
        building: Optional[str] = None,
        building_id: Optional[int] = None,
        status: Optional[str] = None,
    ) -> Tuple[list[Household], int]:
        """Get households with optional filtering"""
        statement = select(Household)
        count_statement = select(func.count()).select_from(Household)

        # Note: 'building' parameter is ignored as it's not a field in the Household table
        # The building field is stored as building_id (foreign key) and building name
        # is accessed through the relationship

        if building_id:
            statement = statement.where(Household.building_id == building_id)
            count_statement = count_statement.where(Household.building_id == building_id)

        if status:
            statement = statement.where(Household.status == status)
            count_statement = count_statement.where(Household.status == status)

        count = self.session.exec(count_statement).one()
        households = self.session.exec(statement.offset(skip).limit(limit)).all()

        return households, count

    def update_household(self, db_household: Household, household_in: HouseholdUpdate) -> Household:
        """Update household"""
        household_data = household_in.model_dump(exclude_unset=True)
        # Remove the 'building' field as it's not part of the Household table model
        household_data.pop('building', None)
        
        db_household.sqlmodel_update(household_data)
        self.session.add(db_household)
        self.session.commit()
        self.session.refresh(db_household)
        return db_household

    def delete_household(self, household_id: int) -> bool:
        """Delete household"""
        household = self.session.get(Household, household_id)
        if not household:
            return False
        self.session.delete(household)
        self.session.commit()
        return True
