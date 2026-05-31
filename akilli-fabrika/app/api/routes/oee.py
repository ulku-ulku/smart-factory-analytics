"""OEE API endpointleri."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.oee import OEEResponse
from app.services.oee_service import OEEService

router = APIRouter(prefix="/oee", tags=["OEE Analizi"])


@router.get("", response_model=OEEResponse, summary="OEE analizi getir")
def get_oee(
    start_date: datetime = Query(..., description="Başlangıç tarihi"),
    end_date: datetime = Query(..., description="Bitiş tarihi"),
    machine_id: int | None = Query(None, description="Makine ID filtresi"),
    vardiya: str | None = Query(None, description="Vardiya filtresi"),
    db: Session = Depends(get_db),
) -> OEEResponse:
    """
    OEE (Overall Equipment Effectiveness) analizi döndürür.

    - **Kullanılabilirlik**: Çalışma süresi / planlanan süre
    - **Performans**: Gerçek üretim / hedef üretim
    - **Kalite**: Sağlam parça / toplam üretim
    - **OEE**: Kullanılabilirlik × Performans × Kalite
    """
    service = OEEService(db)
    return service.get_oee_analysis(start_date, end_date, machine_id, vardiya)
