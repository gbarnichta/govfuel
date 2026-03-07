from datetime import datetime

from pydantic import BaseModel


class AuditLogOut(BaseModel):
    id: int
    actor_user_id: int | None
    entity_type: str
    entity_id: int
    action: str
    before_json: str | None
    after_json: str | None
    request_id: str | None
    created_at: datetime

    class Config:
        from_attributes = True
