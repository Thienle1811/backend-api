from datetime import datetime
from enum import Enum

from sqlmodel import Field, Relationship, SQLModel


# =============================================================================
# ENUMS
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
# USERS (Unified Admin & Resident)
# =============================================================================


class UserBase(SQLModel):
    username: str = Field(unique=True, index=True, max_length=64)
    role: UserRole = Field(description="admin or resident")
    household_id: int | None = Field(
        default=None, foreign_key="households.household_id"
    )


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=40)


class UserUpdate(SQLModel):
    username: str | None = Field(default=None, max_length=64)
    password: str | None = Field(default=None, min_length=8, max_length=40)
    role: UserRole | None = None
    household_id: int | None = None


class UserPublic(UserBase):
    user_id: int
    created_at: datetime
    updated_at: datetime


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


class User(UserBase, table=True):
    user_id: int = Field(primary_key=True)
    password_hash: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    household: "Household | None" = Relationship(back_populates="residents")
    created_feedbacks: list["Feedback"] = Relationship(back_populates="created_by_user")
    assigned_feedbacks: list["Feedback"] = Relationship(back_populates="assigned_admin")
    created_notices: list["Notice"] = Relationship(back_populates="created_by_user")
    audit_logs: list["AuditLog"] = Relationship(back_populates="actor_user")


# =============================================================================
# HOUSEHOLDS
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
    cccd: str | None = Field(
        default=None, max_length=32, description="Optional ID number"
    )
    status: HouseholdStatus = Field(default=HouseholdStatus.ACTIVE)
    note: str | None = Field(default=None)


class HouseholdCreate(HouseholdBase):
    pass


class HouseholdUpdate(SQLModel):
    code: str | None = Field(default=None, max_length=32)
    building: str | None = Field(default=None, max_length=8)
    floor: int | None = None
    unit: str | None = Field(default=None, max_length=8)
    head_name: str | None = Field(default=None, max_length=128)
    phone: str | None = Field(default=None, max_length=32)
    cccd: str | None = Field(default=None, max_length=32)
    status: HouseholdStatus | None = None
    note: str | None = None


class HouseholdPublic(HouseholdBase):
    household_id: int
    created_at: datetime
    updated_at: datetime


class HouseholdsPublic(SQLModel):
    data: list[HouseholdPublic]
    count: int


class Household(HouseholdBase, table=True):
    household_id: int = Field(primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    residents: list[User] = Relationship(back_populates="household")
    feedbacks: list["Feedback"] = Relationship(back_populates="household")
    notification_targets: list["NotificationTarget"] = Relationship(
        back_populates="household"
    )


# =============================================================================
# FEEDBACK SYSTEM
# =============================================================================


class FeedbackCategoryBase(SQLModel):
    name: str = Field(unique=True, max_length=64)


class FeedbackCategoryCreate(FeedbackCategoryBase):
    pass


class FeedbackCategoryPublic(FeedbackCategoryBase):
    category_id: int


class FeedbackCategory(FeedbackCategoryBase, table=True):
    category_id: int = Field(primary_key=True)
    feedbacks: list["Feedback"] = Relationship(back_populates="category")


class FeedbackStatusBase(SQLModel):
    name: str = Field(
        unique=True, max_length=32, description="Submitted/In-Progress/Resolved/Closed"
    )
    description: str | None = Field(default=None, max_length=255)


class FeedbackStatusCreate(FeedbackStatusBase):
    pass


class FeedbackStatusPublic(FeedbackStatusBase):
    status_id: int


class FeedbackStatus(FeedbackStatusBase, table=True):
    status_id: int = Field(primary_key=True)
    feedbacks: list["Feedback"] = Relationship(back_populates="status")


class FeedbackBase(SQLModel):
    title: str = Field(max_length=200)
    content: str | None = None
    priority: PriorityLevel = Field(default=PriorityLevel.MEDIUM)


class FeedbackCreate(FeedbackBase):
    household_id: int
    category_id: int


class FeedbackUpdate(SQLModel):
    title: str | None = Field(default=None, max_length=200)
    content: str | None = None
    category_id: int | None = None
    status_id: int | None = None
    priority: PriorityLevel | None = None
    assigned_admin_id: int | None = None


class FeedbackPublic(FeedbackBase):
    feedback_id: int
    household_id: int
    category_id: int
    status_id: int
    created_by_user_id: int
    assigned_admin_id: int | None
    created_at: datetime
    updated_at: datetime


class FeedbacksPublic(SQLModel):
    data: list[FeedbackPublic]
    count: int


class Feedback(FeedbackBase, table=True):
    feedback_id: int = Field(primary_key=True)
    household_id: int = Field(foreign_key="households.household_id")
    category_id: int = Field(foreign_key="feedback_category.category_id")
    status_id: int = Field(foreign_key="feedback_status.status_id")
    created_by_user_id: int = Field(foreign_key="users.user_id")
    assigned_admin_id: int | None = Field(default=None, foreign_key="users.user_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    household: Household = Relationship(back_populates="feedbacks")
    category: FeedbackCategory = Relationship(back_populates="feedbacks")
    status: FeedbackStatus = Relationship(back_populates="feedbacks")
    created_by_user: User = Relationship(back_populates="created_feedbacks")
    assigned_admin: User | None = Relationship(back_populates="assigned_feedbacks")
    attachments: list["FeedbackAttachment"] = Relationship(back_populates="feedback")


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
    attachment_id: int = Field(primary_key=True)
    feedback_id: int = Field(foreign_key="feedback.feedback_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    feedback: Feedback = Relationship(back_populates="attachments")


# =============================================================================
# NOTICE SYSTEM
# =============================================================================


class NoticeBase(SQLModel):
    title: str = Field(max_length=200)
    content: str


class NoticeCreate(NoticeBase):
    pass


class NoticeUpdate(NoticeBase):
    title: str | None = Field(default=None, max_length=200)
    content: str | None = None


class NoticePublic(NoticeBase):
    notice_id: int
    created_by_user_id: int
    created_at: datetime
    updated_at: datetime


class NoticesPublic(SQLModel):
    data: list[NoticePublic]
    count: int


class Notice(NoticeBase, table=True):
    notice_id: int = Field(primary_key=True)
    created_by_user_id: int = Field(foreign_key="users.user_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    created_by_user: User = Relationship(back_populates="created_notices")
    notification_targets: list["NotificationTarget"] = Relationship(
        back_populates="notice"
    )


class NotificationTargetBase(SQLModel):
    delivered_at: datetime | None = None
    read_at: datetime | None = None


class NotificationTargetCreate(NotificationTargetBase):
    notice_id: int
    household_id: int


class NotificationTargetPublic(NotificationTargetBase):
    notice_id: int
    household_id: int


class NotificationTarget(NotificationTargetBase, table=True):
    notice_id: int = Field(foreign_key="notice.notice_id", primary_key=True)
    household_id: int = Field(foreign_key="households.household_id", primary_key=True)

    # Relationships
    notice: Notice = Relationship(back_populates="notification_targets")
    household: Household = Relationship(back_populates="notification_targets")


# =============================================================================
# AUDIT LOG
# =============================================================================


class AuditLogBase(SQLModel):
    action: str = Field(
        max_length=64, description="e.g., create_household, update_feedback_status"
    )
    ref_table: str = Field(max_length=64, description="households/feedback/notice/...")
    ref_id: str = Field(max_length=64, description="Record ID")
    diff: str | None = Field(default=None, description="Change details")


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
    audit_id: int = Field(primary_key=True)
    actor_user_id: int = Field(foreign_key="users.user_id")
    at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    actor_user: User = Relationship(back_populates="audit_logs")


# =============================================================================
# AUTHENTICATION & UTILITY MODELS
# =============================================================================


class Message(SQLModel):
    message: str


class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(SQLModel):
    sub: str | None = None


class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=40)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=40)
    new_password: str = Field(min_length=8, max_length=40)
