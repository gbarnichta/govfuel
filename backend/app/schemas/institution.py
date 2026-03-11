from datetime import datetime

from pydantic import BaseModel, Field


class InstitutionBase(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    code: str = Field(min_length=2, max_length=100)
    type: str = "ministerio"
    province: str | None = None
    municipality: str | None = None
    branding_json: str | None = None
    is_pilot: bool = False
    is_active: bool = True


class InstitutionCreate(InstitutionBase):
    pass


class InstitutionUpdate(BaseModel):
    name: str | None = None
    code: str | None = None
    type: str | None = None
    province: str | None = None
    municipality: str | None = None
    branding_json: str | None = None
    is_pilot: bool | None = None
    is_active: bool | None = None


class InstitutionOut(InstitutionBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
