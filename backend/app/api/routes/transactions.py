import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.fuel_transaction import FuelTransactionCreate, FuelTransactionOut, FuelTransactionUpdate
from app.services import transaction_service
import app.services.fraud_service as fraud_service_module

router = APIRouter(prefix="/transactions", tags=["fuel transactions"])


def _request_id(request: Request) -> str:
    return request.headers.get("x-request-id") or str(uuid.uuid4())


@router.get("", response_model=list[FuelTransactionOut])
def list_transactions(
    include_deleted: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    effective_include = include_deleted and current_user.is_admin
    return transaction_service.list_transactions(db, current_user, include_deleted=effective_include)


@router.get("/{transaction_id}", response_model=FuelTransactionOut)
def get_transaction(
    transaction_id: int,
    include_deleted: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    effective_include = include_deleted and current_user.is_admin
    return transaction_service.get_transaction_or_404(db, transaction_id, current_user, include_deleted=effective_include)


@router.post("", response_model=FuelTransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(
    payload: FuelTransactionCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    request_id = _request_id(request)
    tx = transaction_service.create_transaction(db, payload, current_admin, request_id)
    background_tasks.add_task(fraud_service_module.run_async_checks, tx.id, current_admin.id, request_id)
    return tx


@router.put("/{transaction_id}", response_model=FuelTransactionOut)
def update_transaction(
    transaction_id: int,
    payload: FuelTransactionUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    tx = transaction_service.get_transaction_or_404(db, transaction_id, current_admin, include_deleted=True)
    return transaction_service.update_transaction(db, tx, payload, current_admin, _request_id(request))


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_transaction(
    transaction_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> Response:
    tx = transaction_service.get_transaction_or_404(db, transaction_id, current_admin, include_deleted=True)
    transaction_service.soft_delete_transaction(db, tx, current_admin, _request_id(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
