"""Duruş kaydı ORM modeli."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.machine import Machine


class DowntimeRecord(Base):
    __tablename__ = "downtime_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), nullable=False, index=True)
    tarih_saat: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    vardiya: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    durus_nedeni: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    durus_suresi: Mapped[float] = mapped_column(Float, nullable=False)
    aciklama: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    machine: Mapped["Machine"] = relationship(back_populates="downtime_records")
