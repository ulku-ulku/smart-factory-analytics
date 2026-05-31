"""Yapay zeka içgörü motoru - otomatik yorum üretimi."""

from datetime import datetime, timedelta

import pandas as pd
from sqlalchemy.orm import Session

from app.analytics.oee_calculator import OEECalculator
from app.analytics.quality_analyzer import QualityAnalyzer
from app.repositories.downtime_repository import DowntimeRepository
from app.repositories.production_repository import ProductionRepository


class InsightEngine:
    """Fabrika verilerinden otomatik Türkçe içgörüler üretir."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.production_repo = ProductionRepository(db)
        self.downtime_repo = DowntimeRepository(db)
        self.oee_calc = OEECalculator()
        self.quality_analyzer = QualityAnalyzer()

    def generate_insights(
        self,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[str]:
        end_date = end_date or datetime.now()
        start_date = start_date or (end_date - timedelta(days=30))

        insights: list[str] = []
        insights.extend(self._downtime_insights(start_date, end_date))
        insights.extend(self._quality_insights(start_date, end_date))
        insights.extend(self._oee_insights(start_date, end_date))
        insights.extend(self._maintenance_insights(start_date, end_date))

        return insights[:15]

    def _downtime_insights(self, start: datetime, end: datetime) -> list[str]:
        insights = []
        df = self.downtime_repo.to_dataframe(start, end)
        if df.empty:
            return insights

        week_ago = end - timedelta(days=7)
        prev_week = week_ago - timedelta(days=7)

        current = df[df["tarih_saat"] >= week_ago]
        previous = df[(df["tarih_saat"] >= prev_week) & (df["tarih_saat"] < week_ago)]

        if not current.empty and not previous.empty:
            curr_by_machine = current.groupby("machine_code")["durus_suresi"].sum()
            prev_by_machine = previous.groupby("machine_code")["durus_suresi"].sum()

            for machine, curr_val in curr_by_machine.items():
                prev_val = prev_by_machine.get(machine, 0)
                if prev_val > 0 and curr_val > prev_val:
                    pct = ((curr_val - prev_val) / prev_val) * 100
                    if pct > 5:
                        insights.append(
                            f"Makine {machine} son 7 günde %{pct:.0f} daha fazla duruş yaşamıştır."
                        )

        top_reason = df.groupby("durus_nedeni")["durus_suresi"].sum().idxmax()
        total = df["durus_suresi"].sum()
        reason_total = df[df["durus_nedeni"] == top_reason]["durus_suresi"].sum()
        if total > 0:
            pct = (reason_total / total) * 100
            insights.append(
                f"En sık duruş nedeni '{top_reason}' olup toplam duruşun %{pct:.0f}'ini oluşturmaktadır."
            )

        return insights

    def _quality_insights(self, start: datetime, end: datetime) -> list[str]:
        insights = []
        df = self.production_repo.to_dataframe(start, end)
        if df.empty:
            return insights

        result = self.quality_analyzer.analyze(df)
        by_shift = {s["vardiya"]: s["hata_orani"] for s in result["by_shift"]}

        if "Gece" in by_shift and "Gündüz" in by_shift:
            gece = by_shift["Gece"]
            gunduz = by_shift["Gündüz"]
            if gunduz > 0 and gece > gunduz:
                pct = ((gece - gunduz) / gunduz) * 100
                insights.append(
                    f"Gece vardiyasında hata oranı gündüze göre %{pct:.0f} daha yüksektir."
                )

        worst = result["by_machine"]
        if worst:
            w = worst[0] if isinstance(worst, list) else worst.iloc[0].to_dict()
            insights.append(
                f"En yüksek hata oranı {w['machine_code']} makinesinde (%{w['hata_orani']:.1f})."
            )

        return insights

    def _oee_insights(self, start: datetime, end: datetime) -> list[str]:
        insights = []
        df = self.production_repo.to_dataframe(start, end)
        if df.empty:
            return insights

        overall = self.oee_calc.calculate_from_dataframe(df)
        if overall.oee < 65:
            insights.append(
                f"Genel OEE %{overall.oee:.1f} ile hedef (%75) altındadır. "
                f"En düşük bileşen: {self._weakest_oee_component(overall)}."
            )
        elif overall.oee >= 85:
            insights.append(f"Genel OEE %{overall.oee:.1f} ile mükemmel seviyededir.")

        by_machine = self.oee_calc.calculate_by_machine(df)
        if not by_machine.empty:
            best = by_machine.iloc[0]
            worst = by_machine.iloc[-1]
            insights.append(
                f"En yüksek OEE: {best['machine_code']} (%{best['oee']:.1f}), "
                f"en düşük: {worst['machine_code']} (%{worst['oee']:.1f})."
            )

        return insights

    def _maintenance_insights(self, start: datetime, end: datetime) -> list[str]:
        insights = []
        df = self.production_repo.to_dataframe(start, end)
        if df.empty:
            return insights

        from app.analytics.predictive_maintenance import PredictiveMaintenanceModel
        from app.config.settings import settings

        model = PredictiveMaintenanceModel(model_path=settings.model_path)
        try:
            model.load()
        except FileNotFoundError:
            return insights

        latest = df.sort_values("tarih_saat").groupby("machine_code").last()
        for machine_code, row in latest.iterrows():
            pred = model.predict(
                {
                    "sicaklik": row["sicaklik"],
                    "titresim": row["titresim"],
                    "enerji_tuketimi": row["enerji_tuketimi"],
                    "calisma_suresi": row["calisma_suresi"],
                }
            )
            if pred["risk_seviyesi"] in ("Yüksek", "Kritik"):
                insights.append(f"Makine {machine_code} için bakım önerilmektedir.")

        return insights

    @staticmethod
    def _weakest_oee_component(oee) -> str:
        components = {
            "Kullanılabilirlik": oee.kullanilabilirlik,
            "Performans": oee.performans,
            "Kalite": oee.kalite,
        }
        return min(components, key=components.get)
