import logging
from fastapi import FastAPI, Request
from fastapi.routing import APIRoute
from fastapi.security import OAuth2PasswordBearer
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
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

# Add custom exception handler for validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger = logging.getLogger(__name__)
    logger.error(f"❌ Validation error on {request.method} {request.url}")
    logger.error(f"❌ Request body: {await request.body()}")
    logger.error(f"❌ Validation errors: {exc.errors()}")
    
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Validation error",
            "errors": exc.errors(),
            "body": str(await request.body())
        }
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
