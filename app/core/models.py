"""
Shared Models - Common enums and base models used across features
"""
from datetime import datetime
from enum import Enum

from sqlmodel import Field, SQLModel


# =============================================================================
# SHARED ENUMS
# =============================================================================


class UserRole(str, Enum):
    ADMIN = "admin"
    RESIDENT = "resident"


class PriorityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class HouseholdStatus(str, Enum):
    ACTIVE = "active"
    VACANT = "vacant"


# =============================================================================
# SHARED BASE MODELS
# =============================================================================


class Message(SQLModel):
    message: str


class TimestampMixin(SQLModel):
    """Mixin for models that need created_at and updated_at timestamps"""
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class BaseEntity(SQLModel):
    """Base class for entities with ID and timestamps"""
    id: int = Field(primary_key=True)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
