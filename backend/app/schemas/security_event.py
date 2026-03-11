from datetime import datetime

from pydantic import BaseModel


class SecurityEventOut(BaseModel):
    id: int
    event_type: str
    severity: str
    actor_user_id: int | None
    actor_role: str | None
    request_id: str | None
    path: str
    method: str
    ip_address: str | None
    user_agent: str | None
    outcome: str
    details_json: str | None
    created_at: datetime

    class Config:
        from_attributes = True
