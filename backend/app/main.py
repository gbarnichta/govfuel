import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes.audit_logs import router as audit_router
from app.api.routes.approvals import router as approvals_router
from app.api.routes.auth import router as auth_router
from app.api.routes.fraud_alerts import router as fraud_alerts_router
from app.api.routes.health import router as health_router
from app.api.routes.institutions import router as institutions_router
from app.api.routes.monitoring import router as monitoring_router
from app.api.routes.national_dashboard import router as national_dashboard_router
from app.api.routes.security_events import router as security_events_router
from app.api.routes.sso import router as sso_router
from app.api.routes.stations import router as stations_router
from app.api.routes.transactions import router as transactions_router
from app.api.routes.uploads import router as uploads_router
from app.api.routes.users import router as users_router
from app.api.routes.vehicles import router as vehicles_router
from app.core.config import settings
from app.core.middleware import RateLimitMiddleware, SecurityAuditMiddleware

app = FastAPI(title=settings.app_name, version="0.7.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(SecurityAuditMiddleware)


@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    return response


@app.exception_handler(ValueError)
async def value_error_handler(_, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


app.include_router(health_router)
app.include_router(auth_router)
app.include_router(sso_router)
app.include_router(users_router)
app.include_router(institutions_router)
app.include_router(vehicles_router)
app.include_router(stations_router)
app.include_router(transactions_router)
app.include_router(audit_router)
app.include_router(approvals_router)
app.include_router(fraud_alerts_router)
app.include_router(uploads_router)
app.include_router(security_events_router)
app.include_router(monitoring_router)
app.include_router(national_dashboard_router)

uploads_dir = settings.uploads_dir or os.getenv("UPLOADS_DIR", "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")
