"""
Health Check Schemas
"""
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel


class HealthStatus(str, Enum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    DEGRADED = "degraded"


class HealthCheck(BaseModel):
    status: HealthStatus
    timestamp: datetime
    version: str
    environment: str
    checks: Dict[str, Any]


class DatabaseHealth(BaseModel):
    status: HealthStatus
    response_time_ms: Optional[float] = None
    error: Optional[str] = None


class ServiceHealth(BaseModel):
    database: DatabaseHealth
    overall: HealthStatus
