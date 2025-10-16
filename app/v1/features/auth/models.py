"""
Authentication Models
"""
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

from app.core.models import UserRole

if TYPE_CHECKING:
    from app.v1.features.households.models import Household
    from app.v1.features.buildings.models import Building
    from app.v1.features.feedbacks.models import Feedback
    from app.v1.features.notices.models import Notice
    from app.v1.features.audit.models import AuditLog


# =============================================================================
# AUTHENTICATION MODELS
# =============================================================================


class UserBase(SQLModel):
    username: str = Field(unique=True, index=True, max_length=64)
    role: UserRole = Field(description="admin or resident")
    household_id: Optional[int] = Field(
        default=None, foreign_key="households.household_id"
    )
    building_id: Optional[int] = Field(
        default=None, foreign_key="buildings.building_id"
    )


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=40)


class UserUpdate(SQLModel):
    username: Optional[str] = Field(default=None, max_length=64)
    password: Optional[str] = Field(default=None, min_length=8, max_length=40)
    role: Optional[UserRole] = None
    household_id: Optional[int] = None
    building_id: Optional[int] = None


class UserPublic(UserBase):
    user_id: int
    created_at: datetime
    updated_at: datetime


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


class User(UserBase, table=True):
    __tablename__ = "users"
    
    user_id: int = Field(primary_key=True, default=None)
    password_hash: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    # Relationships
    household: "Household" = Relationship(
        back_populates="residents",
        sa_relationship_kwargs={"uselist": False}
    )
    building: Optional["Building"] = Relationship(back_populates="users")
    created_feedbacks: list["Feedback"] = Relationship(
        back_populates="created_by_user",
        sa_relationship_kwargs={"foreign_keys": "[Feedback.created_by_user_id]"}
    )
    assigned_feedbacks: list["Feedback"] = Relationship(
        back_populates="assigned_admin",
        sa_relationship_kwargs={"foreign_keys": "[Feedback.assigned_admin_id]"}
    )
    created_notices: list["Notice"] = Relationship(back_populates="created_by_user")
    audit_logs: list["AuditLog"] = Relationship(back_populates="actor_user")


# =============================================================================
# AUTHENTICATION SCHEMAS
# =============================================================================


class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(SQLModel):
    sub: Optional[int] = None


class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=40)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=40)
    new_password: str = Field(min_length=8, max_length=40)


class Message(SQLModel):
    message: str