"""Kestirimci bakım modelini eğitir."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.analytics.predictive_maintenance import PredictiveMaintenanceModel
from app.config.settings import settings
from app.core.logging import setup_logging, get_logger
from app.db.session import SessionLocal
from app.repositories.production_repository import ProductionRepository
from datetime import datetime

setup_logging()
logger = get_logger(__name__)


def main() -> None:
    db = SessionLocal()
    try:
        repo = ProductionRepository(db)
        df = repo.to_dataframe(datetime(2024, 1, 1), datetime(2025, 12, 31))
        if df.empty:
            logger.error("Eğitim verisi bulunamadı. Önce seed_data.py çalıştırın.")
            return

        df = PredictiveMaintenanceModel.generate_training_labels(df)
        model = PredictiveMaintenanceModel(model_path=settings.model_path)
        metrics = model.train(df)

        logger.info("=== Model Metrikleri ===")
        logger.info("Accuracy:  %.4f", metrics.accuracy)
        logger.info("Precision: %.4f", metrics.precision)
        logger.info("Recall:    %.4f", metrics.recall)
        logger.info("F1 Score:  %.4f", metrics.f1_score)
        logger.info("ROC-AUC:   %.4f", metrics.roc_auc)
    finally:
        db.close()


if __name__ == "__main__":
    main()
