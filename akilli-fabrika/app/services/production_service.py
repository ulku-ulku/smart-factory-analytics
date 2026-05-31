"""Üretim servis katmanı."""

from datetime import datetime

import pandas as pd
from sqlalchemy.orm import Session

from app.repositories.production_repository import ProductionRepository
from app.schemas.production import (
    ProductionByMachine,
    ProductionByShift,
    ProductionResponse,
    ProductionSummary,
    ProductionTrendItem,
)


class ProductionService:
    def __init__(self, db: Session) -> None:
        self.repo = ProductionRepository(db)

    def get_production_analysis(
        self,
        start_date: datetime,
        end_date: datetime,
        machine_id: int | None = None,
        vardiya: str | None = None,
    ) -> ProductionResponse:
        df = self.repo.to_dataframe(start_date, end_date, machine_id, vardiya)

        if df.empty:
            return ProductionResponse(
                start_date=start_date,
                end_date=end_date,
                summary=ProductionSummary(
                    toplam_uretim=0, toplam_saglam=0, toplam_hatali=0,
                    ortalama_sicaklik=0, ortalama_titresim=0, ortalama_enerji=0,
                    toplam_calisma_suresi=0, toplam_durus_suresi=0,
                ),
                trend=[], by_machine=[], by_shift=[],
            )

        summary = ProductionSummary(
            toplam_uretim=int(df["uretim_miktari"].sum()),
            toplam_saglam=int(df["saglam_parca"].sum()),
            toplam_hatali=int(df["hatali_parca"].sum()),
            ortalama_sicaklik=round(df["sicaklik"].mean(), 2),
            ortalama_titresim=round(df["titresim"].mean(), 2),
            ortalama_enerji=round(df["enerji_tuketimi"].mean(), 2),
            toplam_calisma_suresi=round(df["calisma_suresi"].sum(), 2),
            toplam_durus_suresi=round(df["durus_suresi"].sum(), 2),
        )

        df = df.copy()
        df["tarih_saat"] = pd.to_datetime(df["tarih_saat"])
        df["tarih"] = df["tarih_saat"].dt.strftime("%Y-%m-%d")
        trend_df = df.groupby("tarih").agg(
            uretim_miktari=("uretim_miktari", "sum"),
            saglam_parca=("saglam_parca", "sum"),
            hatali_parca=("hatali_parca", "sum"),
        ).reset_index()

        machine_df = df.groupby("machine_code").agg(
            uretim_miktari=("uretim_miktari", "sum"),
            saglam_parca=("saglam_parca", "sum"),
            hatali_parca=("hatali_parca", "sum"),
        ).reset_index()

        shift_df = df.groupby("vardiya").agg(
            uretim_miktari=("uretim_miktari", "sum"),
            saglam_parca=("saglam_parca", "sum"),
            hatali_parca=("hatali_parca", "sum"),
        ).reset_index()

        return ProductionResponse(
            start_date=start_date,
            end_date=end_date,
            summary=summary,
            trend=[ProductionTrendItem(**r) for r in trend_df.to_dict("records")],
            by_machine=[ProductionByMachine(**r) for r in machine_df.to_dict("records")],
            by_shift=[ProductionByShift(**r) for r in shift_df.to_dict("records")],
        )
