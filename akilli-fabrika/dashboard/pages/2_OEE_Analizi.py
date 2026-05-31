"""OEE Analizi sayfası."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from dashboard.components.charts import bar_chart, gauge_chart, multi_line_oee
from dashboard.utils import fetch_api, get_date_params, render_kpi_card, sidebar_filters

st.set_page_config(page_title="OEE Analizi", layout="wide")
st.title("⚙️ OEE Analizi")

start_date, end_date, vardiya, machine_id = sidebar_filters()
params = get_date_params(start_date, end_date)
if vardiya != "Tümü":
    params["vardiya"] = vardiya
if machine_id:
    params["machine_id"] = machine_id

data = fetch_api("oee", params)
if not data:
    st.warning("Veri yüklenemedi.")
    st.stop()

s = data["summary"]
c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("OEE", f"%{s['oee']:.1f}", color="#4361ee")
with c2:
    render_kpi_card("Kullanılabilirlik", f"%{s['kullanilabilirlik']:.1f}", color="#ff7f0e")
with c3:
    render_kpi_card("Performans", f"%{s['performans']:.1f}", color="#2ca02c")
with c4:
    render_kpi_card("Kalite", f"%{s['kalite']:.1f}", color="#d62728")

st.plotly_chart(gauge_chart(s["oee"], "Genel OEE"), use_container_width=True)

tab1, tab2, tab3 = st.tabs(["Günlük", "Haftalık", "Aylık"])
for tab, key in [(tab1, "daily"), (tab2, "weekly"), (tab3, "monthly")]:
    with tab:
        if data.get(key):
            df = pd.DataFrame([{"period": d["period"], **d["metrics"]} for d in data[key]])
            st.plotly_chart(multi_line_oee(df, f"{key.title()} OEE Trendi"), use_container_width=True)

if data.get("by_machine"):
    df = pd.DataFrame([
        {"machine_code": m["machine_code"], **m["metrics"]} for m in data["by_machine"]
    ])
    st.plotly_chart(bar_chart(df, "machine_code", "oee", "Makine Bazlı OEE"), use_container_width=True)
