"""Dashboard yardımcı fonksiyonları ve API istemcisi."""

import os
from datetime import datetime, timedelta

import httpx
import pandas as pd
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


@st.cache_data(ttl=300)
def fetch_api(endpoint: str, params: dict | None = None) -> dict | list | None:
    try:
        response = httpx.get(f"{API_BASE_URL}/api/{endpoint}", params=params, timeout=30.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"API bağlantı hatası: {e}")
        return None


def get_date_params(start_date, end_date) -> dict:
    return {
        "start_date": datetime.combine(start_date, datetime.min.time()).isoformat(),
        "end_date": datetime.combine(end_date, datetime.max.time()).isoformat(),
    }


def render_kpi_card(label: str, value: str, delta: str | None = None, color: str = "#1f77b4"):
    st.markdown(
        f"""
        <div style="background: linear-gradient(135deg, {color}22, {color}11);
                    border-left: 4px solid {color}; padding: 1rem 1.2rem;
                    border-radius: 8px; margin-bottom: 0.5rem;">
            <p style="margin:0; color:#666; font-size:0.85rem;">{label}</p>
            <h3 style="margin:0.2rem 0; color:{color};">{value}</h3>
            {f'<p style="margin:0; font-size:0.8rem; color:#888;">{delta}</p>' if delta else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )


def sidebar_filters():
    st.sidebar.header("Filtreler")
    end_date = st.sidebar.date_input("Bitiş Tarihi", datetime.now().date())
    start_date = st.sidebar.date_input(
        "Başlangıç Tarihi",
        (datetime.now() - timedelta(days=30)).date(),
    )
    vardiya = st.sidebar.selectbox("Vardiya", ["Tümü", "Gündüz", "Akşam", "Gece"])
    machines_data = fetch_api("machines")
    machine_options = {"Tümü": None}
    if machines_data:
        for m in machines_data.get("items", []):
            machine_options[f"{m['machine_code']} - {m['name']}"] = m["id"]

    selected_machine = st.sidebar.selectbox("Makine", list(machine_options.keys()))
    return start_date, end_date, vardiya, machine_options[selected_machine]
