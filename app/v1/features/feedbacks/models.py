"""
Feedbacks Models
"""
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

from app.core.models import PriorityLevel

if TYPE_CHECKING:
    from app.v1.features.households.models import Household
    from app.v1.features.buildings.models import Building
    from app.v1.features.auth.models import User

# =============================================================================
# FEEDBACK CATEGORY MODELS
# =============================================================================


class FeedbackCategoryBase(SQLModel):
    name: str = Field(unique=True, max_length=64)
    # description: Optional[str] = Field(default=None, max_length=255)  # Temporarily commented out until migration


class FeedbackCategoryCreate(FeedbackCategoryBase):
    pass


class FeedbackCategoryUpdate(SQLModel):
    name: Optional[str] = Field(default=None, max_length=64)
    # description: Optional[str] = Field(default=None, max_length=255)  # Temporarily commented out until migration


class FeedbackCategoryPublic(FeedbackCategoryBase):
    category_id: int


class FeedbackCategory(FeedbackCategoryBase, table=True):
    __tablename__ = "feedback_category"
    
    category_id: int = Field(primary_key=True, default=None)
    # created_at: datetime = Field(default_factory=datetime.utcnow)  # Temporarily commented out until migration
    # updated_at: datetime = Field(default_factory=datetime.utcnow)  # Temporarily commented out until migration
    feedbacks: list["Feedback"] = Relationship(back_populates="category")


# =============================================================================
# FEEDBACK STATUS MODELS
# =============================================================================


class FeedbackStatusBase(SQLModel):
    name: str = Field(
        unique=True, max_length=32, description="Submitted/In-Progress/Resolved/Closed"
    )
    # description: Optional[str] = Field(default=None, max_length=255)  # Temporarily commented out until migration


class FeedbackStatusCreate(FeedbackStatusBase):
    pass


class FeedbackStatusPublic(FeedbackStatusBase):
    status_id: int


class FeedbackStatus(FeedbackStatusBase, table=True):
    __tablename__ = "feedback_status"
    
    status_id: int = Field(primary_key=True, default=None)
    feedbacks: list["Feedback"] = Relationship(back_populates="status")


# =============================================================================
# FEEDBACK MODELS
# =============================================================================


class FeedbackBase(SQLModel):
    title: str = Field(max_length=200)
    content: Optional[str] = None
    priority: PriorityLevel = Field(default=PriorityLevel.MEDIUM)


class FeedbackCreate(FeedbackBase):
    household_id: int
    category_id: int
    building_id: int


class FeedbackUpdate(SQLModel):
    title: Optional[str] = Field(default=None, max_length=200)
    content: Optional[str] = None
    category_id: Optional[int] = None
    status_id: Optional[int] = None
    priority: Optional[PriorityLevel] = None
    assigned_admin_id: Optional[int] = None
    building_id: Optional[int] = None


class FeedbackStatusUpdate(SQLModel):
    status_id: int = Field(description="New status ID for the feedback")


class FeedbackPublic(FeedbackBase):
    feedback_id: int
    household_id: int
    building_id: int
    category_id: int
    status_id: int
    created_by_user_id: int
    assigned_admin_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime


class FeedbacksPublic(SQLModel):
    data: list[FeedbackPublic]
    count: int


class Feedback(FeedbackBase, table=True):
    __tablename__ = "feedback"
    
    feedback_id: int = Field(primary_key=True, default=None)
    household_id: int = Field(foreign_key="households.household_id")
    building_id: int = Field(foreign_key="buildings.building_id")
    category_id: int = Field(foreign_key="feedback_category.category_id")
    status_id: int = Field(foreign_key="feedback_status.status_id")
    created_by_user_id: int = Field(foreign_key="users.user_id")
    assigned_admin_id: Optional[int] = Field(default=None, foreign_key="users.user_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    household: "Household" = Relationship(back_populates="feedbacks")
    building: "Building" = Relationship(back_populates="feedbacks")
    category: FeedbackCategory = Relationship(back_populates="feedbacks")
    status: FeedbackStatus = Relationship(back_populates="feedbacks")
    created_by_user: "User" = Relationship(
        back_populates="created_feedbacks",
        sa_relationship_kwargs={"foreign_keys": "[Feedback.created_by_user_id]"}
    )
    assigned_admin: Optional["User"] = Relationship(
        back_populates="assigned_feedbacks",
        sa_relationship_kwargs={"foreign_keys": "[Feedback.assigned_admin_id]"}
    )
    attachments: list["FeedbackAttachment"] = Relationship(back_populates="feedback")


# =============================================================================
# FEEDBACK ATTACHMENT MODELS
# =============================================================================


class FeedbackAttachmentBase(SQLModel):
    url: str = Field(max_length=512, description="File path (MinIO/S3)")
    mime: str = Field(max_length=100, description="MIME type")
    size_bytes: int


class FeedbackAttachmentCreate(FeedbackAttachmentBase):
    feedback_id: int


class FeedbackAttachmentPublic(FeedbackAttachmentBase):
    attachment_id: int
    feedback_id: int
    created_at: datetime


class FeedbackAttachment(FeedbackAttachmentBase, table=True):
    __tablename__ = "feedback_attachment"
    
    attachment_id: int = Field(primary_key=True, default=None)
    feedback_id: int = Field(foreign_key="feedback.feedback_id")
    created_at: datetime = Field(default_factory=datetime.now)

    # Relationships
    feedback: Feedback = Relationship(back_populates="attachments")