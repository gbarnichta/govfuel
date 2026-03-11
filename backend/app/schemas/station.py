from datetime import datetime

from pydantic import BaseModel, Field


class FuelStationBase(BaseModel):
    station_code: str = Field(min_length=1, max_length=50)
    station_name: str = Field(min_length=1, max_length=255)
    brand: str = Field(min_length=1, max_length=100)
    address: str = Field(min_length=1, max_length=255)
    region: str = Field(min_length=1, max_length=100)
    gps_lat: float = Field(ge=-90, le=90)
    gps_lon: float = Field(ge=-180, le=180)
    is_active: bool = True
    institution_id: int | None = None


class FuelStationCreate(FuelStationBase):
    pass


class FuelStationUpdate(BaseModel):
    station_code: str | None = Field(default=None, min_length=1, max_length=50)
    station_name: str | None = Field(default=None, min_length=1, max_length=255)
    brand: str | None = Field(default=None, min_length=1, max_length=100)
    address: str | None = Field(default=None, min_length=1, max_length=255)
    region: str | None = Field(default=None, min_length=1, max_length=100)
    gps_lat: float | None = Field(default=None, ge=-90, le=90)
    gps_lon: float | None = Field(default=None, ge=-180, le=180)
    is_active: bool | None = None
    institution_id: int | None = None


class FuelStationOut(FuelStationBase):
    id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None

    class Config:
        from_attributes = True
