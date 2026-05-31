"""Kalite API endpointleri."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.quality import QualityResponse
from app.services.quality_service import QualityService

router = APIRouter(prefix="/quality", tags=["Kalite Analizi"])


@router.get("", response_model=QualityResponse, summary="Kalite analizi getir")
def get_quality(
    start_date: datetime = Query(..., description="Başlangıç tarihi"),
    end_date: datetime = Query(..., description="Bitiş tarihi"),
    machine_id: int | None = Query(None),
    vardiya: str | None = Query(None),
    db: Session = Depends(get_db),
) -> QualityResponse:
    """Hata oranı, makine/vardiya bazlı kalite ve trend analizlerini döndürür."""
    service = QualityService(db)
    return service.get_quality_analysis(start_date, end_date, machine_id, vardiya)
