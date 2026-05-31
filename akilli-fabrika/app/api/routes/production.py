"""Üretim API endpointleri."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.production import ProductionResponse
from app.services.production_service import ProductionService

router = APIRouter(prefix="/production", tags=["Üretim Analizi"])


@router.get("", response_model=ProductionResponse, summary="Üretim analizi getir")
def get_production(
    start_date: datetime = Query(..., description="Başlangıç tarihi"),
    end_date: datetime = Query(..., description="Bitiş tarihi"),
    machine_id: int | None = Query(None),
    vardiya: str | None = Query(None),
    db: Session = Depends(get_db),
) -> ProductionResponse:
    """Üretim verilerinin özet, trend ve makine/vardiya kırılımlarını döndürür."""
    service = ProductionService(db)
    return service.get_production_analysis(start_date, end_date, machine_id, vardiya)
