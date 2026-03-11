from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.security_event import SecurityEventOut
from app.services.security_event_service import list_security_events

router = APIRouter(prefix="/security-events", tags=["seguridad"])


@router.get("", response_model=list[SecurityEventOut])
def get_security_events(
    severity: str | None = Query(None),
    event_type: str | None = Query(None),
    actor_user_id: int | None = Query(None),
    from_hours: int = Query(24, ge=1, le=168),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    return list_security_events(
        db,
        severity=severity,
        event_type=event_type,
        actor_user_id=actor_user_id,
        from_hours=from_hours,
    )
