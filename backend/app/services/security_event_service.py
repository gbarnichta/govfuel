import json
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.security_event import SecurityEvent


ADMIN_PATH_PREFIXES = (
    "/users",
    "/vehicles",
    "/stations",
    "/transactions",
    "/approvals",
    "/fraud-alerts",
    "/exports",
    "/institutions",
    "/monitoring",
    "/security-events",
)


def create_security_event(
    db: Session,
    *,
    event_type: str,
    path: str,
    method: str,
    severity: str = "low",
    outcome: str = "success",
    actor_user_id: int | None = None,
    actor_role: str | None = None,
    request_id: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
    details: dict | None = None,
) -> SecurityEvent:
    record = SecurityEvent(
        event_type=event_type,
        severity=severity,
        actor_user_id=actor_user_id,
        actor_role=actor_role,
        request_id=request_id,
        path=path[:255],
        method=method,
        ip_address=ip_address,
        user_agent=(user_agent or "")[:255] or None,
        outcome=outcome,
        details_json=json.dumps(details, ensure_ascii=False) if details else None,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def list_security_events(
    db: Session,
    *,
    severity: str | None = None,
    event_type: str | None = None,
    actor_user_id: int | None = None,
    from_hours: int = 24,
) -> list[SecurityEvent]:
    query = db.query(SecurityEvent)

    if severity:
        query = query.filter(SecurityEvent.severity == severity)
    if event_type:
        query = query.filter(SecurityEvent.event_type == event_type)
    if actor_user_id:
        query = query.filter(SecurityEvent.actor_user_id == actor_user_id)

    start = datetime.utcnow() - timedelta(hours=from_hours)
    query = query.filter(SecurityEvent.created_at >= start)

    return query.order_by(SecurityEvent.id.desc()).limit(200).all()
