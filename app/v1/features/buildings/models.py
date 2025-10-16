"""
Buildings Models
"""
from datetime import datetime, timezone
from typing import Optional, Dict, Any

from sqlmodel import Field, Relationship, SQLModel
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.v1.features.households.models import Household
    from app.v1.features.auth.models import User
    from app.v1.features.feedbacks.models import Feedback
    from app.v1.features.notices.models import NotificationTarget


# =============================================================================
# BUILDING MODELS
# =============================================================================


class BuildingBase(SQLModel):
    name: str = Field(max_length=100, description="Tên tòa nhà")
    address: str = Field(max_length=255, description="Địa chỉ tòa nhà")
    description: Optional[str] = Field(default=None, max_length=500, description="Mô tả tòa nhà")
    total_floors: int = Field(ge=1, le=100, description="Tổng số tầng")
    total_units_per_floor: int = Field(ge=1, le=50, description="Số căn hộ mỗi tầng")
    is_active: bool = Field(default=True, description="Trạng thái hoạt động")


class BuildingCreate(BuildingBase):
    pass


class BuildingUpdate(SQLModel):
    name: Optional[str] = Field(default=None, max_length=100)
    address: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = Field(default=None, max_length=500)
    total_floors: Optional[int] = Field(default=None, ge=1, le=100)
    total_units_per_floor: Optional[int] = Field(default=None, ge=1, le=50)
    is_active: Optional[bool] = Field(default=None)


class BuildingPublic(BuildingBase):
    building_id: int
    floor_plan_config: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    total_households: int = Field(default=0, description="Tổng số hộ gia đình")


class BuildingsPublic(SQLModel):
    data: list[BuildingPublic]
    count: int


class Building(BuildingBase, table=True):
    __tablename__ = "buildings"
    
    building_id: int = Field(primary_key=True, default=None)
    floor_plan_config: Optional[str] = Field(
        default=None, 
        max_length=10000,
        description="Cấu hình bản đồ mặt bằng (JSON string)"
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Relationships
    households: list["Household"] = Relationship(back_populates="building_obj")
    users: list["User"] = Relationship(back_populates="building")
    feedbacks: list["Feedback"] = Relationship(back_populates="building")
    notification_targets: list["NotificationTarget"] = Relationship(back_populates="building")


# =============================================================================
# FLOOR PLAN CONFIGURATION SCHEMAS
# =============================================================================


class FloorPlanConfig(SQLModel):
    """
    Schema for floor plan configuration
    """
    floors: Dict[str, Dict[str, Any]] = Field(
        description="Cấu hình từng tầng"
    )
    building_layout: Dict[str, Any] = Field(
        default={},
        description="Cấu hình layout tổng thể của tòa nhà"
    )


class FloorPlanUpdate(SQLModel):
    """
    Schema for updating floor plan configuration
    """
    floor_plan_config: FloorPlanConfig
