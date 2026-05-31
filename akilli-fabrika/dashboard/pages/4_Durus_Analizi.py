"""Duruş Analizi sayfası."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from dashboard.components.charts import bar_chart, heatmap_chart, line_chart
from dashboard.utils import fetch_api, get_date_params, render_kpi_card, sidebar_filters

st.set_page_config(page_title="Duruş Analizi", layout="wide")
st.title("⏸️ Duruş Analizi")

start_date, end_date, vardiya, machine_id = sidebar_filters()
params = get_date_params(start_date, end_date)
if vardiya != "Tümü":
    params["vardiya"] = vardiya
if machine_id:
    params["machine_id"] = machine_id

data = fetch_api("downtime", params)
if not data:
    st.warning("Veri yüklenemedi.")
    st.stop()

c1, c2 = st.columns(2)
with c1:
    render_kpi_card("Toplam Duruş", f"{data['toplam_durus_suresi']:,.0f} dk", color="#ff7f0e")
with c2:
    render_kpi_card("Toplam Olay", f"{data['toplam_olay']:,}", color="#d62728")

if data["en_sik_nedenler"]:
    df = pd.DataFrame(data["en_sik_nedenler"])
    st.plotly_chart(bar_chart(df, "durus_nedeni", "toplam_sure", "En Sık Duruş Nedenleri", "#ff7f0e"), use_container_width=True)

if data["trend"]:
    df = pd.DataFrame(data["trend"])
    st.plotly_chart(line_chart(df, "tarih", "toplam_sure", "Duruş Süresi Trendi", "#d62728"), use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    if data["by_machine"]:
        df = pd.DataFrame(data["by_machine"])
        st.plotly_chart(bar_chart(df, "machine_code", "toplam_sure", "Makine Bazlı Duruş"), use_container_width=True)
with col2:
    if data["by_shift"]:
        df = pd.DataFrame(data["by_shift"])
        st.plotly_chart(bar_chart(df, "vardiya", "toplam_sure", "Vardiya Bazlı Duruş", "#9467bd"), use_container_width=True)

if data["heatmap"]:
    df = pd.DataFrame(data["heatmap"])
    st.plotly_chart(heatmap_chart(df, "vardiya", "machine_code", "toplam_sure", "Duruş Heatmap"), use_container_width=True)
