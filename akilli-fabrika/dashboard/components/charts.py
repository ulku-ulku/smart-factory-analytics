"""Plotly grafik yardımcıları."""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def bar_chart(df: pd.DataFrame, x: str, y: str, title: str, color: str = "#1f77b4"):
    fig = px.bar(df, x=x, y=y, title=title, color_discrete_sequence=[color])
    fig.update_layout(template="plotly_white", height=400)
    return fig


def line_chart(df: pd.DataFrame, x: str, y: str, title: str, color: str = "#2ca02c"):
    fig = px.line(df, x=x, y=y, title=title, markers=True, color_discrete_sequence=[color])
    fig.update_layout(template="plotly_white", height=400)
    return fig


def heatmap_chart(df: pd.DataFrame, x: str, y: str, z: str, title: str):
    pivot = df.pivot_table(index=y, columns=x, values=z, aggfunc="sum", fill_value=0)
    fig = px.imshow(
        pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        title=title,
        color_continuous_scale="Reds",
        aspect="auto",
    )
    fig.update_layout(template="plotly_white", height=400)
    return fig


def gauge_chart(value: float, title: str, max_val: float = 100):
    color = "#2ca02c" if value >= 75 else "#ff7f0e" if value >= 50 else "#d62728"
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": title},
        gauge={
            "axis": {"range": [0, max_val]},
            "bar": {"color": color},
            "steps": [
                {"range": [0, 50], "color": "#ffcccc"},
                {"range": [50, 75], "color": "#ffe0b2"},
                {"range": [75, 100], "color": "#c8e6c9"},
            ],
        },
    ))
    fig.update_layout(height=300)
    return fig


def multi_line_oee(df: pd.DataFrame, title: str):
    fig = go.Figure()
    for col, color in [("oee", "#1f77b4"), ("kullanilabilirlik", "#ff7f0e"),
                        ("performans", "#2ca02c"), ("kalite", "#d62728")]:
        if col in df.columns:
            fig.add_trace(go.Scatter(x=df["period"], y=df[col], mode="lines+markers", name=col.title()))
    fig.update_layout(title=title, template="plotly_white", height=400)
    return fig
