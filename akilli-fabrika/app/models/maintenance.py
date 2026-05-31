"""Bakım kaydı ORM modeli."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.machine import Machine


class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), nullable=False, index=True)
    tarih_saat: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    bakim_tipi: Mapped[str] = mapped_column(String(50), nullable=False)
    aciklama: Mapped[str] = mapped_column(Text, nullable=False)
    maliyet: Mapped[float] = mapped_column(Float, default=0.0)
    sure_dakika: Mapped[float] = mapped_column(Float, default=0.0)
    teknisyen: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    machine: Mapped["Machine"] = relationship(back_populates="maintenance_records")
