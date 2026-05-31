"""Kalite servis katmanı."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.analytics.quality_analyzer import QualityAnalyzer
from app.repositories.production_repository import ProductionRepository
from app.schemas.quality import (
    QualityByMachine,
    QualityByShift,
    QualityResponse,
    QualitySummary,
    QualityTrendItem,
)


class QualityService:
    def __init__(self, db: Session) -> None:
        self.repo = ProductionRepository(db)
        self.analyzer = QualityAnalyzer()

    def get_quality_analysis(
        self,
        start_date: datetime,
        end_date: datetime,
        machine_id: int | None = None,
        vardiya: str | None = None,
    ) -> QualityResponse:
        df = self.repo.to_dataframe(start_date, end_date, machine_id, vardiya)
        result = self.analyzer.analyze(df)

        return QualityResponse(
            summary=QualitySummary(**result["summary"]),
            by_machine=[QualityByMachine(**r) for r in result["by_machine"]],
            by_shift=[QualityByShift(**r) for r in result["by_shift"]],
            trend=[QualityTrendItem(**r) for r in result["trend"]],
        )
