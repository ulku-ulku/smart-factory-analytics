"""Duruş kaydı repository."""

from datetime import datetime

import pandas as pd
from sqlalchemy.orm import Session

from app.models.downtime import DowntimeRecord
from app.models.machine import Machine
from app.repositories.base import BaseRepository


class DowntimeRepository(BaseRepository[DowntimeRecord]):
    def __init__(self, db: Session) -> None:
        super().__init__(DowntimeRecord, db)

    def get_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        machine_id: int | None = None,
        vardiya: str | None = None,
    ) -> list[DowntimeRecord]:
        query = self.db.query(DowntimeRecord).filter(
            DowntimeRecord.tarih_saat >= start_date,
            DowntimeRecord.tarih_saat <= end_date,
        )
        if machine_id:
            query = query.filter(DowntimeRecord.machine_id == machine_id)
        if vardiya:
            query = query.filter(DowntimeRecord.vardiya == vardiya)
        return query.all()

    def to_dataframe(
        self,
        start_date: datetime,
        end_date: datetime,
        machine_id: int | None = None,
        vardiya: str | None = None,
    ) -> pd.DataFrame:
        records = self.get_by_date_range(start_date, end_date, machine_id, vardiya)
        if not records:
            return pd.DataFrame()

        data = [
            {
                "id": r.id,
                "machine_id": r.machine_id,
                "tarih_saat": r.tarih_saat,
                "vardiya": r.vardiya,
                "durus_nedeni": r.durus_nedeni,
                "durus_suresi": r.durus_suresi,
            }
            for r in records
        ]
        df = pd.DataFrame(data)
        machines = {m.id: m.machine_code for m in self.db.query(Machine).all()}
        df["machine_code"] = df["machine_id"].map(machines)
        return df
