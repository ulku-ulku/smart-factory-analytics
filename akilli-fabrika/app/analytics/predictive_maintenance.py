"""Kestirimci bakım - Random Forest modeli."""

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

from app.core.logging import get_logger

logger = get_logger(__name__)

FEATURE_COLUMNS = ["sicaklik", "titresim", "enerji_tuketimi", "calisma_suresi"]
TARGET_COLUMN = "ariza_durumu"


@dataclass
class ModelEvaluation:
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float


class PredictiveMaintenanceModel:
    """Random Forest tabanlı arıza tahmin modeli."""

    def __init__(self, model_path: Path | None = None) -> None:
        self.model_path = model_path
        self.model: RandomForestClassifier | None = None
        self.metrics: ModelEvaluation | None = None

    def train(self, df: pd.DataFrame) -> ModelEvaluation:
        """Modeli eğitir ve metrikleri döndürür."""
        logger.info("Kestirimci bakım modeli eğitiliyor...")

        X = df[FEATURE_COLUMNS].values
        y = df[TARGET_COLUMN].values

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
            class_weight="balanced",
        )
        self.model.fit(X_train, y_train)

        y_pred = self.model.predict(X_test)
        y_prob = self.model.predict_proba(X_test)[:, 1]

        self.metrics = ModelEvaluation(
            accuracy=round(accuracy_score(y_test, y_pred), 4),
            precision=round(precision_score(y_test, y_pred, zero_division=0), 4),
            recall=round(recall_score(y_test, y_pred, zero_division=0), 4),
            f1_score=round(f1_score(y_test, y_pred, zero_division=0), 4),
            roc_auc=round(roc_auc_score(y_test, y_prob), 4),
        )

        logger.info(
            "Model eğitildi | Accuracy: %.4f | F1: %.4f | ROC-AUC: %.4f",
            self.metrics.accuracy,
            self.metrics.f1_score,
            self.metrics.roc_auc,
        )

        if self.model_path:
            self.save()

        return self.metrics

    def predict(self, features: dict[str, float]) -> dict:
        """Tek kayıt için arıza tahmini yapar."""
        if self.model is None:
            self.load()

        X = np.array([[features[col] for col in FEATURE_COLUMNS]])
        prob = float(self.model.predict_proba(X)[0][1])
        risk = self._get_risk_level(prob)
        recommendation = self._get_recommendation(prob, features)

        return {
            "ariza_olasiligi": round(prob, 4),
            "risk_seviyesi": risk,
            "bakim_onerisi": recommendation,
        }

    def predict_batch(self, df: pd.DataFrame) -> list[dict]:
        if self.model is None:
            self.load()

        predictions = []
        for _, row in df.iterrows():
            features = {col: row[col] for col in FEATURE_COLUMNS}
            predictions.append(self.predict(features))
        return predictions

    def save(self) -> None:
        if self.model is None or self.model_path is None:
            return
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"model": self.model, "metrics": self.metrics}, self.model_path)
        logger.info("Model kaydedildi: %s", self.model_path)

    def load(self) -> None:
        if self.model_path is None or not self.model_path.exists():
            raise FileNotFoundError("Eğitilmiş model bulunamadı. Önce modeli eğitin.")
        data = joblib.load(self.model_path)
        self.model = data["model"]
        self.metrics = data.get("metrics")
        logger.info("Model yüklendi: %s", self.model_path)

    @staticmethod
    def _get_risk_level(probability: float) -> str:
        if probability < 0.25:
            return "Düşük"
        if probability < 0.50:
            return "Orta"
        if probability < 0.75:
            return "Yüksek"
        return "Kritik"

    @staticmethod
    def _get_recommendation(probability: float, features: dict[str, float]) -> str:
        if probability < 0.25:
            return "Makine normal çalışma koşullarında. Rutin kontrol yeterli."
        if probability < 0.50:
            return "Sensör değerlerinde hafif sapma tespit edildi. Yakın takip önerilir."
        if probability < 0.75:
            suggestions = []
            if features["sicaklik"] > 75:
                suggestions.append("soğutma sistemi kontrolü")
            if features["titresim"] > 8:
                suggestions.append("titreşim analizi ve balans ayarı")
            if features["enerji_tuketimi"] > 50:
                suggestions.append("enerji tüketimi optimizasyonu")
            detail = ", ".join(suggestions) if suggestions else "planlı bakım"
            return f"Yüksek arıza riski. {detail.capitalize()} önerilir."
        return (
            "KRİTİK: Acil bakım gerekli! Makineyi durdurun, "
            "teknik ekibi bilgilendirin ve detaylı inceleme yapın."
        )

    @staticmethod
    def generate_training_labels(df: pd.DataFrame) -> pd.DataFrame:
        """Sensör verilerinden arıza etiketleri üretir."""
        df = df.copy()
        df["ariza_durumu"] = (
            (df["sicaklik"] > 80)
            | (df["titresim"] > 10)
            | (df["enerji_tuketimi"] > 55)
            | ((df["durus_suresi"] > 30) & (df["calisma_suresi"] < 400))
        ).astype(int)

        noise = np.random.random(len(df)) < 0.05
        df.loc[noise, "ariza_durumu"] = 1 - df.loc[noise, "ariza_durumu"]
        return df
