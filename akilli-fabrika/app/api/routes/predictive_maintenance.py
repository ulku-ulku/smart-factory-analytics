"""Kestirimci bakım API endpointleri."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.maintenance import (
    BatchMaintenanceRequest,
    BatchMaintenanceResponse,
    MaintenanceInput,
    MaintenanceResponse,
    ModelMetrics,
)
from app.services.predictive_maintenance_service import PredictiveMaintenanceService

router = APIRouter(prefix="/predictive-maintenance", tags=["Kestirimci Bakım"])


@router.post("/predict", response_model=MaintenanceResponse, summary="Tek kayıt arıza tahmini")
def predict_maintenance(
    data: MaintenanceInput,
    db: Session = Depends(get_db),
) -> MaintenanceResponse:
    """
    Sensör verilerine göre arıza olasılığı, risk seviyesi ve bakım önerisi döndürür.

    **Girdiler**: sıcaklık, titreşim, enerji tüketimi, çalışma süresi
    """
    service = PredictiveMaintenanceService(db)
    return service.predict_single(data)


@router.post("/predict/batch", response_model=BatchMaintenanceResponse, summary="Toplu arıza tahmini")
def predict_batch(
    request: BatchMaintenanceRequest,
    db: Session = Depends(get_db),
) -> BatchMaintenanceResponse:
    """Birden fazla kayıt için toplu arıza tahmini yapar."""
    service = PredictiveMaintenanceService(db)
    return service.predict_batch(request.records)


@router.get("/machines", summary="Makine bazlı arıza tahminleri")
def predict_all_machines(
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    db: Session = Depends(get_db),
) -> list[dict]:
    """Tüm makineler için son sensör verilerine göre arıza tahmini."""
    service = PredictiveMaintenanceService(db)
    return service.predict_for_machines(start_date, end_date)


@router.post("/train", response_model=ModelMetrics, summary="Modeli yeniden eğit")
def train_model(db: Session = Depends(get_db)) -> ModelMetrics:
    """Random Forest modelini mevcut verilerle eğitir ve metrikleri döndürür."""
    service = PredictiveMaintenanceService(db)
    return service.train_model()
