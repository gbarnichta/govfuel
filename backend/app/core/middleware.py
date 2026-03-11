import time
from collections import defaultdict, deque
from datetime import datetime

from jose import JWTError, jwt
from sqlalchemy.orm import Session
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings
from app.db.session import SessionLocal
from app.models.user import User
from app.services.security_event_service import ADMIN_PATH_PREFIXES, create_security_event


class InMemoryRateLimiter:
    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window_seconds = window_seconds
        self.buckets: dict[str, deque] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = time.time()
        bucket = self.buckets[key]
        threshold = now - self.window_seconds
        while bucket and bucket[0] < threshold:
            bucket.popleft()
        if len(bucket) >= self.limit:
            return False
        bucket.append(now)
        return True


_rate_limiter = InMemoryRateLimiter(settings.rate_limit_requests, settings.rate_limit_window_seconds)


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        if not settings.rate_limit_enabled:
            return await call_next(request)

        if request.url.path.startswith(("/docs", "/openapi", "/redoc")):
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        key = f"{client_ip}:{request.url.path}"
        if not _rate_limiter.allow(key):
            from fastapi.responses import JSONResponse

            return JSONResponse(
                status_code=429,
                content={"detail": "Demasiadas solicitudes. Intente de nuevo en unos segundos."},
            )

        return await call_next(request)


class SecurityAuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        request_id = request.headers.get("x-request-id")
        response = await call_next(request)

        if request.method not in {"POST", "PUT", "PATCH", "DELETE"}:
            return response

        if request.url.path.startswith(("/health", "/docs", "/openapi", "/redoc", "/auth/sso")):
            return response

        if not request.url.path.startswith(ADMIN_PATH_PREFIXES):
            return response

        actor_user_id = None
        actor_role = None
        auth_header = request.headers.get("authorization", "")
        if auth_header.lower().startswith("bearer "):
            token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
                subject = payload.get("sub")
                if subject:
                    actor_user_id = int(subject)
            except (JWTError, ValueError):
                actor_user_id = None

        db: Session = SessionLocal()
        try:
            actor = None
            if actor_user_id:
                actor = db.query(User).filter(User.id == actor_user_id).first()
            if actor:
                actor_role = "admin" if actor.is_admin else ("fraud-review" if actor.is_fraud_reviewer else "usuario")

            severity = "low"
            outcome = "success" if response.status_code < 400 else "failed"
            if response.status_code >= 500:
                severity = "critical"
            elif response.status_code >= 400:
                severity = "high"

            create_security_event(
                db,
                event_type="admin_action",
                severity=severity,
                actor_user_id=actor_user_id,
                actor_role=actor_role,
                request_id=request_id,
                path=request.url.path,
                method=request.method,
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
                outcome=outcome,
                details={
                    "status_code": response.status_code,
                    "timestamp": datetime.utcnow().isoformat(),
                },
            )
        finally:
            db.close()

        return response
