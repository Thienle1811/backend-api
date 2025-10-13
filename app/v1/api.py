"""
API Version 1 Router Aggregation
"""

from fastapi import APIRouter

from app.v1.features.auth.router import router as auth_router
from app.v1.features.users.router import router as users_router
from app.v1.features.buildings.router import router as buildings_router
from app.v1.features.households.router import router as households_router
from app.v1.features.feedbacks.router import router as feedbacks_router
from app.v1.features.notices.router import router as notices_router

api_router = APIRouter()

# Authentication
api_router.include_router(auth_router)

# User management
api_router.include_router(users_router)

# Building management
api_router.include_router(buildings_router)

# Apartment management
api_router.include_router(households_router)
api_router.include_router(feedbacks_router)
api_router.include_router(notices_router)
