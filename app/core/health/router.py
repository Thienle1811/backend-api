"""
Health Check Router
"""
from datetime import datetime

from fastapi import APIRouter
from sqlmodel import text, Session

from app.core.deps import SessionDep
from app.core.config import settings
from app.core.health.schemas import HealthCheck, HealthStatus, ServiceHealth, DatabaseHealth

router = APIRouter(prefix="/health", tags=["health"])


def check_database_health(session: Session) -> DatabaseHealth:
    """Check database health"""
    try:
        import time
        start_time = time.time()
        
        # Simple query to test database connectivity
        result = session.exec(text("SELECT 1")).first()
        
        response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
        
        if result:
            return DatabaseHealth(
                status=HealthStatus.HEALTHY,
                response_time_ms=round(response_time, 2)
            )
        else:
            return DatabaseHealth(
                status=HealthStatus.UNHEALTHY,
                error="Database query returned no result"
            )
    except Exception as e:
        return DatabaseHealth(
            status=HealthStatus.UNHEALTHY,
            error=str(e)
        )


@router.get("/", response_model=HealthCheck)
def health_check() -> HealthCheck:
    """
    Basic health check endpoint
    """
    return HealthCheck(
        status=HealthStatus.HEALTHY,
        timestamp=datetime.now(),
        version=settings.PROJECT_VERSION,
        environment=settings.ENVIRONMENT,
        checks={}
    )


@router.get("/ready", response_model=ServiceHealth)
def readiness_check(session: SessionDep) -> ServiceHealth:
    """
    Readiness check - includes database connectivity
    """
    db_health = check_database_health(session)
    
    overall_status = HealthStatus.HEALTHY
    if db_health.status == HealthStatus.UNHEALTHY:
        overall_status = HealthStatus.UNHEALTHY
    elif db_health.status == HealthStatus.DEGRADED:
        overall_status = HealthStatus.DEGRADED
    
    return ServiceHealth(
        database=db_health,
        overall=overall_status
    )


@router.get("/live", response_model=HealthCheck)
def liveness_check() -> HealthCheck:
    """
    Liveness check - basic application health
    """
    return HealthCheck(
        status=HealthStatus.HEALTHY,
        timestamp=datetime.now(),
        version=settings.PROJECT_VERSION,
        environment=settings.ENVIRONMENT,
        checks={}
    )
