"""Generic repository base sınıfı."""

from typing import Generic, TypeVar

from sqlalchemy.orm import Session

from app.db.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """CRUD işlemleri için temel repository."""

    def __init__(self, model: type[ModelType], db: Session) -> None:
        self.model = model
        self.db = db

    def get_by_id(self, record_id: int) -> ModelType | None:
        return self.db.query(self.model).filter(self.model.id == record_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[ModelType]:
        return self.db.query(self.model).offset(skip).limit(limit).all()

    def create(self, obj: ModelType) -> ModelType:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def bulk_create(self, objects: list[ModelType]) -> None:
        self.db.bulk_save_objects(objects)
        self.db.commit()

    def count(self) -> int:
        return self.db.query(self.model).count()

    def delete_all(self) -> None:
        self.db.query(self.model).delete()
        self.db.commit()
