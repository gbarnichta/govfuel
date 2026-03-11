from fastapi import APIRouter

from app.services.monitoring_service import get_service_health

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


@router.get("/health/live")
def liveness_check() -> dict:
    return {"status": "alive"}


@router.get("/health/ready")
def readiness_check() -> dict:
    services = get_service_health()
    status = "ready" if services["base_datos"]["estado"] == "ok" else "degraded"
    return {"status": status, "servicios": services}
