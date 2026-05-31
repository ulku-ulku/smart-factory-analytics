"""Makine Sağlığı sayfası."""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from dashboard.utils import fetch_api, get_date_params, render_kpi_card, sidebar_filters

st.set_page_config(page_title="Makine Sağlığı", layout="wide")
st.title("🔧 Makine Sağlığı")

start_date, end_date, vardiya, machine_id = sidebar_filters()
params = get_date_params(start_date, end_date)

prod_data = fetch_api("production", params)
if not prod_data:
    st.warning("Veri yüklenemedi.")
    st.stop()

s = prod_data["summary"]
c1, c2, c3 = st.columns(3)
with c1:
    render_kpi_card("Ort. Sıcaklık", f"{s['ortalama_sicaklik']:.1f} °C", color="#d62728")
with c2:
    render_kpi_card("Ort. Titreşim", f"{s['ortalama_titresim']:.2f} mm/s", color="#ff7f0e")
with c3:
    render_kpi_card("Ort. Enerji", f"{s['ortalama_enerji']:.1f} kWh", color="#4361ee")

predictions = fetch_api("predictive-maintenance/machines", params)
if predictions:
    df = pd.DataFrame(predictions)
    risk_colors = {"Düşük": "#2ca02c", "Orta": "#ff7f0e", "Yüksek": "#d62728", "Kritik": "#8b0000"}
    fig = px.bar(
        df, x="machine_code", y="ariza_olasiligi",
        color="risk_seviyesi", color_discrete_map=risk_colors,
        title="Makine Arıza Olasılıkları",
    )
    fig.update_layout(template="plotly_white", height=400)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Makine Durum Tablosu")
    st.dataframe(df, use_container_width=True, hide_index=True)
