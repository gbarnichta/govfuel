from datetime import datetime

from pydantic import BaseModel, Field


class FuelPolicyOut(BaseModel):
    id: int
    name: str
    agency_name: str | None
    vehicle_id: int | None
    max_liters_per_txn: float = Field(gt=0)
    max_amount_per_txn: float = Field(gt=0)
    max_txns_per_day: int = Field(gt=0)
    allowed_start_hour: int | None = Field(default=None, ge=0, le=23)
    allowed_end_hour: int | None = Field(default=None, ge=0, le=23)
    allowed_regions_json: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
