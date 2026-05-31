"""Kalite Analizi sayfası."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from dashboard.components.charts import bar_chart, line_chart
from dashboard.utils import fetch_api, get_date_params, render_kpi_card, sidebar_filters

st.set_page_config(page_title="Kalite Analizi", layout="wide")
st.title("✅ Kalite Analizi")

start_date, end_date, vardiya, machine_id = sidebar_filters()
params = get_date_params(start_date, end_date)
if vardiya != "Tümü":
    params["vardiya"] = vardiya
if machine_id:
    params["machine_id"] = machine_id

data = fetch_api("quality", params)
if not data:
    st.warning("Veri yüklenemedi.")
    st.stop()

s = data["summary"]
c1, c2, c3 = st.columns(3)
with c1:
    render_kpi_card("Hata Oranı", f"%{s['hata_orani']:.2f}", color="#d62728")
with c2:
    render_kpi_card("Kalite Oranı", f"%{s['kalite_orani']:.2f}", color="#2ca02c")
with c3:
    render_kpi_card("Toplam Hatalı", f"{s['toplam_hatali']:,}", color="#ff7f0e")

if data["trend"]:
    df = pd.DataFrame(data["trend"])
    st.plotly_chart(line_chart(df, "tarih", "hata_orani", "Hata Oranı Trendi (%)", "#d62728"), use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    if data["by_machine"]:
        df = pd.DataFrame(data["by_machine"])
        st.plotly_chart(bar_chart(df, "machine_code", "hata_orani", "Makine Bazlı Hata Oranı", "#d62728"), use_container_width=True)
with col2:
    if data["by_shift"]:
        df = pd.DataFrame(data["by_shift"])
        st.plotly_chart(bar_chart(df, "vardiya", "hata_orani", "Vardiya Bazlı Hata Oranı", "#ff7f0e"), use_container_width=True)
