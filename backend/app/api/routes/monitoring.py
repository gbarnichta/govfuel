from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models.user import User
from app.services.monitoring_service import get_service_health, national_summary, recent_security_errors

router = APIRouter(prefix="/monitoring", tags=["operacion"])


@router.get("/overview")
def monitoring_overview(db: Session = Depends(get_db), _: User = Depends(get_current_admin)) -> dict:
    return {
        "servicios": get_service_health(),
        "resumen_nacional": national_summary(db),
        "errores_recientes": recent_security_errors(db),
    }
