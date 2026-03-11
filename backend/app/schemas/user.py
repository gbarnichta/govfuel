from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    full_name: str


class UserCreate(UserBase):
    password: str
    institution_id: int | None = None
    is_admin: bool = False
    is_fraud_reviewer: bool = False


class UserOut(UserBase):
    id: int
    institution_id: int | None
    is_active: bool
    is_admin: bool
    is_fraud_reviewer: bool
    created_at: datetime

    class Config:
        from_attributes = True
