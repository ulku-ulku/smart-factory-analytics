"""Üretim kaydı repository."""

from datetime import datetime

import pandas as pd
from sqlalchemy.orm import Session

from app.models.machine import Machine
from app.models.production import ProductionRecord
from app.repositories.base import BaseRepository


class ProductionRepository(BaseRepository[ProductionRecord]):
    def __init__(self, db: Session) -> None:
        super().__init__(ProductionRecord, db)

    def get_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        machine_id: int | None = None,
        vardiya: str | None = None,
    ) -> list[ProductionRecord]:
        query = self.db.query(ProductionRecord).filter(
            ProductionRecord.tarih_saat >= start_date,
            ProductionRecord.tarih_saat <= end_date,
        )
        if machine_id:
            query = query.filter(ProductionRecord.machine_id == machine_id)
        if vardiya:
            query = query.filter(ProductionRecord.vardiya == vardiya)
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
                "tarih_saat": r.tarih_saat,
                "machine_id": r.machine_id,
                "operator_id": r.operator_id,
                "vardiya": r.vardiya,
                "uretim_miktari": r.uretim_miktari,
                "saglam_parca": r.saglam_parca,
                "hatali_parca": r.hatali_parca,
                "sicaklik": r.sicaklik,
                "titresim": r.titresim,
                "enerji_tuketimi": r.enerji_tuketimi,
                "calisma_suresi": r.calisma_suresi,
                "durus_suresi": r.durus_suresi,
                "ariza_durumu": r.ariza_durumu,
            }
            for r in records
        ]
        df = pd.DataFrame(data)
        machines = {m.id: m.machine_code for m in self.db.query(Machine).all()}
        df["machine_code"] = df["machine_id"].map(machines)
        return df
