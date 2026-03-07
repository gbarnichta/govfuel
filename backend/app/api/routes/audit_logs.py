from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.audit_log import AuditLogOut

router = APIRouter(prefix="/audit-logs", tags=["audit logs"])


@router.get("", response_model=list[AuditLogOut])
def list_audit_logs(db: Session = Depends(get_db), _: User = Depends(get_current_admin)) -> list[AuditLog]:
    return db.query(AuditLog).order_by(AuditLog.id.desc()).all()


@router.get("/{audit_log_id}", response_model=AuditLogOut)
def get_audit_log(audit_log_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_admin)) -> AuditLog:
    record = db.query(AuditLog).filter(AuditLog.id == audit_log_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Audit log not found")
    return record
