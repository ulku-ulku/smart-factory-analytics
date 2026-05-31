"""Simülasyon verisi üretir ve veritabanına yükler."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.logging import setup_logging, get_logger
from app.data.simulation import ProductionDataSimulator
from app.db.base import Base
from app.db.session import SessionLocal, engine

setup_logging()
logger = get_logger(__name__)


def main() -> None:
    logger.info("Veritabanı hazırlanıyor...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        simulator = ProductionDataSimulator(db)
        result = simulator.run(record_count=100_000)
        logger.info("Sonuç: %s", result)
    finally:
        db.close()


if __name__ == "__main__":
    main()
