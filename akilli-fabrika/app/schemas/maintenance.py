"""Kestirimci bakım API şemaları."""

from pydantic import BaseModel, Field


class MaintenanceInput(BaseModel):
    sicaklik: float = Field(..., ge=0, description="Makine sıcaklığı (°C)")
    titresim: float = Field(..., ge=0, description="Titreşim seviyesi (mm/s)")
    enerji_tuketimi: float = Field(..., ge=0, description="Enerji tüketimi (kWh)")
    calisma_suresi: float = Field(..., ge=0, description="Çalışma süresi (dakika)")


class MaintenancePrediction(BaseModel):
    ariza_olasiligi: float = Field(..., description="Arıza olasılığı (0-1)")
    risk_seviyesi: str = Field(..., description="Düşük / Orta / Yüksek / Kritik")
    bakim_onerisi: str


class ModelMetrics(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float


class MaintenanceResponse(BaseModel):
    prediction: MaintenancePrediction
    model_metrics: ModelMetrics | None = None


class BatchMaintenanceRequest(BaseModel):
    records: list[MaintenanceInput]


class BatchMaintenanceResponse(BaseModel):
    predictions: list[MaintenancePrediction]
    model_metrics: ModelMetrics | None = None
