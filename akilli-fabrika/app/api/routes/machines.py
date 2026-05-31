"""Makine API endpointleri."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repositories.machine_repository import MachineRepository
from app.schemas.machine import MachineListResponse, MachineResponse

router = APIRouter(prefix="/machines", tags=["Makineler"])


@router.get("", response_model=MachineListResponse, summary="Tüm makineleri listele")
def list_machines(db: Session = Depends(get_db)) -> MachineListResponse:
    """Fabrikadaki tüm makineleri döndürür."""
    repo = MachineRepository(db)
    machines = repo.get_all(limit=100)
    return MachineListResponse(
        total=len(machines),
        items=[MachineResponse.model_validate(m) for m in machines],
    )


@router.get("/{machine_id}", response_model=MachineResponse, summary="Makine detayı")
def get_machine(machine_id: int, db: Session = Depends(get_db)) -> MachineResponse:
    """Belirli bir makinenin detay bilgilerini döndürür."""
    repo = MachineRepository(db)
    machine = repo.get_by_id(machine_id)
    if not machine:
        from app.core.exceptions import NotFoundError, to_http_exception

        raise to_http_exception(NotFoundError("Makine bulunamadı."))
    return MachineResponse.model_validate(machine)
