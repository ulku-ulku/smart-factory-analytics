"""Üretim API şemaları."""

from datetime import datetime

from pydantic import BaseModel, Field


class ProductionSummary(BaseModel):
    toplam_uretim: int
    toplam_saglam: int
    toplam_hatali: int
    ortalama_sicaklik: float
    ortalama_titresim: float
    ortalama_enerji: float
    toplam_calisma_suresi: float
    toplam_durus_suresi: float


class ProductionTrendItem(BaseModel):
    tarih: str
    uretim_miktari: int
    saglam_parca: int
    hatali_parca: int


class ProductionByMachine(BaseModel):
    machine_code: str
    uretim_miktari: int
    saglam_parca: int
    hatali_parca: int


class ProductionByShift(BaseModel):
    vardiya: str
    uretim_miktari: int
    saglam_parca: int
    hatali_parca: int


class ProductionResponse(BaseModel):
    start_date: datetime
    end_date: datetime
    summary: ProductionSummary
    trend: list[ProductionTrendItem]
    by_machine: list[ProductionByMachine]
    by_shift: list[ProductionByShift]
