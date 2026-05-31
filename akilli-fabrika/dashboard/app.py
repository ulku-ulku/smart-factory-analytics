"""Akıllı Fabrika Yönetici Paneli - Ana uygulama."""

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dashboard.components.charts import gauge_chart, line_chart
from dashboard.components.pdf_report import generate_pdf_report
from dashboard.utils import fetch_api, get_date_params, render_kpi_card, sidebar_filters

st.set_page_config(
    page_title="Akıllı Fabrika Platformu",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-header { font-size: 2rem; font-weight: 700; color: #1a1a2e; }
    .insight-box {
        background: #f0f4ff; border-left: 4px solid #4361ee;
        padding: 0.8rem 1rem; border-radius: 6px; margin: 0.4rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<p class="main-header">🏭 Akıllı Fabrika Analitik Platformu</p>', unsafe_allow_html=True)
st.caption("Endüstriyel Boya Hattı - OEE, Kalite, Duruş ve Kestirimci Bakım")

start_date, end_date, vardiya, machine_id = sidebar_filters()
params = get_date_params(start_date, end_date)
if vardiya != "Tümü":
    params["vardiya"] = vardiya
if machine_id:
    params["machine_id"] = machine_id

# KPI verileri
oee_data = fetch_api("oee", params)
prod_data = fetch_api("production", params)
quality_data = fetch_api("quality", params)
downtime_data = fetch_api("downtime", params)
insights_data = fetch_api("insights", params)

col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    oee_val = oee_data["summary"]["oee"] if oee_data else 0
    render_kpi_card("OEE", f"%{oee_val:.1f}", color="#4361ee")
with col2:
    prod_val = prod_data["summary"]["toplam_uretim"] if prod_data else 0
    render_kpi_card("Toplam Üretim", f"{prod_val:,}", color="#2ca02c")
with col3:
    qual_val = quality_data["summary"]["hata_orani"] if quality_data else 0
    render_kpi_card("Hata Oranı", f"%{qual_val:.2f}", color="#d62728")
with col4:
    down_val = downtime_data["toplam_durus_suresi"] if downtime_data else 0
    render_kpi_card("Toplam Duruş", f"{down_val:,.0f} dk", color="#ff7f0e")
with col5:
    avail = oee_data["summary"]["kullanilabilirlik"] if oee_data else 0
    render_kpi_card("Kullanılabilirlik", f"%{avail:.1f}", color="#9467bd")

st.divider()

left, right = st.columns([2, 1])

with left:
    st.subheader("OEE Trendi")
    if oee_data and oee_data.get("daily"):
        df = pd.DataFrame([
            {"period": d["period"], **d["metrics"]} for d in oee_data["daily"]
        ])
        st.plotly_chart(line_chart(df, "period", "oee", "Günlük OEE (%)"), use_container_width=True)

with right:
    st.subheader("OEE Göstergesi")
    if oee_data:
        st.plotly_chart(gauge_chart(oee_data["summary"]["oee"], "Genel OEE"), use_container_width=True)

st.subheader("🤖 AI İçgörüler")
if insights_data and insights_data.get("insights"):
    for insight in insights_data["insights"]:
        st.markdown(f'<div class="insight-box">💡 {insight}</div>', unsafe_allow_html=True)
else:
    st.info("Henüz içgörü üretilemedi. API'nin çalıştığından emin olun.")

st.divider()
if st.button("📄 PDF Rapor Oluştur"):
    sections = {}
    if oee_data:
        s = oee_data["summary"]
        sections["OEE Özeti"] = [
            f"OEE: %{s['oee']:.1f}",
            f"Kullanılabilirlik: %{s['kullanilabilirlik']:.1f}",
            f"Performans: %{s['performans']:.1f}",
            f"Kalite: %{s['kalite']:.1f}",
        ]
    if insights_data:
        sections["AI İçgörüler"] = insights_data.get("insights", [])
    if sections:
        pdf_bytes = generate_pdf_report("Genel Bakış Raporu", sections)
        st.download_button("Raporu İndir", pdf_bytes, "fabrika_rapor.pdf", "application/pdf")
