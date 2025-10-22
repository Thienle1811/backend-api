"""
Feedbacks Service - Business Logic Layer
"""
# from datetime import datetime  # Temporarily commented out until migration
from typing import Optional, Dict, Any

from fastapi import HTTPException

from app.v1.features.auth.models import User
from app.core.models import UserRole
from app.v1.features.feedbacks.repository import FeedbacksRepository
from app.v1.features.feedbacks.models import (
    FeedbackCreate,
    FeedbackUpdate,
    FeedbackStatusUpdate,
    FeedbacksPublic,
    FeedbackCategoryCreate,
    FeedbackCategoryUpdate,
    FeedbackCategoryPublic,
    FeedbackStatusCreate,
    FeedbackStatusPublic,
)
from app.core.models import Message


class FeedbacksService:
    def __init__(self, repository: FeedbacksRepository):
        self.repository = repository

    def get_feedbacks(
        self,
        skip: int = 0,
        limit: int = 100,
        household_id: Optional[int] = None,
        building_id: Optional[int] = None,
        status_id: Optional[int] = None,
        category_id: Optional[int] = None,
    ) -> FeedbacksPublic:
        """Get feedbacks with optional filtering"""
        feedbacks, count = self.repository.get_feedbacks(
            skip=skip, limit=limit, household_id=household_id,
            building_id=building_id, status_id=status_id, category_id=category_id
        )
        return FeedbacksPublic(data=feedbacks, count=count)

    def create_feedback(self, building_id: int, feedback_in: FeedbackCreate, current_user: User) -> dict:
        """Create new feedback for a specific building"""
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f"🔍 Creating feedback for user: {current_user.username} (ID: {current_user.user_id})")
        logger.info(f"📊 User role: {current_user.role}")
        logger.info(f"🏠 User household_id: {current_user.household_id}")
        logger.info(f"🏢 User building_id: {current_user.building_id}")
        logger.info(f"🏢 Requested building_id: {building_id}")
        logger.info("📝 Feedback data validation:")
        logger.info(f"   - title: {getattr(feedback_in, 'title', 'NOT_PROVIDED')}")
        logger.info(f"   - content: {getattr(feedback_in, 'content', 'NOT_PROVIDED')}")
        logger.info(f"   - category_id: {getattr(feedback_in, 'category_id', 'NOT_PROVIDED')}")
        logger.info(f"   - household_id: {getattr(feedback_in, 'household_id', 'NOT_PROVIDED')}")
        logger.info(f"   - building_id: {getattr(feedback_in, 'building_id', 'NOT_PROVIDED')}")
        logger.info(f"   - priority: {getattr(feedback_in, 'priority', 'NOT_PROVIDED')}")
        
        if current_user.role != UserRole.RESIDENT:
            logger.warning(f"❌ Access denied: User {current_user.username} has role {current_user.role}, expected RESIDENT")
            raise HTTPException(
                status_code=403,
                detail="Chỉ cư dân mới có thể tạo phản hồi",
            )

        if not current_user.household_id:
            logger.warning(f"❌ No household_id: User {current_user.username} has no household_id")
            raise HTTPException(
                status_code=400,
                detail="Không có hộ gia đình nào được liên kết với người dùng này",
            )

        # Validate building_id matches user's building
        if current_user.building_id != building_id:
            logger.warning(f"❌ Building access denied: User {current_user.username} (building_id: {current_user.building_id}) tried to create feedback for building {building_id}")
            raise HTTPException(
                status_code=403,
                detail="Không có quyền tạo phản hồi cho tòa nhà này",
            )
        
        logger.info(f"✅ Building access granted for user: {current_user.username}")

        # Verify the feedback is for the user's household
        if feedback_in.household_id != current_user.household_id:
            raise HTTPException(
                status_code=403,
                detail="Chỉ có thể tạo phản hồi cho hộ gia đình của bạn",
            )

        # Set building_id from path parameter
        feedback_in.building_id = building_id

        return self.repository.create_feedback(
            feedback_in=feedback_in,
            created_by_user_id=current_user.user_id,
        )

    def get_feedback(self, building_id: int, feedback_id: int, current_user: User) -> dict:
        """Get feedback by ID for a specific building"""
        feedback = self.repository.get_feedback(feedback_id=feedback_id)
        if not feedback:
            raise HTTPException(status_code=404, detail="Không tìm thấy phản hồi")

        # Validate building_id matches feedback's building
        if feedback.building_id != building_id:
            raise HTTPException(
                status_code=403,
                detail="Phản hồi không thuộc về tòa nhà này",
            )

        # Residents can only see their own feedbacks
        if current_user.role == UserRole.RESIDENT:
            if feedback.household_id != current_user.household_id:
                raise HTTPException(
                    status_code=403,
                    detail="Chỉ có thể xem phản hồi của hộ gia đình của bạn",
                )

        return feedback

    def update_feedback(self, building_id: int, feedback_id: int, feedback_in: FeedbackUpdate, current_user: User) -> dict:
        """Update feedback for a specific building"""
        feedback = self.repository.get_feedback(feedback_id=feedback_id)
        if not feedback:
            raise HTTPException(status_code=404, detail="Không tìm thấy phản hồi")

        # Validate building_id matches feedback's building
        if feedback.building_id != building_id:
            raise HTTPException(
                status_code=403,
                detail="Phản hồi không thuộc về tòa nhà này",
            )

        if current_user.role == UserRole.RESIDENT:
            # Residents can only update their own feedbacks
            if feedback.household_id != current_user.household_id:
                raise HTTPException(
                    status_code=403,
                    detail="Chỉ có thể cập nhật phản hồi của hộ gia đình của bạn",
                )

            # Residents can only update limited fields
            allowed_fields = {"title", "content", "priority"}
            update_data = feedback_in.model_dump(exclude_unset=True)
            restricted_data = {k: v for k, v in update_data.items() if k in allowed_fields}

            if restricted_data != update_data:
                raise HTTPException(
                    status_code=403,
                    detail="Cư dân chỉ có thể cập nhật tiêu đề, nội dung và mức độ ưu tiên",
                )

        return self.repository.update_feedback(db_feedback=feedback, feedback_in=feedback_in)

    def delete_feedback(self, feedback_id: int) -> Message:
        """Delete feedback"""
        feedback = self.repository.get_feedback(feedback_id=feedback_id)
        if not feedback:
            raise HTTPException(status_code=404, detail="Không tìm thấy phản hồi")

        success = self.repository.delete_feedback(feedback_id=feedback_id)
        if not success:
            raise HTTPException(status_code=400, detail="Không thể xóa phản hồi")

        return Message(message="Feedback deleted successfully")

    def get_my_feedback_history(self, current_user: User, skip: int = 0, limit: int = 100) -> FeedbacksPublic:
        """Get current user's feedback history"""
        if current_user.role != UserRole.RESIDENT:
            raise HTTPException(
                status_code=403,
                detail="Chỉ cư dân mới có thể truy cập lịch sử phản hồi",
            )

        if not current_user.household_id:
            raise HTTPException(
                status_code=404,
                detail="Không có hộ gia đình nào được liên kết với người dùng này",
            )

        feedbacks, count = self.repository.get_feedbacks(
            skip=skip, limit=limit, household_id=current_user.household_id
        )
        return FeedbacksPublic(data=feedbacks, count=count)

    def get_feedback_dashboard_stats(self) -> Dict[str, Any]:
        """Get feedback statistics for dashboard"""
        from sqlmodel import func, select
        from app.v1.features.feedbacks.models import Feedback

        # Get total feedbacks
        total_feedbacks = self.repository.session.exec(select(func.count()).select_from(Feedback)).one()

        # Get feedbacks by status
        status_stats = {}
        statuses = self.repository.get_feedback_statuses()
        for status in statuses:
            count = self.repository.session.exec(
                select(func.count())
                .select_from(Feedback)
                .where(Feedback.status_id == status.status_id)
            ).one()
            status_stats[status.name] = count

        # Get feedbacks by category
        category_stats = {}
        categories = self.repository.get_feedback_categories()
        for category in categories:
            count = self.repository.session.exec(
                select(func.count())
                .select_from(Feedback)
                .where(Feedback.category_id == category.category_id)
            ).one()
            category_stats[category.name] = count

        return {
            "total_feedbacks": total_feedbacks,
            "by_status": status_stats,
            "by_category": category_stats,
        }

    def get_feedback_dashboard_stats_by_building(self, building_id: int) -> Dict[str, Any]:
        """Get feedback statistics for a specific building dashboard"""
        from sqlmodel import func, select
        from app.v1.features.feedbacks.models import Feedback

        # Get total feedbacks for this building
        total_feedbacks = self.repository.session.exec(
            select(func.count())
            .select_from(Feedback)
            .where(Feedback.building_id == building_id)
        ).one()

        # Get feedbacks by status for this building
        status_stats = {}
        statuses = self.repository.get_feedback_statuses()
        for status in statuses:
            count = self.repository.session.exec(
                select(func.count())
                .select_from(Feedback)
                .where(
                    Feedback.status_id == status.status_id,
                    Feedback.building_id == building_id
                )
            ).one()
            status_stats[status.name] = count

        # Get feedbacks by category for this building
        category_stats = {}
        categories = self.repository.get_feedback_categories()
        for category in categories:
            count = self.repository.session.exec(
                select(func.count())
                .select_from(Feedback)
                .where(
                    Feedback.category_id == category.category_id,
                    Feedback.building_id == building_id
                )
            ).one()
            category_stats[category.name] = count

        return {
            "building_id": building_id,
            "total_feedbacks": total_feedbacks,
            "by_status": status_stats,
            "by_category": category_stats,
        }

    # Category methods
    def get_feedback_categories(self) -> list[FeedbackCategoryPublic]:
        """Get all feedback categories"""
        categories = self.repository.get_feedback_categories()
        return categories

    def create_feedback_category(self, category_in: FeedbackCategoryCreate) -> FeedbackCategoryPublic:
        """Create feedback category"""
        return self.repository.create_feedback_category(category_in=category_in)

    def update_feedback_category(self, category_id: int, category_in: FeedbackCategoryUpdate, current_user: User) -> dict:
        """Update feedback category"""
        # Only admins can update categories
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=403,
                detail="Chỉ quản trị viên mới có thể cập nhật danh mục phản hồi",
            )

        category = self.repository.get_feedback_category(category_id=category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Không tìm thấy danh mục phản hồi")

        # Check if new name conflicts with existing category (if name is being updated)
        if category_in.name and category_in.name != category.name:
            existing_category = self.repository.get_feedback_category_by_name(category_in.name)
            if existing_category:
                raise HTTPException(
                    status_code=400,
                    detail="Tên danh mục đã tồn tại"
                )

        # Update the category
        update_data = category_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(category, field, value)
        
        # category.updated_at = datetime.utcnow()  # Temporarily commented out until migration
        
        self.repository.session.add(category)
        self.repository.session.commit()
        self.repository.session.refresh(category)
        
        return category

    def delete_feedback_category(self, category_id: int, current_user: User) -> Message:
        """Delete feedback category"""
        # Only admins can delete categories
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=403,
                detail="Chỉ quản trị viên mới có thể xóa danh mục phản hồi",
            )

        category = self.repository.get_feedback_category(category_id=category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Không tìm thấy danh mục phản hồi")

        # Check if category is being used by any feedbacks
        from sqlmodel import select, func
        from app.v1.features.feedbacks.models import Feedback
        
        feedback_count = self.repository.session.exec(
            select(func.count()).select_from(Feedback).where(Feedback.category_id == category_id)
        ).one()
        
        if feedback_count > 0:
            raise HTTPException(
                status_code=400,
                detail=f"Không thể xóa danh mục này vì có {feedback_count} phản hồi đang sử dụng"
            )

        success = self.repository.delete_feedback_category(category_id=category_id)
        if not success:
            raise HTTPException(status_code=400, detail="Không thể xóa danh mục phản hồi")

        return Message(message="Danh mục phản hồi đã được xóa thành công")

    # Status methods
    def get_feedback_statuses(self) -> list[FeedbackStatusPublic]:
        """Get all feedback statuses"""
        statuses = self.repository.get_feedback_statuses()
        return statuses

    def create_feedback_status(self, status_in: FeedbackStatusCreate) -> FeedbackStatusPublic:
        """Create feedback status"""
        return self.repository.create_feedback_status(status_in=status_in)

    def delete_feedback_status(self, status_id: int, current_user: User) -> Message:
        """Delete feedback status"""
        # Only admins can delete statuses
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=403,
                detail="Chỉ quản trị viên mới có thể xóa trạng thái phản hồi",
            )

        status = self.repository.get_feedback_status(status_id=status_id)
        if not status:
            raise HTTPException(status_code=404, detail="Không tìm thấy trạng thái phản hồi")

        # Check if status is being used by any feedbacks
        from sqlmodel import select, func
        from app.v1.features.feedbacks.models import Feedback
        
        feedback_count = self.repository.session.exec(
            select(func.count()).select_from(Feedback).where(Feedback.status_id == status_id)
        ).one()
        
        if feedback_count > 0:
            raise HTTPException(
                status_code=400,
                detail=f"Không thể xóa trạng thái này vì có {feedback_count} phản hồi đang sử dụng"
            )

        success = self.repository.delete_feedback_status(status_id=status_id)
        if not success:
            raise HTTPException(status_code=400, detail="Không thể xóa trạng thái phản hồi")

        return Message(message="Trạng thái phản hồi đã được xóa thành công")

    def update_feedback_status(self, feedback_id: int, status_in: FeedbackStatusUpdate, current_user: User) -> dict:
        """Update feedback status"""
        feedback = self.repository.get_feedback(feedback_id=feedback_id)
        if not feedback:
            raise HTTPException(status_code=404, detail="Không tìm thấy phản hồi")

        # Only admins can update status
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=403,
                detail="Chỉ quản trị viên mới có thể cập nhật trạng thái phản hồi",
            )

        # Verify the status exists
        status = self.repository.get_feedback_status(status_id=status_in.status_id)
        if not status:
            raise HTTPException(status_code=400, detail="Trạng thái không hợp lệ")

        # Update the feedback status
        feedback.status_id = status_in.status_id
        # feedback.updated_at = datetime.utcnow()  # Temporarily commented out until migration
        
        self.repository.session.add(feedback)
        self.repository.session.commit()
        self.repository.session.refresh(feedback)
        
        return feedback

    def get_feedbacks_by_building(self, building_id: int, skip: int, limit: int) -> FeedbacksPublic:
        """Get feedbacks for a specific building"""
        feedbacks, count = self.repository.get_feedbacks_by_building(building_id=building_id, skip=skip, limit=limit)
        return FeedbacksPublic(data=feedbacks, count=count)

    def get_feedbacks_by_building_and_household(self, building_id: int, household_id: int, skip: int, limit: int) -> FeedbacksPublic:
        """Get feedbacks for a specific building and household"""
        feedbacks, count = self.repository.get_feedbacks_by_building_and_household(
            building_id=building_id, 
            household_id=household_id, 
            skip=skip, 
            limit=limit
        )
        return FeedbacksPublic(data=feedbacks, count=count)
