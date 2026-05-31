"""Duruş API endpointleri."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.downtime import DowntimeResponse
from app.services.downtime_service import DowntimeService

router = APIRouter(prefix="/downtime", tags=["Duruş Analizi"])


@router.get("", response_model=DowntimeResponse, summary="Duruş analizi getir")
def get_downtime(
    start_date: datetime = Query(..., description="Başlangıç tarihi"),
    end_date: datetime = Query(..., description="Bitiş tarihi"),
    machine_id: int | None = Query(None),
    vardiya: str | None = Query(None),
    db: Session = Depends(get_db),
) -> DowntimeResponse:
    """Duruş nedenleri, süreleri, trend ve heatmap analizlerini döndürür."""
    service = DowntimeService(db)
    return service.get_downtime_analysis(start_date, end_date, machine_id, vardiya)
