import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.approval import ApprovalRequest, ApprovalResponse, ApprovalReverseRequest
from app.services import approval_service
import app.services.fraud_service as fraud_service_module

router = APIRouter(prefix="/approvals", tags=["approvals"])


def _request_id(request: Request) -> str:
    return request.headers.get("x-request-id") or str(uuid.uuid4())


@router.post("/evaluate", response_model=ApprovalResponse)
def evaluate_approval(
    payload: ApprovalRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ApprovalResponse:
    decision = approval_service.evaluate_request(
        db,
        actor=current_user,
        payload=payload.model_dump(),
        request_id=_request_id(request),
        action="evaluate",
    )
    db.commit()
    return ApprovalResponse(
        approved=decision.approved,
        decision_code=decision.decision_code,
        reason_codes=decision.reason_codes,
        calculated_total_amount=decision.calculated_total_amount,
        fraud_flags=decision.fraud_flags,
        transaction_id=None,
    )


@router.post("/submit", response_model=ApprovalResponse)
def submit_approval(
    payload: ApprovalRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ApprovalResponse:
    request_id = _request_id(request)
    decision, transaction_id = approval_service.submit_approval(
        db,
        actor=current_user,
        payload=payload.model_dump(),
        request_id=request_id,
    )
    if transaction_id:
        background_tasks.add_task(fraud_service_module.run_async_checks, transaction_id, current_user.id, request_id)
    return ApprovalResponse(
        approved=decision.approved,
        decision_code=decision.decision_code,
        reason_codes=decision.reason_codes,
        calculated_total_amount=decision.calculated_total_amount,
        fraud_flags=decision.fraud_flags,
        transaction_id=transaction_id,
    )


@router.post("/reverse", response_model=ApprovalResponse)
def reverse_approval(
    payload: ApprovalReverseRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> ApprovalResponse:
    decision, transaction_id = approval_service.reverse_transaction(
        db,
        actor=current_admin,
        transaction_id=payload.transaction_id,
        reason=payload.reason,
        request_id=_request_id(request),
    )
    return ApprovalResponse(
        approved=decision.approved,
        decision_code=decision.decision_code,
        reason_codes=decision.reason_codes,
        calculated_total_amount=decision.calculated_total_amount,
        fraud_flags=decision.fraud_flags,
        transaction_id=transaction_id,
    )
