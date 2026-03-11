import hashlib
import os
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.models.fuel_transaction import FuelTransaction
from app.models.receipt import Receipt
from app.models.user import User
from app.services.audit import write_audit_log

ALLOWED_CONTENT_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "application/pdf": ".pdf",
}


class StorageBackend:
    def save(self, content: bytes, extension: str) -> str:
        raise NotImplementedError


class LocalStorageBackend(StorageBackend):
    # Storage abstraction keeps this ready for future S3-compatible implementation.
    def __init__(self, base_path: str = "uploads", base_url: str = "/uploads"):
        self.base_path = Path(base_path)
        self.base_url = base_url.rstrip("/")
        self.base_path.mkdir(parents=True, exist_ok=True)

    def save(self, content: bytes, extension: str) -> str:
        file_name = f"{uuid.uuid4().hex}{extension}"
        destination = self.base_path / file_name
        destination.write_bytes(content)
        return f"{self.base_url}/{file_name}"


def upload_receipt(
    db: Session,
    *,
    transaction_id: int,
    file: UploadFile,
    actor: User,
    request_id: str | None,
    storage: StorageBackend | None = None,
) -> Receipt:
    tx = db.query(FuelTransaction).filter(FuelTransaction.id == transaction_id).first()
    if not tx or tx.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Transaction not found")

    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported file type. Allowed: image/jpeg, image/png, image/webp, application/pdf")

    content = file.file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")

    checksum = hashlib.sha256(content).hexdigest()

    if storage is None:
        uploads_path = os.getenv("UPLOADS_DIR", "uploads")
        uploads_url = os.getenv("UPLOADS_BASE_URL", "/uploads")
        storage = LocalStorageBackend(base_path=uploads_path, base_url=uploads_url)

    file_url = storage.save(content, ALLOWED_CONTENT_TYPES[content_type])

    receipt = Receipt(
        transaction_id=transaction_id,
        file_url=file_url,
        file_type=content_type,
        checksum=checksum,
        uploaded_by_user_id=actor.id,
    )
    db.add(receipt)
    db.flush()

    tx.receipt_image_url = file_url

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="receipt",
        entity_id=receipt.id,
        action="upload",
        before=None,
        after={
            "transaction_id": transaction_id,
            "file_url": file_url,
            "file_type": content_type,
            "checksum": checksum,
        },
        request_id=request_id,
    )

    db.commit()
    db.refresh(receipt)
    return receipt
