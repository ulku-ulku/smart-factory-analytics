"""Veritabanı tablolarını oluşturur."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.logging import setup_logging, get_logger
from app.db.base import Base
from app.db.session import engine

setup_logging()
logger = get_logger(__name__)


def main() -> None:
    logger.info("Veritabanı tabloları oluşturuluyor...")
    Base.metadata.create_all(bind=engine)
    logger.info("Tablolar başarıyla oluşturuldu.")


if __name__ == "__main__":
    main()
