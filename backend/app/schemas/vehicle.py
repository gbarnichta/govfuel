from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


VehicleStatus = Literal["active", "suspended", "retired"]


class VehicleBase(BaseModel):
    plate_number: str = Field(min_length=2, max_length=50)
    vin: str | None = Field(default=None, max_length=64)
    agency_name: str = Field(min_length=1, max_length=255)
    driver_name: str = Field(min_length=1, max_length=255)
    fuel_type: str = Field(min_length=1, max_length=50)
    tank_capacity_liters: float = Field(gt=0)
    status: VehicleStatus = "active"
    odometer: float = Field(ge=0)
    card_identifier: str | None = Field(default=None, max_length=100)
    institution_id: int | None = None


class VehicleCreate(VehicleBase):
    pass


class VehicleUpdate(BaseModel):
    plate_number: str | None = Field(default=None, min_length=2, max_length=50)
    vin: str | None = Field(default=None, max_length=64)
    agency_name: str | None = Field(default=None, min_length=1, max_length=255)
    driver_name: str | None = Field(default=None, min_length=1, max_length=255)
    fuel_type: str | None = Field(default=None, min_length=1, max_length=50)
    tank_capacity_liters: float | None = Field(default=None, gt=0)
    status: VehicleStatus | None = None
    odometer: float | None = Field(default=None, ge=0)
    card_identifier: str | None = Field(default=None, max_length=100)
    institution_id: int | None = None


class VehicleOut(VehicleBase):
    id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None

    class Config:
        from_attributes = True
