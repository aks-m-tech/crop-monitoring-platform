import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import pandas as pd
from utils.data_generator import generate_time_series_ndvi


def render_kpi_card(title, value, delta=None, suffix=""):
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(
            f"""
            <div class="kpi-card" style="text-align:center;">
                <h4 style="color:#666; margin-bottom:0.5rem;">{title}</h4>
                <h1 style="color:#2e7d32; font-size:2.5rem; margin:0;">{value}{suffix}</h1>
                {f'<p style="color:#888;">Δ {delta}</p>' if delta else ''}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_ndvi_trend_chart(days=120):
    ndvi_data = generate_time_series_ndvi(days=days)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        y=ndvi_data,
        mode="lines",
        name="NDVI",
        line=dict(color="#4caf50", width=3),
        fill="tozeroy",
        fillcolor="rgba(76, 175, 80, 0.15)",
    ))
    fig.add_hline(y=0.6, line_dash="dash", line_color="#2e7d32",
                  annotation_text="Healthy Threshold", annotation_position="bottom right")
    fig.add_hline(y=0.3, line_dash="dash", line_color="#f57c00",
                  annotation_text="Stress Threshold", annotation_position="bottom right")
    fig.update_layout(
        title="NDVI Trend Over Time",
        xaxis_title="Days",
        yaxis_title="NDVI",
        yaxis_range=[0, 1],
        template="plotly_white",
        height=350,
        margin=dict(l=40, r=40, t=50, b=40),
    )
    return fig


def render_stress_distribution(stress_levels):
    labels = ["Healthy", "Mild Stress", "Moderate Stress", "Severe Stress"]
    colors = ["#4caf50", "#ffc107", "#f57c00", "#d32f2f"]
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=stress_levels,
        marker=dict(colors=colors),
        textinfo="label+percent",
        hole=0.4,
    )])
    fig.update_layout(
        title="Stress Distribution",
        template="plotly_white",
        height=350,
    )
    return fig


def render_gauge(value, title, max_val=100, color_ranges=None):
    if color_ranges is None:
        color_ranges = [(0, 33, "#4caf50"), (33, 66, "#ffc107"), (66, 100, "#d32f2f")]
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        title={"text": title, "font": {"size": 16}},
        number={"suffix": "%" if max_val == 100 else "", "font": {"size": 24, "color": "#2e7d32"}},
        gauge={
            "axis": {"range": [0, max_val], "tickwidth": 1},
            "bar": {"color": "rgba(0,0,0,0)"},
            "steps": [
                {"range": [r[0], r[1]], "color": c} for r, c in
                [((0, max_val * 0.35), "#e8f5e9"), ((max_val * 0.35, max_val * 0.65), "#fff8e1"),
                 ((max_val * 0.65, max_val), "#ffebee")]
            ],
            "threshold": {
                "line": {"color": "red", "width": 4},
                "thickness": 0.75,
                "value": value,
            },
        },
    ))
    fig.update_layout(height=250, margin=dict(l=30, r=30, t=50, b=30))
    return fig


def render_risk_gauge(risk_score):
    if risk_score <= 30:
        color = "#4caf50"
        status = "Safe"
    elif risk_score <= 60:
        color = "#ffc107"
        status = "Watch"
    elif risk_score <= 80:
        color = "#f57c00"
        status = "Warning"
    else:
        color = "#d32f2f"
        status = "Critical"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=risk_score,
        title={"text": f"Risk Level: {status}", "font": {"size": 16, "color": color}},
        number={"suffix": "/100", "font": {"size": 28, "color": color}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1},
            "bar": {"color": color, "thickness": 0.8},
            "steps": [
                {"range": [0, 30], "color": "#e8f5e9"},
                {"range": [30, 60], "color": "#fff8e1"},
                {"range": [60, 80], "color": "#ffe0b2"},
                {"range": [80, 100], "color": "#ffcdd2"},
            ],
            "threshold": {
                "line": {"color": color, "width": 6},
                "thickness": 0.9,
                "value": risk_score,
            },
        },
    ))
    fig.update_layout(height=300, margin=dict(l=30, r=30, t=60, b=30))
    return fig


def render_comparison_bar(traditional, ai_recommended, title="Water Usage Comparison"):
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=["Traditional", "AI Recommended"],
        y=[traditional, ai_recommended],
        marker_color=["#f57c00", "#4caf50"],
        text=[f"{traditional} mm", f"{ai_recommended} mm"],
        textposition="outside",
    ))
    fig.update_layout(
        title=title,
        yaxis_title="Millimeters (mm)",
        template="plotly_white",
        height=350,
        showlegend=False,
    )
    return fig


def render_radar_chart(scores_dict, title="Component Scores"):
    categories = list(scores_dict.keys())
    values = list(scores_dict.values())
    fig = go.Figure(data=go.Scatterpolar(
        r=values + [values[0]],
        theta=categories + [categories[0]],
        fill="toself",
        line=dict(color="#4caf50", width=3),
        marker=dict(color="#2e7d32", size=6),
    ))
    fig.update_layout(
        title=title,
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100]),
        ),
        template="plotly_white",
        height=400,
    )
    return fig


def render_yield_forecast_chart(without, with_irrigation):
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=["Without Irrigation", "With Recommended Irrigation"],
        y=[without, with_irrigation],
        marker_color=["#e53935", "#43a047"],
        text=[f"{without} tons/ha", f"{with_irrigation} tons/ha"],
        textposition="outside",
    ))
    improvement = ((with_irrigation - without) / max(0.1, without)) * 100
    fig.add_annotation(
        x=1.5, y=max(without, with_irrigation) * 1.15,
        text=f"+{improvement:.1f}% Improvement",
        showarrow=False,
        font=dict(size=14, color="#2e7d32"),
    )
    fig.update_layout(
        title="Yield Forecast Comparison",
        yaxis_title="Tons/Hectare",
        template="plotly_white",
        height=350,
    )
    return fig


def render_weekly_forecast(forecast_data):
    df = pd.DataFrame(forecast_data)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["day"],
        y=df["rainfall_mm"],
        name="Rainfall",
        marker_color="#2196f3",
        yaxis="y",
    ))
    fig.add_trace(go.Scatter(
        x=df["day"],
        y=df["temp_max"],
        name="Max Temp",
        marker_color="#f44336",
        yaxis="y2",
        mode="lines+markers",
        line=dict(width=3),
    ))
    fig.add_trace(go.Scatter(
        x=df["day"],
        y=df["temp_min"],
        name="Min Temp",
        marker_color="#2196f3",
        yaxis="y2",
        mode="lines+markers",
        line=dict(width=2, dash="dot"),
    ))
    fig.update_layout(
        title="7-Day Weather Forecast",
        xaxis_title="Day",
        yaxis=dict(title="Rainfall (mm)", side="left"),
        yaxis2=dict(title="Temperature (°C)", overlaying="y", side="right"),
        template="plotly_white",
        height=350,
        hovermode="x unified",
    )
    return fig


def render_priority_table(ranking):
    if not ranking:
        return None
    df = pd.DataFrame(ranking)
    colors = {1: "#ffebee", 2: "#fff3e0", 3: "#fff8e1"}
    df["color"] = df["rank"].map(lambda r: colors.get(r, "#f5f5f5"))
    fig = go.Figure(data=[go.Table(
        header=dict(
            values=["Rank", "Field ID", "Crop Type", "Stress Level", "Moisture %", "Priority"],
            fill_color="#2e7d32",
            font=dict(color="white", size=12),
            align="center",
            height=35,
        ),
        cells=dict(
            values=[df["rank"], df["field_id"], df["crop_type"],
                    df["stress_level"], df["soil_moisture"], df["priority"]],
            fill_color=[df["color"]] * 6,
            align="center",
            font=dict(size=11),
            height=30,
        ),
    )])
    fig.update_layout(height=60 + 30 * len(ranking), margin=dict(l=0, r=0, t=0, b=0))
    return fig


def load_css():
    with open("assets/styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
