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


# =============================================================================
# HOUSEHOLDS MODELS
# =============================================================================


class HouseholdBase(SQLModel):
    code: str = Field(
        unique=True, max_length=32, description="Household code like A-01-01"
    )
    building: str = Field(max_length=8, description="Building/Block like A/B/C")
    floor: int = Field(description="Floor number")
    unit: str = Field(max_length=8, description="Unit number like 01")
    head_name: str = Field(max_length=128, description="Head of household")
    phone: str = Field(max_length=32)
    cccd: Optional[str] = Field(
        default=None, max_length=32, description="Optional ID number"
    )
    status: HouseholdStatus = Field(default=HouseholdStatus.ACTIVE)
    note: Optional[str] = Field(default=None)


class HouseholdCreate(HouseholdBase):
    pass


class HouseholdUpdate(SQLModel):
    code: Optional[str] = Field(default=None, max_length=32)
    building: Optional[str] = Field(default=None, max_length=8)
    floor: Optional[int] = None
    unit: Optional[str] = Field(default=None, max_length=8)
    head_name: Optional[str] = Field(default=None, max_length=128)
    phone: Optional[str] = Field(default=None, max_length=32)
    cccd: Optional[str] = Field(default=None, max_length=32)
    status: Optional[HouseholdStatus] = None
    note: Optional[str] = None


class HouseholdPublic(HouseholdBase):
    household_id: int
    created_at: datetime
    updated_at: datetime


class HouseholdsPublic(SQLModel):
    data: list[HouseholdPublic]
    count: int


class Household(HouseholdBase, table=True):
    __tablename__ = "households"
    
    household_id: int = Field(primary_key=True, default=None)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    # Relationships
    residents: list["User"] = Relationship(back_populates="household")
    feedbacks: list["Feedback"] = Relationship(back_populates="household")
    notification_targets: list["NotificationTarget"] = Relationship(
        back_populates="household"
    )