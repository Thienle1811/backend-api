"""
Audit Models
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.v1.features.auth.models import User

# No shared imports needed for audit


# =============================================================================
# AUDIT LOG MODELS
# =============================================================================


class AuditLogBase(SQLModel):
    action: str = Field(
        max_length=64, description="e.g., create_household, update_feedback_status"
    )
    ref_table: str = Field(max_length=64, description="households/feedback/notice/...")
    ref_id: str = Field(max_length=64, description="Record ID")
    diff: Optional[str] = Field(default=None, description="Change details")


class AuditLogCreate(AuditLogBase):
    actor_user_id: int


class AuditLogPublic(AuditLogBase):
    audit_id: int
    actor_user_id: int
    at: datetime


class AuditLogsPublic(SQLModel):
    data: list[AuditLogPublic]
    count: int


class AuditLog(AuditLogBase, table=True):
    __tablename__ = "audit_log"

    audit_id: int = Field(primary_key=True, default=None)
    actor_user_id: int = Field(foreign_key="users.user_id")
    at: datetime = Field(default_factory=datetime.now)

    # Relationships
    actor_user: "User" = Relationship(back_populates="audit_logs")
