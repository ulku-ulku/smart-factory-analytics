"""Operatör repository."""

from sqlalchemy.orm import Session

from app.models.operator import Operator
from app.repositories.base import BaseRepository


class OperatorRepository(BaseRepository[Operator]):
    def __init__(self, db: Session) -> None:
        super().__init__(Operator, db)

    def get_by_code(self, operator_code: str) -> Operator | None:
        return self.db.query(Operator).filter(Operator.operator_code == operator_code).first()
