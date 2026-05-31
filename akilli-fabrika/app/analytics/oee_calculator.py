"""OEE (Overall Equipment Effectiveness) hesaplama modülü."""

from dataclasses import dataclass

import pandas as pd

from app.config.settings import settings


@dataclass
class OEEResult:
    kullanilabilirlik: float
    performans: float
    kalite: float
    oee: float


class OEECalculator:
    """
    OEE = Kullanılabilirlik × Performans × Kalite

    Kullanılabilirlik = Çalışma Süresi / Planlanan Üretim Süresi
    Performans = (İdeal Çevrim × Toplam Üretim) / Çalışma Süresi
    Kalite = Sağlam Parça / Toplam Üretim
    """

    def __init__(
        self,
        ideal_cycle_time: float | None = None,
        planned_time: float | None = None,
    ) -> None:
        self.ideal_cycle_time = ideal_cycle_time or settings.ideal_cycle_time_minutes
        self.planned_time = planned_time or settings.planned_production_time_minutes

    def calculate_from_aggregates(
        self,
        calisma_suresi: float,
        durus_suresi: float,
        uretim_miktari: int,
        saglam_parca: int,
    ) -> OEEResult:
        planned = calisma_suresi + durus_suresi
        if planned <= 0:
            planned = self.planned_time

        kullanilabilirlik = (calisma_suresi / planned * 100) if planned > 0 else 0.0
        kullanilabilirlik = min(kullanilabilirlik, 100.0)

        if calisma_suresi > 0 and uretim_miktari > 0:
            performans = (self.ideal_cycle_time * uretim_miktari / calisma_suresi) * 100
            performans = min(performans, 100.0)
        else:
            performans = 0.0

        kalite = (saglam_parca / uretim_miktari * 100) if uretim_miktari > 0 else 0.0
        oee = (kullanilabilirlik * performans * kalite) / 10000

        return OEEResult(
            kullanilabilirlik=round(kullanilabilirlik, 2),
            performans=round(performans, 2),
            kalite=round(kalite, 2),
            oee=round(oee, 2),
        )

    def calculate_from_dataframe(self, df: pd.DataFrame) -> OEEResult:
        if df.empty:
            return OEEResult(0, 0, 0, 0)

        return self.calculate_from_aggregates(
            calisma_suresi=df["calisma_suresi"].sum(),
            durus_suresi=df["durus_suresi"].sum(),
            uretim_miktari=int(df["uretim_miktari"].sum()),
            saglam_parca=int(df["saglam_parca"].sum()),
        )

    def calculate_by_period(self, df: pd.DataFrame, period: str) -> pd.DataFrame:
        if df.empty:
            return pd.DataFrame()

        df = df.copy()
        df["tarih_saat"] = pd.to_datetime(df["tarih_saat"])

        if period == "daily":
            df["period"] = df["tarih_saat"].dt.strftime("%Y-%m-%d")
        elif period == "weekly":
            df["period"] = df["tarih_saat"].dt.to_period("W").astype(str)
        elif period == "monthly":
            df["period"] = df["tarih_saat"].dt.to_period("M").astype(str)
        else:
            raise ValueError(f"Geçersiz period: {period}")

        results = []
        for period_val, group in df.groupby("period"):
            oee = self.calculate_from_dataframe(group)
            results.append(
                {
                    "period": period_val,
                    "kullanilabilirlik": oee.kullanilabilirlik,
                    "performans": oee.performans,
                    "kalite": oee.kalite,
                    "oee": oee.oee,
                }
            )
        return pd.DataFrame(results)

    def calculate_by_machine(self, df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return pd.DataFrame()

        results = []
        for machine_code, group in df.groupby("machine_code"):
            oee = self.calculate_from_dataframe(group)
            results.append(
                {
                    "machine_code": machine_code,
                    "kullanilabilirlik": oee.kullanilabilirlik,
                    "performans": oee.performans,
                    "kalite": oee.kalite,
                    "oee": oee.oee,
                }
            )
        return pd.DataFrame(results).sort_values("oee", ascending=False)
