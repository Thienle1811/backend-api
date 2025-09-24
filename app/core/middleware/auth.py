"""
Authentication Middleware
"""

from typing import Awaitable, Callable

from fastapi import Request, HTTPException, Response
from fastapi.security import HTTPBearer
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.security import verify_token


class AuthMiddleware(BaseHTTPMiddleware):
    """Authentication middleware for protected routes"""

    def __init__(self, app, protected_paths: list[str] | None = None):
        super().__init__(app)
        self.protected_paths = protected_paths or ["/api/v1"]
        self.security = HTTPBearer()

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        """Dispatch the middleware"""
        # Skip auth for public endpoints
        if not any(request.url.path.startswith(path) for path in self.protected_paths):
            return await call_next(request)

        # Skip auth for health checks and docs
        if request.url.path.startswith(("/health", "/docs", "/openapi.json", "/redoc")):
            return await call_next(request)

        # Extract and verify token
        try:
            authorization: str | None = request.headers.get("Authorization")
            if not authorization:
                raise HTTPException(
                    status_code=401, detail="Authorization header missing"
                )

            scheme, token = authorization.split()
            if scheme.lower() != "bearer":
                raise HTTPException(
                    status_code=401, detail="Invalid authentication scheme"
                )

            # Verify token
            payload = verify_token(token)
            if payload is None:
                raise HTTPException(status_code=401, detail="Invalid token")

            # Add user info to request state
            request.state.user_id = payload.get("sub")

        except HTTPException:
            raise
        except Exception:
            raise HTTPException(status_code=401, detail="Authentication failed")

        response = await call_next(request)
        return response
