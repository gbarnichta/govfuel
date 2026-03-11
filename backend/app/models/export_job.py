from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ExportJob(Base):
    __tablename__ = "export_jobs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    dataset: Mapped[str] = mapped_column(String(100), index=True)
    format: Mapped[str] = mapped_column(String(20), default="csv")
    status: Mapped[str] = mapped_column(String(30), default="pending", index=True)
    filters_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    institution_id: Mapped[int | None] = mapped_column(ForeignKey("institutions.id"), nullable=True)
    requested_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)


class ExportJobFile(Base):
    __tablename__ = "export_job_files"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    export_job_id: Mapped[int] = mapped_column(ForeignKey("export_jobs.id"), index=True)
    file_name: Mapped[str] = mapped_column(String(255))
    file_url: Mapped[str] = mapped_column(String(500))
    checksum: Mapped[str] = mapped_column(String(128))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
