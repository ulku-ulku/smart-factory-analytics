"""Duruş analizi API şemaları."""

from pydantic import BaseModel


class DowntimeReasonItem(BaseModel):
    durus_nedeni: str
    toplam_sure: float
    olay_sayisi: int


class DowntimeByMachine(BaseModel):
    machine_code: str
    toplam_sure: float
    olay_sayisi: int


class DowntimeByShift(BaseModel):
    vardiya: str
    toplam_sure: float
    olay_sayisi: int


class DowntimeTrendItem(BaseModel):
    tarih: str
    toplam_sure: float
    olay_sayisi: int


class DowntimeHeatmapItem(BaseModel):
    machine_code: str
    vardiya: str
    toplam_sure: float


class DowntimeResponse(BaseModel):
    toplam_durus_suresi: float
    toplam_olay: int
    en_sik_nedenler: list[DowntimeReasonItem]
    by_machine: list[DowntimeByMachine]
    by_shift: list[DowntimeByShift]
    trend: list[DowntimeTrendItem]
    heatmap: list[DowntimeHeatmapItem]
