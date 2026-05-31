"""Duruş analizi modülü."""

import pandas as pd


class DowntimeAnalyzer:
    """Duruş verilerini analiz eder ve raporlar."""

    def analyze(self, df: pd.DataFrame) -> dict:
        if df.empty:
            return self._empty_result()

        top_reasons = (
            df.groupby("durus_nedeni")
            .agg(toplam_sure=("durus_suresi", "sum"), olay_sayisi=("durus_suresi", "count"))
            .reset_index()
            .sort_values("toplam_sure", ascending=False)
        )

        by_machine = (
            df.groupby("machine_code")
            .agg(toplam_sure=("durus_suresi", "sum"), olay_sayisi=("durus_suresi", "count"))
            .reset_index()
            .sort_values("toplam_sure", ascending=False)
        )

        by_shift = (
            df.groupby("vardiya")
            .agg(toplam_sure=("durus_suresi", "sum"), olay_sayisi=("durus_suresi", "count"))
            .reset_index()
            .sort_values("toplam_sure", ascending=False)
        )

        df = df.copy()
        df["tarih"] = pd.to_datetime(df["tarih_saat"]).dt.strftime("%Y-%m-%d")
        trend = (
            df.groupby("tarih")
            .agg(toplam_sure=("durus_suresi", "sum"), olay_sayisi=("durus_suresi", "count"))
            .reset_index()
            .sort_values("tarih")
        )

        heatmap = (
            df.groupby(["machine_code", "vardiya"])
            .agg(toplam_sure=("durus_suresi", "sum"))
            .reset_index()
        )

        return {
            "toplam_durus_suresi": float(df["durus_suresi"].sum()),
            "toplam_olay": int(len(df)),
            "en_sik_nedenler": top_reasons.to_dict("records"),
            "by_machine": by_machine.to_dict("records"),
            "by_shift": by_shift.to_dict("records"),
            "trend": trend.to_dict("records"),
            "heatmap": heatmap.to_dict("records"),
        }

    @staticmethod
    def _empty_result() -> dict:
        return {
            "toplam_durus_suresi": 0.0,
            "toplam_olay": 0,
            "en_sik_nedenler": [],
            "by_machine": [],
            "by_shift": [],
            "trend": [],
            "heatmap": [],
        }
