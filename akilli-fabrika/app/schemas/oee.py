"""OEE API şemaları."""

from pydantic import BaseModel, Field


class OEEMetrics(BaseModel):
    kullanilabilirlik: float = Field(..., description="Availability (%)")
    performans: float = Field(..., description="Performance (%)")
    kalite: float = Field(..., description="Quality (%)")
    oee: float = Field(..., description="Overall Equipment Effectiveness (%)")


class OEEPeriodItem(BaseModel):
    period: str
    metrics: OEEMetrics


class OEEMachineItem(BaseModel):
    machine_code: str
    machine_name: str
    metrics: OEEMetrics


class OEEResponse(BaseModel):
    period_type: str
    summary: OEEMetrics
    daily: list[OEEPeriodItem] | None = None
    weekly: list[OEEPeriodItem] | None = None
    monthly: list[OEEPeriodItem] | None = None
    by_machine: list[OEEMachineItem] | None = None
