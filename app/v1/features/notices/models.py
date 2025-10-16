"""
Notices Models
"""
from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.v1.features.auth.models import User
    from app.v1.features.households.models import Household
    from app.v1.features.buildings.models import Building


# =============================================================================
# NOTICE MODELS
# =============================================================================


class NoticeBase(SQLModel):
    title: str = Field(max_length=200)
    content: str


class NoticeCreate(NoticeBase):
    pass


class NoticeUpdate(SQLModel):
    title: Optional[str] = Field(default=None, max_length=200)
    content: Optional[str] = None


class NoticePublic(NoticeBase):
    notice_id: int
    created_by_user_id: int
    created_at: datetime
    updated_at: datetime


class NoticesPublic(SQLModel):
    data: list[NoticePublic]
    count: int


class Notice(NoticeBase, table=True):
    __tablename__ = "notice"
    
    notice_id: int = Field(primary_key=True, default=None)
    created_by_user_id: int = Field(foreign_key="users.user_id")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Relationships
    created_by_user: "User" = Relationship(back_populates="created_notices")
    notification_targets: list["NotificationTarget"] = Relationship(
        back_populates="notice"
    )


# =============================================================================
# NOTIFICATION TARGET MODELS
# =============================================================================


class NotificationTargetBase(SQLModel):
    delivered_at: Optional[datetime] = None
    read_at: Optional[datetime] = None


class NotificationTargetCreate(NotificationTargetBase):
    notice_id: int
    household_id: int
    building_id: int


class NotificationTargetPublic(NotificationTargetBase):
    notice_id: int
    household_id: int
    building_id: int


class NotificationTarget(NotificationTargetBase, table=True):
    __tablename__ = "notification_target"
    
    notice_id: int = Field(foreign_key="notice.notice_id", primary_key=True)
    household_id: int = Field(foreign_key="households.household_id", primary_key=True)
    building_id: int = Field(foreign_key="buildings.building_id")

    # Relationships
    notice: Notice = Relationship(back_populates="notification_targets")
    household: "Household" = Relationship(back_populates="notification_targets")
    building: "Building" = Relationship(back_populates="notification_targets")