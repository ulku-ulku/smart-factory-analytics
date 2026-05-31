"""Duruş servis katmanı."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.analytics.downtime_analyzer import DowntimeAnalyzer
from app.repositories.downtime_repository import DowntimeRepository
from app.schemas.downtime import (
    DowntimeByMachine,
    DowntimeByShift,
    DowntimeHeatmapItem,
    DowntimeReasonItem,
    DowntimeResponse,
    DowntimeTrendItem,
)


class DowntimeService:
    def __init__(self, db: Session) -> None:
        self.repo = DowntimeRepository(db)
        self.analyzer = DowntimeAnalyzer()

    def get_downtime_analysis(
        self,
        start_date: datetime,
        end_date: datetime,
        machine_id: int | None = None,
        vardiya: str | None = None,
    ) -> DowntimeResponse:
        df = self.repo.to_dataframe(start_date, end_date, machine_id, vardiya)
        result = self.analyzer.analyze(df)

        return DowntimeResponse(
            toplam_durus_suresi=result["toplam_durus_suresi"],
            toplam_olay=result["toplam_olay"],
            en_sik_nedenler=[DowntimeReasonItem(**r) for r in result["en_sik_nedenler"]],
            by_machine=[DowntimeByMachine(**r) for r in result["by_machine"]],
            by_shift=[DowntimeByShift(**r) for r in result["by_shift"]],
            trend=[DowntimeTrendItem(**r) for r in result["trend"]],
            heatmap=[DowntimeHeatmapItem(**r) for r in result["heatmap"]],
        )
