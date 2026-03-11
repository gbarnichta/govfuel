from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.schemas.receipt import ReceiptOut


TransactionStatus = Literal["pending", "approved", "rejected", "reversed"]


class FuelTransactionBase(BaseModel):
    transaction_uid: str = Field(min_length=3, max_length=100)
    vehicle_id: int
    station_id: int
    liters: float = Field(gt=0)
    price_per_liter: float = Field(gt=0)
    odometer: float = Field(ge=0)
    transaction_time: datetime
    gps_lat: float = Field(ge=-90, le=90)
    gps_lon: float = Field(ge=-180, le=180)
    receipt_number: str | None = Field(default=None, max_length=100)
    receipt_image_url: str | None = Field(default=None, max_length=500)
    status: TransactionStatus = "pending"
    rejection_reason: str | None = None

    @field_validator("rejection_reason")
    @classmethod
    def normalize_rejection_reason(cls, value: str | None) -> str | None:
        return value.strip() if value else value


class FuelTransactionCreate(FuelTransactionBase):
    pass


class FuelTransactionUpdate(BaseModel):
    transaction_uid: str | None = Field(default=None, min_length=3, max_length=100)
    vehicle_id: int | None = None
    station_id: int | None = None
    liters: float | None = Field(default=None, gt=0)
    price_per_liter: float | None = Field(default=None, gt=0)
    odometer: float | None = Field(default=None, ge=0)
    transaction_time: datetime | None = None
    gps_lat: float | None = Field(default=None, ge=-90, le=90)
    gps_lon: float | None = Field(default=None, ge=-180, le=180)
    receipt_number: str | None = Field(default=None, max_length=100)
    receipt_image_url: str | None = Field(default=None, max_length=500)
    status: TransactionStatus | None = None
    rejection_reason: str | None = None


class FuelTransactionOut(BaseModel):
    id: int
    transaction_uid: str
    vehicle_id: int
    station_id: int
    institution_id: int | None
    liters: float
    price_per_liter: float
    total_amount: float
    odometer: float
    transaction_time: datetime
    gps_lat: float
    gps_lon: float
    receipt_number: str | None
    receipt_image_url: str | None
    status: TransactionStatus
    rejection_reason: str | None
    fraud_flags_json: str | None
    created_by_user_id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
    receipts: list[ReceiptOut] = []

    class Config:
        from_attributes = True
