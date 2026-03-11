from datetime import datetime

from pydantic import BaseModel


class ReceiptOut(BaseModel):
    id: int
    transaction_id: int
    file_url: str
    file_type: str
    checksum: str
    uploaded_by_user_id: int
    created_at: datetime

    class Config:
        from_attributes = True
