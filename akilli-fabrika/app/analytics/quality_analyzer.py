"""Kalite analizi modülü."""

import pandas as pd


class QualityAnalyzer:
    """Üretim kalite verilerini analiz eder."""

    def analyze(self, df: pd.DataFrame) -> dict:
        if df.empty:
            return self._empty_result()

        total_prod = int(df["uretim_miktari"].sum())
        total_defect = int(df["hatali_parca"].sum())
        defect_rate = (total_defect / total_prod * 100) if total_prod > 0 else 0.0

        by_machine = df.groupby("machine_code").agg(
            uretim_miktari=("uretim_miktari", "sum"),
            hatali_parca=("hatali_parca", "sum"),
        ).reset_index()
        by_machine["hata_orani"] = (
            by_machine["hatali_parca"] / by_machine["uretim_miktari"] * 100
        ).round(2)
        by_machine = by_machine.sort_values("hata_orani", ascending=False)

        by_shift = df.groupby("vardiya").agg(
            uretim_miktari=("uretim_miktari", "sum"),
            hatali_parca=("hatali_parca", "sum"),
        ).reset_index()
        by_shift["hata_orani"] = (
            by_shift["hatali_parca"] / by_shift["uretim_miktari"] * 100
        ).round(2)

        df = df.copy()
        df["tarih"] = pd.to_datetime(df["tarih_saat"]).dt.strftime("%Y-%m-%d")
        trend = (
            df.groupby("tarih")
            .agg(uretim_miktari=("uretim_miktari", "sum"), hatali_parca=("hatali_parca", "sum"))
            .reset_index()
        )
        trend["hata_orani"] = (
            trend["hatali_parca"] / trend["uretim_miktari"] * 100
        ).round(2)

        return {
            "summary": {
                "toplam_uretim": total_prod,
                "toplam_hatali": total_defect,
                "hata_orani": round(defect_rate, 2),
                "kalite_orani": round(100 - defect_rate, 2),
            },
            "by_machine": by_machine.to_dict("records"),
            "by_shift": by_shift.to_dict("records"),
            "trend": trend.to_dict("records"),
        }

    @staticmethod
    def _empty_result() -> dict:
        return {
            "summary": {
                "toplam_uretim": 0,
                "toplam_hatali": 0,
                "hata_orani": 0.0,
                "kalite_orani": 100.0,
            },
            "by_machine": [],
            "by_shift": [],
            "trend": [],
        }
