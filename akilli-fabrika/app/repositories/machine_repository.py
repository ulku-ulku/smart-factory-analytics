"""Makine repository."""

from sqlalchemy.orm import Session

from app.models.machine import Machine
from app.repositories.base import BaseRepository


class MachineRepository(BaseRepository[Machine]):
    def __init__(self, db: Session) -> None:
        super().__init__(Machine, db)

    def get_by_code(self, machine_code: str) -> Machine | None:
        return self.db.query(Machine).filter(Machine.machine_code == machine_code).first()

    def get_active_machines(self) -> list[Machine]:
        return self.db.query(Machine).filter(Machine.status == "active").all()
