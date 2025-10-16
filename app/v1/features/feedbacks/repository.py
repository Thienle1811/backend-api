"""
Feedbacks Repository - Data Access Layer
"""
from typing import Optional, Tuple

from sqlmodel import Session, select, func

from app.v1.features.feedbacks.models import (
    Feedback,
    FeedbackCreate,
    FeedbackUpdate,
    FeedbackCategory,
    FeedbackCategoryCreate,
    FeedbackStatus,
    FeedbackStatusCreate,
)


class FeedbacksRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_feedback(self, feedback_in: FeedbackCreate, created_by_user_id: int) -> Feedback:
        """Create a new feedback"""
        # Get default "Submitted" status
        submitted_status = self.session.exec(
            select(FeedbackStatus).where(FeedbackStatus.name == "Submitted")
        ).first()
        if not submitted_status:
            # Create default status if not exists
            submitted_status = FeedbackStatus(
                name="Submitted", description="Feedback has been submitted"
            )
            self.session.add(submitted_status)
            self.session.commit()
            self.session.refresh(submitted_status)

        # Validate building_id matches household's building
        if feedback_in.building_id:
            from app.v1.features.households.models import Household
            household = self.session.get(Household, feedback_in.household_id)
            if household and household.building_id != feedback_in.building_id:
                raise ValueError("building_id does not match household's building")

        db_feedback = Feedback.model_validate(
            feedback_in,
            update={
                "created_by_user_id": created_by_user_id,
                "status_id": submitted_status.status_id,
            },
        )
        self.session.add(db_feedback)
        self.session.commit()
        self.session.refresh(db_feedback)
        return db_feedback

    def get_feedback(self, feedback_id: int) -> Optional[Feedback]:
        """Get feedback by ID"""
        return self.session.get(Feedback, feedback_id)

    def get_feedbacks(
        self,
        skip: int = 0,
        limit: int = 100,
        household_id: Optional[int] = None,
        building_id: Optional[int] = None,
        status_id: Optional[int] = None,
        category_id: Optional[int] = None,
    ) -> Tuple[list[Feedback], int]:
        """Get feedbacks with optional filtering"""
        statement = select(Feedback)
        count_statement = select(func.count()).select_from(Feedback)

        if household_id:
            statement = statement.where(Feedback.household_id == household_id)
            count_statement = count_statement.where(Feedback.household_id == household_id)

        if building_id:
            statement = statement.where(Feedback.building_id == building_id)
            count_statement = count_statement.where(Feedback.building_id == building_id)

        if status_id:
            statement = statement.where(Feedback.status_id == status_id)
            count_statement = count_statement.where(Feedback.status_id == status_id)

        if category_id:
            statement = statement.where(Feedback.category_id == category_id)
            count_statement = count_statement.where(Feedback.category_id == category_id)

        # Order by newest first
        statement = statement.order_by(Feedback.created_at.desc())

        count = self.session.exec(count_statement).one()
        feedbacks = self.session.exec(statement.offset(skip).limit(limit)).all()

        return feedbacks, count

    def update_feedback(self, db_feedback: Feedback, feedback_in: FeedbackUpdate) -> Feedback:
        """Update feedback"""
        feedback_data = feedback_in.model_dump(exclude_unset=True)
        db_feedback.sqlmodel_update(feedback_data)
        self.session.add(db_feedback)
        self.session.commit()
        self.session.refresh(db_feedback)
        return db_feedback

    def delete_feedback(self, feedback_id: int) -> bool:
        """Delete feedback"""
        feedback = self.session.get(Feedback, feedback_id)
        if not feedback:
            return False
        self.session.delete(feedback)
        self.session.commit()
        return True

    def create_feedback_category(self, category_in: FeedbackCategoryCreate) -> FeedbackCategory:
        """Create feedback category"""
        db_category = FeedbackCategory.model_validate(category_in)
        self.session.add(db_category)
        self.session.commit()
        self.session.refresh(db_category)
        return db_category

    def get_feedback_categories(self) -> list[FeedbackCategory]:
        """Get all feedback categories"""
        statement = select(FeedbackCategory)
        return self.session.exec(statement).all()

    def get_feedback_category(self, category_id: int) -> Optional[FeedbackCategory]:
        """Get feedback category by ID"""
        return self.session.get(FeedbackCategory, category_id)

    def get_feedback_category_by_name(self, name: str) -> Optional[FeedbackCategory]:
        """Get feedback category by name"""
        statement = select(FeedbackCategory).where(FeedbackCategory.name == name)
        return self.session.exec(statement).first()

    def delete_feedback_category(self, category_id: int) -> bool:
        """Delete feedback category"""
        category = self.session.get(FeedbackCategory, category_id)
        if not category:
            return False
        self.session.delete(category)
        self.session.commit()
        return True

    def create_feedback_status(self, status_in: FeedbackStatusCreate) -> FeedbackStatus:
        """Create feedback status"""
        db_status = FeedbackStatus.model_validate(status_in)
        self.session.add(db_status)
        self.session.commit()
        self.session.refresh(db_status)
        return db_status

    def get_feedback_statuses(self) -> list[FeedbackStatus]:
        """Get all feedback statuses"""
        statement = select(FeedbackStatus)
        return self.session.exec(statement).all()

    def get_feedback_status(self, status_id: int) -> Optional[FeedbackStatus]:
        """Get feedback status by ID"""
        return self.session.get(FeedbackStatus, status_id)

    def delete_feedback_status(self, status_id: int) -> bool:
        """Delete feedback status"""
        status = self.session.get(FeedbackStatus, status_id)
        if not status:
            return False
        self.session.delete(status)
        self.session.commit()
        return True

    def get_feedbacks_by_building(self, building_id: int, skip: int, limit: int) -> Tuple[list[Feedback], int]:
        """Get feedbacks filtered by building_id"""
        count_statement = select(func.count()).select_from(Feedback).where(Feedback.building_id == building_id)
        count = self.session.exec(count_statement).one()

        statement = select(Feedback).where(Feedback.building_id == building_id).order_by(Feedback.created_at.desc()).offset(skip).limit(limit)
        feedbacks = self.session.exec(statement).all()

        return feedbacks, count

    def get_feedbacks_by_building_and_household(self, building_id: int, household_id: int, skip: int, limit: int) -> Tuple[list[Feedback], int]:
        """Get feedbacks filtered by building and household"""
        count_statement = select(func.count()).select_from(Feedback).where(
            Feedback.building_id == building_id,
            Feedback.household_id == household_id
        )
        count = self.session.exec(count_statement).one()

        statement = select(Feedback).where(
            Feedback.building_id == building_id,
            Feedback.household_id == household_id
        ).order_by(Feedback.created_at.desc()).offset(skip).limit(limit)
        feedbacks = self.session.exec(statement).all()

        return feedbacks, count