from datetime import datetime

from pydantic import BaseModel


class FraudAlertOut(BaseModel):
    id: int
    transaction_id: int
    rule_code: str
    severity: str
    message: str
    status: str
    reviewed_by_user_id: int | None
    reviewed_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True


class FraudAlertActionRequest(BaseModel):
    note: str | None = None
