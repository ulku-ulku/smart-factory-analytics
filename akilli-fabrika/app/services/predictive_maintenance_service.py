"""Kestirimci bakım servis katmanı."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.analytics.predictive_maintenance import PredictiveMaintenanceModel
from app.config.settings import settings
from app.repositories.production_repository import ProductionRepository
from app.schemas.maintenance import (
    BatchMaintenanceResponse,
    MaintenanceInput,
    MaintenancePrediction,
    MaintenanceResponse,
    ModelMetrics,
)


class PredictiveMaintenanceService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ProductionRepository(db)
        self.model = PredictiveMaintenanceModel(model_path=settings.model_path)

    def predict_single(self, data: MaintenanceInput) -> MaintenanceResponse:
        features = data.model_dump()
        prediction = self.model.predict(features)
        metrics = self._get_metrics()

        return MaintenanceResponse(
            prediction=MaintenancePrediction(**prediction),
            model_metrics=metrics,
        )

    def predict_batch(self, records: list[MaintenanceInput]) -> BatchMaintenanceResponse:
        predictions = [
            MaintenancePrediction(**self.model.predict(r.model_dump()))
            for r in records
        ]
        return BatchMaintenanceResponse(
            predictions=predictions,
            model_metrics=self._get_metrics(),
        )

    def predict_for_machines(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> list[dict]:
        df = self.repo.to_dataframe(start_date, end_date)
        if df.empty:
            return []

        latest = df.sort_values("tarih_saat").groupby("machine_code").last().reset_index()
        results = []
        for _, row in latest.iterrows():
            pred = self.model.predict(
                {
                    "sicaklik": row["sicaklik"],
                    "titresim": row["titresim"],
                    "enerji_tuketimi": row["enerji_tuketimi"],
                    "calisma_suresi": row["calisma_suresi"],
                }
            )
            results.append({"machine_code": row["machine_code"], **pred})
        return sorted(results, key=lambda x: x["ariza_olasiligi"], reverse=True)

    def train_model(self) -> ModelMetrics:
        df = self.repo.to_dataframe(
            datetime(2020, 1, 1),
            datetime(2030, 12, 31),
        )
        from app.analytics.predictive_maintenance import PredictiveMaintenanceModel as PM

        df = PM.generate_training_labels(df)
        metrics = self.model.train(df)
        return ModelMetrics(
            accuracy=metrics.accuracy,
            precision=metrics.precision,
            recall=metrics.recall,
            f1_score=metrics.f1_score,
            roc_auc=metrics.roc_auc,
        )

    def _get_metrics(self) -> ModelMetrics | None:
        if self.model.metrics:
            return ModelMetrics(
                accuracy=self.model.metrics.accuracy,
                precision=self.model.metrics.precision,
                recall=self.model.metrics.recall,
                f1_score=self.model.metrics.f1_score,
                roc_auc=self.model.metrics.roc_auc,
            )
        try:
            self.model.load()
            return self._get_metrics()
        except FileNotFoundError:
            return None
