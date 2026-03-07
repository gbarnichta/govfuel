import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_fraud_reviewer
from app.db.session import get_db
from app.models.user import User
from app.schemas.fraud_alert import FraudAlertActionRequest, FraudAlertOut
from app.services import fraud_service

router = APIRouter(prefix="/fraud-alerts", tags=["fraud alerts"])


def _request_id(request: Request) -> str:
    return request.headers.get("x-request-id") or str(uuid.uuid4())


@router.get("", response_model=list[FraudAlertOut])
def list_fraud_alerts(db: Session = Depends(get_db), _: User = Depends(get_current_fraud_reviewer)):
    return fraud_service.list_alerts(db)


@router.get("/{alert_id}", response_model=FraudAlertOut)
def get_fraud_alert(alert_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_fraud_reviewer)):
    try:
        return fraud_service.get_alert_or_404(db, alert_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/{alert_id}/resolve", response_model=FraudAlertOut)
def resolve_fraud_alert(
    alert_id: int,
    payload: FraudAlertActionRequest,
    request: Request,
    db: Session = Depends(get_db),
    reviewer: User = Depends(get_current_fraud_reviewer),
):
    try:
        alert = fraud_service.get_alert_or_404(db, alert_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return fraud_service.resolve_alert(db, alert, reviewer.id, payload.note, _request_id(request))


@router.post("/{alert_id}/dismiss", response_model=FraudAlertOut)
def dismiss_fraud_alert(
    alert_id: int,
    payload: FraudAlertActionRequest,
    request: Request,
    db: Session = Depends(get_db),
    reviewer: User = Depends(get_current_fraud_reviewer),
):
    try:
        alert = fraud_service.get_alert_or_404(db, alert_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return fraud_service.dismiss_alert(db, alert, reviewer.id, payload.note, _request_id(request))
