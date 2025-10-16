import logging
from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.security import OAuth2PasswordBearer
from starlette.middleware.cors import CORSMiddleware

from app.v1.api import api_router as v1_api_router
from app.core.config import settings
from app.core.lifespan.events import lifespan
from app.core.health.router import router as health_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def custom_generate_unique_id(route: APIRoute) -> str:
    return f"{route.tags[0]}-{route.name}"

# Configure OAuth2 security scheme
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login/access-token"
)

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
    lifespan=lifespan,
)

# Set all CORS enabled origins
if settings.all_cors_origins:
    logger = logging.getLogger(__name__)
    logger.info(f"🌐 CORS Origins configured: {settings.all_cors_origins}")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.all_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
else:
    logger = logging.getLogger(__name__)
    logger.warning("⚠️ No CORS origins configured!")

# Include routers
app.include_router(health_router)  # Health checks at root level
app.include_router(v1_api_router, prefix=settings.API_V1_STR)
