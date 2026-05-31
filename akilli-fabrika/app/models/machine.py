"""Makine ORM modeli."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.downtime import DowntimeRecord
    from app.models.maintenance import MaintenanceRecord
    from app.models.production import ProductionRecord


class Machine(Base):
    __tablename__ = "machines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    line: Mapped[str] = mapped_column(String(50), nullable=False)
    machine_type: Mapped[str] = mapped_column(String(50), nullable=False)
    ideal_cycle_time: Mapped[float] = mapped_column(Float, default=0.5)
    status: Mapped[str] = mapped_column(String(20), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    production_records: Mapped[list["ProductionRecord"]] = relationship(
        back_populates="machine", cascade="all, delete-orphan"
    )
    downtime_records: Mapped[list["DowntimeRecord"]] = relationship(
        back_populates="machine", cascade="all, delete-orphan"
    )
    maintenance_records: Mapped[list["MaintenanceRecord"]] = relationship(
        back_populates="machine", cascade="all, delete-orphan"
    )
