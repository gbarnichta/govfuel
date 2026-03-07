from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class FuelPolicy(Base):
    __tablename__ = "fuel_policies"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    agency_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    vehicle_id: Mapped[int | None] = mapped_column(ForeignKey("vehicles.id"), nullable=True)
    max_liters_per_txn: Mapped[float] = mapped_column(Float)
    max_amount_per_txn: Mapped[float] = mapped_column(Float)
    max_txns_per_day: Mapped[int] = mapped_column(Integer)
    allowed_start_hour: Mapped[int | None] = mapped_column(Integer, nullable=True)
    allowed_end_hour: Mapped[int | None] = mapped_column(Integer, nullable=True)
    allowed_regions_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
