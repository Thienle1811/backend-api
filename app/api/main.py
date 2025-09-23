from fastapi import APIRouter

from app.api.routes import feedbacks, households, login, notices, private, users, utils
from app.core.config import settings

api_router = APIRouter()

# Authentication
api_router.include_router(login.router)

# User management
api_router.include_router(users.router)

# Apartment management
api_router.include_router(households.router)
api_router.include_router(feedbacks.router)
api_router.include_router(notices.router)

# Legacy/utility routes
api_router.include_router(utils.router)

# Development routes
if settings.ENVIRONMENT == "local":
    api_router.include_router(private.router)
