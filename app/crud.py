import uuid
from typing import Any

from sqlmodel import Session, select, func

from app.core.security import get_password_hash, verify_password
from app.models import (
    # Legacy models
    User,
    UserCreate,
    UserUpdate,
    # Apartment models
    Household,
    HouseholdCreate,
    HouseholdUpdate,
    Feedback,
    FeedbackCreate,
    FeedbackUpdate,
    FeedbackCategory,
    FeedbackCategoryCreate,
    FeedbackStatus,
    FeedbackStatusCreate,
    Notice,
    NoticeCreate,
    NoticeUpdate,
    NotificationTarget,
    NotificationTargetCreate,
    AuditLog,
    AuditLogCreate,
)


def create_user(*, session: Session, user_create: UserCreate) -> User:
    db_obj = User.model_validate(
        user_create, update={"hashed_password": get_password_hash(user_create.password)}
    )
    session.add(db_obj)
    session.commit()
    session.refresh(db_obj)
    return db_obj


def update_user(*, session: Session, db_user: User, user_in: UserUpdate) -> Any:
    user_data = user_in.model_dump(exclude_unset=True)
    extra_data = {}
    if "password" in user_data:
        password = user_data["password"]
        hashed_password = get_password_hash(password)
        extra_data["hashed_password"] = hashed_password
    db_user.sqlmodel_update(user_data, update=extra_data)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def get_user_by_email(*, session: Session, email: str) -> User | None:
    statement = select(User).where(User.email == email)
    session_user = session.exec(statement).first()
    return session_user


def authenticate(*, session: Session, email: str, password: str) -> User | None:
    db_user = get_user_by_email(session=session, email=email)
    if not db_user:
        return None
    if not verify_password(password, db_user.hashed_password):
        return None
    return db_user


# =============================================================================
# HOUSEHOLD CRUD OPERATIONS
# =============================================================================


def create_household(*, session: Session, household_in: HouseholdCreate) -> Household:
    """Create a new household"""
    db_household = Household.model_validate(household_in)
    session.add(db_household)
    session.commit()
    session.refresh(db_household)
    return db_household


def get_household(*, session: Session, household_id: int) -> Household | None:
    """Get household by ID"""
    return session.get(Household, household_id)


def get_household_by_code(*, session: Session, code: str) -> Household | None:
    """Get household by code"""
    statement = select(Household).where(Household.code == code)
    return session.exec(statement).first()


def get_households(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 100,
    building: str | None = None,
    status: str | None = None,
) -> tuple[list[Household], int]:
    """Get households with optional filtering"""
    statement = select(Household)
    count_statement = select(func.count()).select_from(Household)

    if building:
        statement = statement.where(Household.building == building)
        count_statement = count_statement.where(Household.building == building)

    if status:
        statement = statement.where(Household.status == status)
        count_statement = count_statement.where(Household.status == status)

    count = session.exec(count_statement).one()
    households = session.exec(statement.offset(skip).limit(limit)).all()

    return households, count


def update_household(
    *, session: Session, db_household: Household, household_in: HouseholdUpdate
) -> Household:
    """Update household"""
    household_data = household_in.model_dump(exclude_unset=True)
    db_household.sqlmodel_update(household_data)
    session.add(db_household)
    session.commit()
    session.refresh(db_household)
    return db_household


def delete_household(*, session: Session, household_id: int) -> bool:
    """Delete household"""
    household = session.get(Household, household_id)
    if not household:
        return False
    session.delete(household)
    session.commit()
    return True


# =============================================================================
# FEEDBACK CRUD OPERATIONS
# =============================================================================


def create_feedback(
    *, session: Session, feedback_in: FeedbackCreate, created_by_user_id: int
) -> Feedback:
    """Create a new feedback"""
    # Get default "Submitted" status
    submitted_status = session.exec(
        select(FeedbackStatus).where(FeedbackStatus.name == "Submitted")
    ).first()
    if not submitted_status:
        # Create default status if not exists
        submitted_status = FeedbackStatus(
            name="Submitted", description="Feedback has been submitted"
        )
        session.add(submitted_status)
        session.commit()
        session.refresh(submitted_status)

    db_feedback = Feedback.model_validate(
        feedback_in,
        update={
            "created_by_user_id": created_by_user_id,
            "status_id": submitted_status.status_id,
        },
    )
    session.add(db_feedback)
    session.commit()
    session.refresh(db_feedback)
    return db_feedback


def get_feedback(*, session: Session, feedback_id: int) -> Feedback | None:
    """Get feedback by ID"""
    return session.get(Feedback, feedback_id)


def get_feedbacks(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 100,
    household_id: int | None = None,
    status_id: int | None = None,
    category_id: int | None = None,
) -> tuple[list[Feedback], int]:
    """Get feedbacks with optional filtering"""
    statement = select(Feedback)
    count_statement = select(func.count()).select_from(Feedback)

    if household_id:
        statement = statement.where(Feedback.household_id == household_id)
        count_statement = count_statement.where(Feedback.household_id == household_id)

    if status_id:
        statement = statement.where(Feedback.status_id == status_id)
        count_statement = count_statement.where(Feedback.status_id == status_id)

    if category_id:
        statement = statement.where(Feedback.category_id == category_id)
        count_statement = count_statement.where(Feedback.category_id == category_id)

    # Order by newest first
    statement = statement.order_by(Feedback.created_at.desc())

    count = session.exec(count_statement).one()
    feedbacks = session.exec(statement.offset(skip).limit(limit)).all()

    return feedbacks, count


def update_feedback(
    *, session: Session, db_feedback: Feedback, feedback_in: FeedbackUpdate
) -> Feedback:
    """Update feedback"""
    feedback_data = feedback_in.model_dump(exclude_unset=True)
    db_feedback.sqlmodel_update(feedback_data)
    session.add(db_feedback)
    session.commit()
    session.refresh(db_feedback)
    return db_feedback


def delete_feedback(*, session: Session, feedback_id: int) -> bool:
    """Delete feedback"""
    feedback = session.get(Feedback, feedback_id)
    if not feedback:
        return False
    session.delete(feedback)
    session.commit()
    return True


# =============================================================================
# FEEDBACK CATEGORY CRUD OPERATIONS
# =============================================================================


def create_feedback_category(
    *, session: Session, category_in: FeedbackCategoryCreate
) -> FeedbackCategory:
    """Create feedback category"""
    db_category = FeedbackCategory.model_validate(category_in)
    session.add(db_category)
    session.commit()
    session.refresh(db_category)
    return db_category


def get_feedback_categories(*, session: Session) -> list[FeedbackCategory]:
    """Get all feedback categories"""
    statement = select(FeedbackCategory)
    return session.exec(statement).all()


def get_feedback_category(
    *, session: Session, category_id: int
) -> FeedbackCategory | None:
    """Get feedback category by ID"""
    return session.get(FeedbackCategory, category_id)


# =============================================================================
# FEEDBACK STATUS CRUD OPERATIONS
# =============================================================================


def create_feedback_status(
    *, session: Session, status_in: FeedbackStatusCreate
) -> FeedbackStatus:
    """Create feedback status"""
    db_status = FeedbackStatus.model_validate(status_in)
    session.add(db_status)
    session.commit()
    session.refresh(db_status)
    return db_status


def get_feedback_statuses(*, session: Session) -> list[FeedbackStatus]:
    """Get all feedback statuses"""
    statement = select(FeedbackStatus)
    return session.exec(statement).all()


def get_feedback_status(*, session: Session, status_id: int) -> FeedbackStatus | None:
    """Get feedback status by ID"""
    return session.get(FeedbackStatus, status_id)


# =============================================================================
# NOTICE CRUD OPERATIONS
# =============================================================================


def create_notice(
    *, session: Session, notice_in: NoticeCreate, created_by_user_id: int
) -> Notice:
    """Create a new notice"""
    db_notice = Notice.model_validate(
        notice_in, update={"created_by_user_id": created_by_user_id}
    )
    session.add(db_notice)
    session.commit()
    session.refresh(db_notice)
    return db_notice


def get_notice(*, session: Session, notice_id: int) -> Notice | None:
    """Get notice by ID"""
    return session.get(Notice, notice_id)


def get_notices(
    *, session: Session, skip: int = 0, limit: int = 100
) -> tuple[list[Notice], int]:
    """Get notices ordered by newest first"""
    statement = select(Notice).order_by(Notice.created_at.desc())
    count_statement = select(func.count()).select_from(Notice)

    count = session.exec(count_statement).one()
    notices = session.exec(statement.offset(skip).limit(limit)).all()

    return notices, count


def update_notice(
    *, session: Session, db_notice: Notice, notice_in: NoticeUpdate
) -> Notice:
    """Update notice"""
    notice_data = notice_in.model_dump(exclude_unset=True)
    db_notice.sqlmodel_update(notice_data)
    session.add(db_notice)
    session.commit()
    session.refresh(db_notice)
    return db_notice


def delete_notice(*, session: Session, notice_id: int) -> bool:
    """Delete notice"""
    notice = session.get(Notice, notice_id)
    if not notice:
        return False
    session.delete(notice)
    session.commit()
    return True


# =============================================================================
# NOTIFICATION TARGET CRUD OPERATIONS
# =============================================================================


def create_notification_target(
    *, session: Session, target_in: NotificationTargetCreate
) -> NotificationTarget:
    """Create notification target"""
    db_target = NotificationTarget.model_validate(target_in)
    session.add(db_target)
    session.commit()
    session.refresh(db_target)
    return db_target


def get_notification_targets_by_notice(
    *, session: Session, notice_id: int
) -> list[NotificationTarget]:
    """Get notification targets for a notice"""
    statement = select(NotificationTarget).where(
        NotificationTarget.notice_id == notice_id
    )
    return session.exec(statement).all()


def get_notification_targets_by_household(
    *, session: Session, household_id: int
) -> list[NotificationTarget]:
    """Get notification targets for a household"""
    statement = select(NotificationTarget).where(
        NotificationTarget.household_id == household_id
    )
    return session.exec(statement).all()


def mark_notice_as_read(*, session: Session, notice_id: int, household_id: int) -> bool:
    """Mark notice as read by household"""
    target = session.exec(
        select(NotificationTarget).where(
            NotificationTarget.notice_id == notice_id,
            NotificationTarget.household_id == household_id,
        )
    ).first()

    if not target:
        return False

    target.read_at = func.now()
    session.add(target)
    session.commit()
    return True


# =============================================================================
# AUDIT LOG CRUD OPERATIONS
# =============================================================================


def create_audit_log(*, session: Session, audit_in: AuditLogCreate) -> AuditLog:
    """Create audit log entry"""
    db_audit = AuditLog.model_validate(audit_in)
    session.add(db_audit)
    session.commit()
    session.refresh(db_audit)
    return db_audit


def get_audit_logs(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 100,
    ref_table: str | None = None,
    ref_id: str | None = None,
) -> tuple[list[AuditLog], int]:
    """Get audit logs with optional filtering"""
    statement = select(AuditLog).order_by(AuditLog.at.desc())
    count_statement = select(func.count()).select_from(AuditLog)

    if ref_table:
        statement = statement.where(AuditLog.ref_table == ref_table)
        count_statement = count_statement.where(AuditLog.ref_table == ref_table)

    if ref_id:
        statement = statement.where(AuditLog.ref_id == ref_id)
        count_statement = count_statement.where(AuditLog.ref_id == ref_id)

    count = session.exec(count_statement).one()
    audit_logs = session.exec(statement.offset(skip).limit(limit)).all()

    return audit_logs, count
