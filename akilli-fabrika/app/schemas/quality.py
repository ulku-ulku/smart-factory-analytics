"""Kalite analizi API şemaları."""

from pydantic import BaseModel


class QualitySummary(BaseModel):
    toplam_uretim: int
    toplam_hatali: int
    hata_orani: float
    kalite_orani: float


class QualityByMachine(BaseModel):
    machine_code: str
    uretim_miktari: int
    hatali_parca: int
    hata_orani: float


class QualityByShift(BaseModel):
    vardiya: str
    uretim_miktari: int
    hatali_parca: int
    hata_orani: float


class QualityTrendItem(BaseModel):
    tarih: str
    hata_orani: float
    hatali_parca: int


class QualityResponse(BaseModel):
    summary: QualitySummary
    by_machine: list[QualityByMachine]
    by_shift: list[QualityByShift]
    trend: list[QualityTrendItem]
