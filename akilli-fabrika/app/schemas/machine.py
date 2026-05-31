"""Makine API şemaları."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MachineBase(BaseModel):
    machine_code: str
    name: str
    line: str
    machine_type: str
    ideal_cycle_time: float = 0.5
    status: str = "active"


class MachineResponse(MachineBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class MachineListResponse(BaseModel):
    total: int
    items: list[MachineResponse]
