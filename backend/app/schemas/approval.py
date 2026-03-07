from datetime import datetime

from pydantic import BaseModel, Field


class ApprovalRequest(BaseModel):
    vehicle_id: int
    station_id: int
    liters: float = Field(gt=0)
    price_per_liter: float = Field(gt=0)
    odometer: float = Field(ge=0)
    transaction_time: datetime
    gps_lat: float = Field(ge=-90, le=90)
    gps_lon: float = Field(ge=-180, le=180)
    receipt_number: str | None = None


class ApprovalReverseRequest(BaseModel):
    transaction_id: int
    reason: str | None = None


class ApprovalResponse(BaseModel):
    approved: bool
    decision_code: str
    reason_codes: list[str]
    calculated_total_amount: float
    fraud_flags: list[str]
    transaction_id: int | None = None
