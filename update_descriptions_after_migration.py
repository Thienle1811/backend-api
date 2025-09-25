"""
Update descriptions after migration is applied
Run this script after running the database migrations
"""
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlmodel import Session, select
from app.core.database import engine
from app.v1.features.feedbacks.models import FeedbackCategory, FeedbackStatus

def update_descriptions():
    """Update category and status descriptions after migration"""
    with Session(engine) as session:
        print("🔄 Updating category descriptions...")
        
        # Update category descriptions
        category_updates = {
            "Bảo trì": "Yêu cầu bảo trì chung",
            "Hệ thống nước": "Vấn đề và sửa chữa hệ thống nước",
            "Hệ thống điện": "Vấn đề và sửa chữa điện",
            "An ninh": "Vấn đề và mối quan tâm về an ninh",
            "Vệ sinh": "Yêu cầu vệ sinh và làm sạch",
            "Tiếng ồn": "Khiếu nại về tiếng ồn",
            "Khác": "Các vấn đề khác"
        }
        
        for name, description in category_updates.items():
            statement = select(FeedbackCategory).where(FeedbackCategory.name == name)
            category = session.exec(statement).first()
            if category:
                category.description = description
                session.add(category)
                print(f"✅ Updated category: {name}")
        
        print("🔄 Updating status descriptions...")
        
        # Update status descriptions
        status_updates = {
            "Open": "Phản hồi mới được gửi",
            "In Progress": "Phản hồi đang được xử lý",
            "Pending Review": "Chờ quản trị viên xem xét",
            "Resolved": "Phản hồi đã được giải quyết",
            "Closed": "Phản hồi đã đóng"
        }
        
        for name, description in status_updates.items():
            statement = select(FeedbackStatus).where(FeedbackStatus.name == name)
            status = session.exec(statement).first()
            if status:
                status.description = description
                session.add(status)
                print(f"✅ Updated status: {name}")
        
        # Commit all changes
        session.commit()
        print("✅ All descriptions updated successfully!")

if __name__ == "__main__":
    update_descriptions()
