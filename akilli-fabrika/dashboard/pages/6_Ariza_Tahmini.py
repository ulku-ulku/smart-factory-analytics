"""Arıza Tahmini sayfası."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import httpx
import os

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="Arıza Tahmini", layout="wide")
st.title("🔮 Arıza Tahmini - Kestirimci Bakım")

st.markdown("Sensör verilerini girerek makine arıza olasılığını tahmin edin.")

col1, col2 = st.columns(2)
with col1:
    sicaklik = st.number_input("Sıcaklık (°C)", min_value=0.0, max_value=150.0, value=65.0)
    titresim = st.number_input("Titreşim (mm/s)", min_value=0.0, max_value=30.0, value=4.0)
with col2:
    enerji = st.number_input("Enerji Tüketimi (kWh)", min_value=0.0, max_value=100.0, value=35.0)
    calisma = st.number_input("Çalışma Süresi (dk)", min_value=0.0, max_value=480.0, value=450.0)

if st.button("Tahmin Yap", type="primary"):
    try:
        response = httpx.post(
            f"{API_BASE_URL}/api/predictive-maintenance/predict",
            json={
                "sicaklik": sicaklik,
                "titresim": titresim,
                "enerji_tuketimi": enerji,
                "calisma_suresi": calisma,
            },
            timeout=30.0,
        )
        response.raise_for_status()
        result = response.json()
        pred = result["prediction"]

        risk_colors = {"Düşük": "🟢", "Orta": "🟡", "Yüksek": "🟠", "Kritik": "🔴"}
        st.success(f"{risk_colors.get(pred['risk_seviyesi'], '⚪')} Risk Seviyesi: **{pred['risk_seviyesi']}**")
        st.metric("Arıza Olasılığı", f"%{pred['ariza_olasiligi'] * 100:.1f}")
        st.info(f"**Bakım Önerisi:** {pred['bakim_onerisi']}")

        if result.get("model_metrics"):
            m = result["model_metrics"]
            st.subheader("Model Performans Metrikleri")
            mc1, mc2, mc3, mc4, mc5 = st.columns(5)
            mc1.metric("Accuracy", f"{m['accuracy']:.4f}")
            mc2.metric("Precision", f"{m['precision']:.4f}")
            mc3.metric("Recall", f"{m['recall']:.4f}")
            mc4.metric("F1 Score", f"{m['f1_score']:.4f}")
            mc5.metric("ROC-AUC", f"{m['roc_auc']:.4f}")
    except Exception as e:
        st.error(f"Tahmin hatası: {e}")

st.divider()
st.subheader("Sensör Eşik Değerleri")
st.markdown("""
| Parametre | Normal | Uyarı | Kritik |
|-----------|--------|-------|--------|
| Sıcaklık | < 70°C | 70-80°C | > 80°C |
| Titreşim | < 6 mm/s | 6-10 mm/s | > 10 mm/s |
| Enerji | < 45 kWh | 45-55 kWh | > 55 kWh |
""")
