import uuid

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.receipt import ReceiptOut
from app.services import receipt_service

router = APIRouter(prefix="/uploads", tags=["uploads"])


def _request_id(request: Request) -> str:
    return request.headers.get("x-request-id") or str(uuid.uuid4())


@router.post("/receipt", response_model=ReceiptOut)
def upload_receipt(
    request: Request,
    transaction_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ReceiptOut:
    receipt = receipt_service.upload_receipt(
        db,
        transaction_id=transaction_id,
        file=file,
        actor=current_user,
        request_id=_request_id(request),
    )
    return receipt
