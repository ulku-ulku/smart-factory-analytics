"""Bakım kaydı repository."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.models.maintenance import MaintenanceRecord
from app.repositories.base import BaseRepository


class MaintenanceRepository(BaseRepository[MaintenanceRecord]):
    def __init__(self, db: Session) -> None:
        super().__init__(MaintenanceRecord, db)

    def get_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        machine_id: int | None = None,
    ) -> list[MaintenanceRecord]:
        query = self.db.query(MaintenanceRecord).filter(
            MaintenanceRecord.tarih_saat >= start_date,
            MaintenanceRecord.tarih_saat <= end_date,
        )
        if machine_id:
            query = query.filter(MaintenanceRecord.machine_id == machine_id)
        return query.all()

    def get_by_machine(self, machine_id: int) -> list[MaintenanceRecord]:
        return (
            self.db.query(MaintenanceRecord)
            .filter(MaintenanceRecord.machine_id == machine_id)
            .order_by(MaintenanceRecord.tarih_saat.desc())
            .all()
        )
