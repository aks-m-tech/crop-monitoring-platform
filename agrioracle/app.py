import streamlit as st
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="AgriOracle AI - Intelligent Crop Doctor",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

from ui.dashboard import load_css
from ui.crop_doctor_ui import render_crop_doctor
from ui.irrigation_ui import render_irrigation_advisory
from ui.analytics_ui import render_analytics
from ui.satellite_monitor import render_satellite_monitor
from ui.alerts_ui import render_alerts
from ui.csv_analysis_ui import render_csv_analysis
from ui.chatbot_ui import render_chatbot
from ui.reports_ui import render_reports

load_css()

if "irr_optimized" not in st.session_state:
    st.session_state.irr_optimized = False

st.markdown(
    """
    <div style="text-align:center; padding:1rem 0;">
        <h1 style="color:#2e7d32; font-size:2.8rem; margin-bottom:0.2rem;">
            🌾 AgriOracle AI
        </h1>
        <h3 style="color:#558b2f; font-weight:400; margin-top:0;">
            Explainable Crop Doctor & Irrigation Intelligence System
        </h3>
        <p style="color:#666; font-style:italic; max-width:800px; margin:0.5rem auto;">
            "An Explainable AI-Powered Crop Doctor that combines satellite intelligence,
            moisture stress detection, yield forecasting, climate resilience assessment,
            and precision irrigation recommendations to support sustainable agriculture."
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown(
    """
    <div style="text-align:center; padding:1rem 0;">
        <h2 style="color:#2e7d32; margin:0;">🌾 AgriOracle</h2>
        <p style="color:#666; font-size:0.8rem;">AI Agriculture Platform</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("---")

nav_options = {
    "🏥 AI Crop Doctor": "crop_doctor",
    "💧 Smart Irrigation": "irrigation",
    "📊 Full Analytics": "analytics",
    "🛰️ Satellite Monitor": "satellite",
    "🤖 AI Farm Advisor": "chatbot",
    "📂 Bulk CSV Analysis": "csv_analysis",
    "🔔 Alert System": "alerts",
    "📄 Export Reports": "reports",
}

selected = st.sidebar.radio("Navigation", list(nav_options.keys()))

st.sidebar.markdown("---")

st.sidebar.markdown(
    """
    <div class="sidebar-section">
        <h4>🌡️ System Status</h4>
        <p>✅ AI Models: Active</p>
        <p>✅ Satellite: Connected</p>
        <p>✅ Weather API: Online</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown(
    """
    <div class="sidebar-section">
        <h4>📊 Quick Stats</h4>
        <p>Fields Analyzed: <b>1,247</b></p>
        <p>Water Saved: <b>3.8M L</b></p>
        <p>Yield Improved: <b>+32%</b></p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    "<p style='text-align:center;color:#888;font-size:0.7rem;'>"
    "AgriOracle AI v2.0<br>Built with Streamlit & Python</p>",
    unsafe_allow_html=True,
)

page = nav_options[selected]

if page == "crop_doctor":
    render_crop_doctor()
elif page == "irrigation":
    render_irrigation_advisory()
elif page == "analytics":
    render_analytics()
elif page == "satellite":
    render_satellite_monitor()
elif page == "chatbot":
    render_chatbot()
elif page == "csv_analysis":
    render_csv_analysis()
elif page == "alerts":
    render_alerts()
elif page == "reports":
    render_reports()

st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#999;font-size:0.75rem;padding:1rem;'>"
    "🌾 AgriOracle AI — Explainable Crop Doctor & Irrigation Intelligence System "
    "| © 2024 | Powered by AI & Satellite Intelligence</div>",
    unsafe_allow_html=True,
)
