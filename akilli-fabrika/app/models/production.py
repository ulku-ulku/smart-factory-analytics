"""Üretim kaydı ORM modeli."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.machine import Machine
    from app.models.operator import Operator


class ProductionRecord(Base):
    __tablename__ = "production_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tarih_saat: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"), nullable=False, index=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("operators.id"), nullable=False, index=True)
    vardiya: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    uretim_miktari: Mapped[int] = mapped_column(Integer, nullable=False)
    saglam_parca: Mapped[int] = mapped_column(Integer, nullable=False)
    hatali_parca: Mapped[int] = mapped_column(Integer, nullable=False)
    sicaklik: Mapped[float] = mapped_column(Float, nullable=False)
    titresim: Mapped[float] = mapped_column(Float, nullable=False)
    enerji_tuketimi: Mapped[float] = mapped_column(Float, nullable=False)
    calisma_suresi: Mapped[float] = mapped_column(Float, nullable=False)
    durus_suresi: Mapped[float] = mapped_column(Float, nullable=False)
    ariza_durumu: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    machine: Mapped["Machine"] = relationship(back_populates="production_records")
    operator: Mapped["Operator"] = relationship(back_populates="production_records")
