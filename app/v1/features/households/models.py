"""
Households Models
"""
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

from app.core.models import HouseholdStatus

if TYPE_CHECKING:
    from app.v1.features.auth.models import User
    from app.v1.features.feedbacks.models import Feedback
    from app.v1.features.notices.models import NotificationTarget
    from app.v1.features.buildings.models import Building


# =============================================================================
# HOUSEHOLDS MODELS
# =============================================================================


class HouseholdBase(SQLModel):
    code: str = Field(
        unique=True, max_length=32, description="Household code like A-01-01"
    )
    building: str = Field(max_length=50, description="Building name")
    floor: int = Field(description="Floor number")
    unit: str = Field(max_length=8, description="Unit number like 01")
    head_name: str = Field(max_length=128, description="Head of household")
    phone: str = Field(max_length=32)
    cccd: Optional[str] = Field(
        default=None, max_length=32, description="Optional ID number"
    )
    status: HouseholdStatus = Field(default=HouseholdStatus.ACTIVE)
    note: Optional[str] = Field(default=None)


class HouseholdCreate(SQLModel):
    code: str = Field(
        unique=True, max_length=32, description="Household code like A-01-01"
    )
    floor: int = Field(description="Floor number")
    unit: str = Field(max_length=8, description="Unit number like 01")
    head_name: str = Field(max_length=128, description="Head of household")
    phone: str = Field(max_length=32)
    cccd: Optional[str] = Field(
        default=None, max_length=32, description="Optional ID number"
    )
    status: HouseholdStatus = Field(default=HouseholdStatus.ACTIVE)
    note: Optional[str] = Field(default=None)
    building_id: int = Field(description="ID of the building this household belongs to")


class HouseholdUpdate(SQLModel):
    code: Optional[str] = Field(default=None, max_length=32)
    building: Optional[str] = Field(default=None, max_length=50)
    floor: Optional[int] = None
    unit: Optional[str] = Field(default=None, max_length=8)
    head_name: Optional[str] = Field(default=None, max_length=128)
    phone: Optional[str] = Field(default=None, max_length=32)
    cccd: Optional[str] = Field(default=None, max_length=32)
    status: Optional[HouseholdStatus] = None
    note: Optional[str] = None
    building_id: Optional[int] = Field(default=None, description="ID of the building")


class HouseholdPublic(HouseholdBase):
    household_id: int
    building_id: int
    building_name: Optional[str] = Field(default=None, description="Name of the building")
    created_at: datetime
    updated_at: datetime


class HouseholdsPublic(SQLModel):
    data: list[HouseholdPublic]
    count: int


class Household(HouseholdBase, table=True):
    __tablename__ = "households"
    
    household_id: int = Field(primary_key=True, default=None)
    building_id: int = Field(foreign_key="buildings.building_id", description="ID of the building")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    # Relationships
    building_obj: "Building" = Relationship(back_populates="households")
    residents: list["User"] = Relationship(back_populates="household")
    feedbacks: list["Feedback"] = Relationship(back_populates="household")
    notification_targets: list["NotificationTarget"] = Relationship(
        back_populates="household"
    )