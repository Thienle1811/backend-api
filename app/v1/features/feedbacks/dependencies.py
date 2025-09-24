"""
Feedbacks Dependencies
"""
from fastapi import Depends

from app.core.deps import SessionDep
from app.v1.features.feedbacks.repository import FeedbacksRepository
from app.v1.features.feedbacks.service import FeedbacksService


def get_feedbacks_repository(session: SessionDep) -> FeedbacksRepository:
    """Get feedbacks repository"""
    return FeedbacksRepository(session=session)


def get_feedbacks_service(repository: FeedbacksRepository = Depends(get_feedbacks_repository)) -> FeedbacksService:
    """Get feedbacks service"""
    return FeedbacksService(repository=repository)
