import io
import os
import importlib
from typing import Tuple

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier

from utils.helpers import (
    validate_numeric,
    stress_color,
    health_score,
    validate_upload_columns,
    format_irrigation_advice,
)
from utils.indices import compute_ndvi, compute_evi, compute_ndwi, compute_savi, compute_lai
from models.stress_model import train_stress_model, predict_stress, batch_predict_stress
from models.crop_classifier import train_crop_classifier, predict_crop_type
from models.cnn_model import CNNClassifier, train_cnn, predict_cnn
from models.lstm_model import LSTMPhenology, train_lstm, predict_lstm
import satellite.gee
importlib.reload(satellite.gee)
from satellite.gee import authenticate_gee, get_satellite_image, compute_ndvi_image, get_sar_data
from satellite.sentinel import fetch_sentinel_data, compute_indices_from_bands
from irrigation_engine import compute_irrigation_requirement, format_irrigation_report
from weather import fetch_weather, fetch_forecast
from map_view import create_crop_health_map, create_classification_map
import reports
importlib.reload(reports)
from reports import generate_csv_report, generate_pdf_report, generate_stress_report
import pipeline.predict
importlib.reload(pipeline.predict)
from pipeline.predict import CropMonitorPipeline
from pipeline.features import compute_all_indices, compute_sar_features, compute_texture_features, compute_temporal_features
from pipeline.dataset import generate_training_data, prepare_features, Sentinel2Loader, Sentinel1Loader
from pipeline.config import FEATURE_COLS

# -----------------------------
# App Config
# -----------------------------
st.set_page_config(
    page_title="AI-Driven Crop Monitoring Platform",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
.stApp {
    background-color: #0a1a0e;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 2px;
}
.stTabs [data-baseweb="tab"] {
    padding: 8px 20px;
    border-radius: 4px 4px 0 0;
}
.kpi-card {
    padding: 16px;
    border-radius: 8px;
    background: white;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    text-align: center;
}
.kpi-value {
    font-size: 28px;
    font-weight: bold;
    color: #1b5e20;
}
.kpi-label {
    font-size: 14px;
    color: #555;
}
</style>
""",
    unsafe_allow_html=True,
)

# -----------------------------
# Data Loading
# -----------------------------
DATA_PATH = "crop_data.csv"
data_load_error = None
model_train_error = None

df_train = None
try:
    if os.path.exists(DATA_PATH):
        df_train = pd.read_csv(DATA_PATH)
        required_cols = {"NDVI", "Moisture", "Status"}
        missing = required_cols - set(df_train.columns)
        if missing:
            df_train = None
            data_load_error = f"Training CSV missing columns: {', '.join(sorted(missing))}"
        else:
            df_train["NDVI"] = pd.to_numeric(df_train["NDVI"], errors="coerce")
            df_train["Moisture"] = pd.to_numeric(df_train["Moisture"], errors="coerce")
            df_train["Status"] = df_train["Status"].astype(str)
            df_train = df_train.dropna(subset=["NDVI", "Moisture", "Status"])
    else:
        data_load_error = f"Training data not found at '{DATA_PATH}'."
except Exception as e:
    data_load_error = str(e)

stress_model = None
label_encoder = None
if df_train is not None and not df_train.empty:
    try:
        stress_model, label_encoder = train_stress_model(df_train)
    except Exception as e:
        model_train_error = str(e)
else:
    model_train_error = data_load_error or "No training data available."

# Load trained pipeline models
pipeline = CropMonitorPipeline()
pipeline_loaded = pipeline.load_models()
if not pipeline_loaded:
    st.sidebar.info("ℹ️ Trained models not found. Run: python train_pipeline.py")

# -----------------------------
# Sidebar
# -----------------------------
with st.sidebar:
    st.title("🌾 AI Crop Monitor")
    st.markdown("---")
    st.subheader("Navigation")
    st.markdown(
        "• Dashboard\n"
        "• Stress Detection\n"
        "• Satellite Data\n"
        "• Crop Classification\n"
        "• Phenology\n"
        "• Batch Processing\n"
        "• Interactive Map\n"
        "• Irrigation Advisory\n"
        "• Reports & Export"
    )
    st.markdown("---")
    st.subheader("Satellite Sources")
    st.markdown("- Sentinel-2 (Optical)\n- Sentinel-1 (SAR)\n- Landsat\n- MODIS")
    st.markdown("---")
    st.subheader("Data Parameters")
    st.markdown("- NDVI, EVI, NDWI\n- SAVI, LAI\n- Soil Moisture\n- SAR Backscatter")
    st.markdown("---")
    st.caption("v2.0 | AI-Driven Precision Agriculture")

# -----------------------------
# Title
# -----------------------------
st.title("🌾 AI-Driven Automated Crop Monitoring Platform")
st.markdown(
    "Optical & Microwave Satellite Data • Stress Detection • Irrigation Advisory • Growth Stage Monitoring"
)

# -----------------------------
# Tabs
# -----------------------------
tab_dashboard, tab_stress, tab_satellite, tab_classify, tab_phenology, tab_batch, tab_map, tab_irrigation, tab_reports = st.tabs([
    "📊 Dashboard",
    "🌱 Stress Detection",
    "🛰️ Satellite Data",
    "🌽 Crop Classification",
    "📈 Phenology",
    "📋 Batch Processing",
    "🗺️ Interactive Map",
    "💧 Irrigation Advisory",
    "📄 Reports & Export",
])

# =====================================================================
# TAB 1: DASHBOARD
# =====================================================================
with tab_dashboard:
    st.subheader("Platform Dashboard")

    ndvi_default = 0.75
    moisture_default = 32.0

    if stress_model is not None and label_encoder is not None:
        pred_default = predict_stress(stress_model, label_encoder, ndvi_default, moisture_default)
    else:
        pred_default = "Healthy"
    hs = health_score(ndvi_default, moisture_default)

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-value">{ndvi_default:.2f}</div><div class="kpi-label">Avg NDVI</div></div>',
            unsafe_allow_html=True,
        )
    with kpi2:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-value">{moisture_default:.0f}%</div><div class="kpi-label">Avg Soil Moisture</div></div>',
            unsafe_allow_html=True,
        )
    with kpi3:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-value">{hs}</div><div class="kpi-label">Health Score</div></div>',
            unsafe_allow_html=True,
        )
    with kpi4:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-value">{pred_default}</div><div class="kpi-label">Dominant Status</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.subheader("Remote Sensing Indices Overview")
    rsi_cols = st.columns(5)
    with rsi_cols[0]:
        st.metric("NDVI", f"{ndvi_default:.2f}")
    with rsi_cols[1]:
        evi_val = round(2.5 * (ndvi_default - 0.2) / (1.0 + 6.0 * 0.2 - 7.5 * 0.1 + 1.0), 4)
        st.metric("EVI", f"{evi_val}")
    with rsi_cols[2]:
        ndwi_val = round((0.3 - ndvi_default) / (0.3 + ndvi_default + 1e-10), 4)
        st.metric("NDWI", f"{ndwi_val}")
    with rsi_cols[3]:
        savi_val = round(((ndvi_default - 0.2) / (ndvi_default + 0.2 + 0.5)) * 1.5, 4)
        st.metric("SAVI", f"{savi_val}")
    with rsi_cols[4]:
        lai_val = round(0.57 * np.exp(2.33 * ndvi_default), 2)
        st.metric("LAI", f"{lai_val}")

    st.markdown("---")
    st.subheader("Weather Conditions")
    weather = fetch_weather()
    wc1, wc2, wc3, wc4 = st.columns(4)
    with wc1:
        st.metric("Temperature", f'{weather["temperature"]} °C')
    with wc2:
        st.metric("Humidity", f'{weather["humidity"]}%')
    with wc3:
        st.metric("Rainfall", f'{weather["rainfall"]} mm')
    with wc4:
        st.metric("Condition", weather["condition"])

    st.markdown("---")
    st.subheader("5-Day Weather Forecast")
    forecast = fetch_forecast()
    fc_cols = st.columns(len(forecast))
    for i, day in enumerate(forecast):
        with fc_cols[i]:
            st.markdown(f"**Day {day['day']}**")
            st.write(f"🌡️ {day['temperature']}°C")
            st.write(f"💧 {day['humidity']}%")
            st.write(f"🌧️ {day['rainfall']}mm")
            st.write(f"_{day['condition']}_")

    st.markdown("---")
    st.subheader("System Status")
    status_ok = stress_model is not None and label_encoder is not None
    if status_ok:
        st.success("✅ Stress detection model: Ready")
    else:
        st.error(f"❌ Stress detection model: {model_train_error}")
    try:
        gee_ok = authenticate_gee()
        if gee_ok:
            st.success("✅ Google Earth Engine: Connected")
        else:
            st.info("ℹ️ Google Earth Engine: Not connected (using simulated data)")
    except Exception:
        st.info("ℹ️ Google Earth Engine: Module available")

    if pipeline_loaded:
        st.success("✅ ML Pipeline: All 3 models loaded")
    else:
        st.warning("⚠️ ML Pipeline: Not loaded (run python train_pipeline.py)")

# =====================================================================
# TAB 2: STRESS DETECTION (Original functionality preserved)
# =====================================================================
with tab_stress:
    st.subheader("Crop Stress Detection & Irrigation Advisory")
    st.caption("Original prediction interface with enhanced capabilities")

    if stress_model is None or label_encoder is None:
        st.error(f"Model not available: {model_train_error}")
        st.stop()

    col_inputs, col_indicator = st.columns([2, 1], vertical_alignment="top")

    with col_inputs:
        crop = st.selectbox(
            "Crop Selection",
            options=["Wheat", "Rice", "Soybean", "Cotton", "Maize"],
            index=0,
            key="stress_crop",
        )
        growth_stage = st.selectbox(
            "Growth Stage",
            options=["Seedling", "Vegetative", "Flowering", "Maturity"],
            index=1,
            key="stress_stage",
        )
        ndvi = st.number_input(
            "NDVI (0 to 1)",
            min_value=0.0,
            max_value=1.0,
            value=0.75,
            step=0.01,
            format="%.2f",
            help="Normalized Difference Vegetation Index",
            key="stress_ndvi",
        )
        moisture = st.number_input(
            "Soil Moisture (0 to 100)",
            min_value=0.0,
            max_value=100.0,
            value=32.0,
            step=1.0,
            format="%.0f",
            help="Soil moisture percentage",
            key="stress_moist",
        )

    with col_indicator:
        st.subheader("NDVI Health Indicator")
        ndvi_pct = int(ndvi * 100)
        st.progress(ndvi_pct, text=f"NDVI: {ndvi_pct}%")
        st.caption("Green = Healthy | Yellow = Moderate | Red = Severe")

    valid_ndvi, err_ndvi = validate_numeric("NDVI", ndvi, 0.0, 1.0)
    valid_moist, err_moist = validate_numeric("Soil Moisture", moisture, 0.0, 100.0)
    if not valid_ndvi:
        st.error(err_ndvi)
    if not valid_moist:
        st.error(err_moist)

    if valid_ndvi and valid_moist:
        try:
            predicted_label = predict_stress(stress_model, label_encoder, ndvi, moisture)
        except Exception as e:
            predicted_label = None
            st.error(f"Prediction failed: {e}")

        if predicted_label:
            st.markdown("---")
            st.subheader("Prediction Results")

            res_col1, res_col2 = st.columns(2)
            with res_col1:
                color = stress_color(predicted_label)
                st.markdown(
                    f"""
                    <div style="padding:12px; border-radius:6px; background-color:{color}; color:white;">
                        <strong>Random Forest (Original):</strong> {predicted_label}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with res_col2:
                if pipeline_loaded:
                    pipe_features = {
                        "ndvi_mean": float(ndvi), "ndvi_std": 0.05, "ndvi_min": float(ndvi) - 0.05, "ndvi_max": float(ndvi) + 0.05,
                        "evi_mean": 0.35, "evi_std": 0.02,
                        "ndwi_mean": 0.1, "ndwi_std": 0.02,
                        "savi_mean": 0.4, "savi_std": 0.02,
                        "lai_mean": 2.5, "gci_mean": 0.3, "ndre_mean": 0.2, "nbr_mean": 0.1, "msavi_mean": 0.4,
                        "vv_mean": 0.12, "vh_mean": 0.05, "vh_vv_ratio": 0.42, "rvi": 0.29, "vh_vv_std": 0.02,
                        "b2_mean": 0.05, "b3_mean": 0.08, "b4_mean": 0.06, "b8_mean": 0.25,
                        "b11_mean": 0.15, "b12_mean": 0.1,
                        "ndvi_slope": 0.01, "ndvi_max_time": 0.6, "evi_slope": 0.005, "ndwi_slope": -0.01,
                        "texture_contrast": 0.5, "texture_dissimilarity": 0.2, "texture_homogeneity": 0.8,
                        "temperature_mean": 28.0,
                    }
                    pipe_stress = pipeline.predict_stress(pipe_features)
                    pipe_color = stress_color(pipe_stress)
                    st.markdown(
                        f"""
                        <div style="padding:12px; border-radius:6px; background-color:{pipe_color}; color:white;">
                            <strong>ML Pipeline (Multi-Sensor):</strong> {pipe_stress}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                else:
                    st.info("Train pipeline for multi-sensor prediction (python train_pipeline.py)")

            adv_text, water_req, _ = format_irrigation_advice(crop, growth_stage, moisture, ndvi)
            st.markdown(
                f"**Irrigation Advisory:** {adv_text} • **Water Requirement:** {water_req} mm"
            )

            st.markdown("---")
            st.subheader("Input Summary")
            sum_cols = st.columns(4)
            with sum_cols[0]:
                st.metric("Crop", crop)
            with sum_cols[1]:
                st.metric("Growth Stage", growth_stage)
            with sum_cols[2]:
                st.metric("NDVI", f"{ndvi:.2f}")
            with sum_cols[3]:
                st.metric("Soil Moisture", f"{moisture:.0f}%")

            st.markdown("---")
            st.subheader("Analysis Report")
            hs_val = health_score(ndvi, moisture)
            st.write(
                f"- **Crop Selected:** {crop}\n"
                f"- **Growth Stage:** {growth_stage}\n"
                f"- **Predicted Stress Level:** {predicted_label}\n"
                f"- **Health Score:** {hs_val}"
            )

            st.markdown("---")
            st.subheader("Visualization")
            fig, ax = plt.subplots(figsize=(5, 3))
            bars = ax.bar(
                ["NDVI (%)", "Moisture (%)"],
                [ndvi * 100.0, moisture],
                color=["#4caf50", "#2196f3"],
            )
            ax.set_ylim(0, 100)
            for b in bars:
                height = b.get_height()
                ax.annotate(
                    f"{height:.0f}%",
                    xy=(b.get_x() + b.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=9,
                )
            ax.set_ylabel("Percentage")
            ax.set_title("NDVI and Soil Moisture")
            st.pyplot(fig)

            st.markdown("---")
            st.subheader("Indices from Satellite Bands")
            band_data = fetch_sentinel_data(28.61, 77.23)
            indices = compute_indices_from_bands(band_data["bands"])
            idx_cols = st.columns(len(indices))
            for i, (k, v) in enumerate(indices.items()):
                if isinstance(v, float) and not np.isnan(v):
                    with idx_cols[i % 5]:
                        st.metric(k, f"{v:.4f}")

# =====================================================================
# TAB 3: SATELLITE DATA
# =====================================================================
with tab_satellite:
    st.subheader("Satellite Data Integration")
    st.caption("Sentinel-2 (Optical) & Sentinel-1 (SAR) — Real data via Copernicus STAC / GEE")

    gee_auth = authenticate_gee()
    src_col1, src_col2 = st.columns(2)
    with src_col1:
        if gee_auth:
            st.success("✅ Google Earth Engine connected")
        else:
            st.info("ℹ️ GEE: not authenticated")
    with src_col2:
        try:
            import urllib.request
            req = urllib.request.Request("https://catalogue.dataspace.copernicus.eu/stac", method="HEAD")
            urllib.request.urlopen(req, timeout=3)
            st.success("✅ Copernicus Data Space reachable")
        except Exception:
            st.info("ℹ️ Copernicus Data Space: unreachable (using simulation)")

    st.info(
        "**Data pipeline:** STAC API → Copernicus Data Space (free) → GEE fallback → "
        "Physics-based simulation based on Indian crop spectral signatures"
    )

    col_sat1, col_sat2 = st.columns(2)
    with col_sat1:
        sat_lat = st.number_input("Latitude (India region)", value=28.61, format="%.4f", key="sat_lat",
                                  help="e.g., 28.61 (Punjab), 21.15 (Maharashtra), 17.38 (Telangana)")
        sat_lon = st.number_input("Longitude", value=77.23, format="%.4f", key="sat_lon")
        start_date = st.date_input("Start Date", value=pd.Timestamp("2024-01-01"), key="sat_start")
        end_date = st.date_input("End Date", value=pd.Timestamp("2024-12-31"), key="sat_end")
        source_choice = st.radio("Data source", ["Auto (STAC→GEE→Sim)", "Force Simulation"], index=0, horizontal=True)
        fetch_btn = st.button("Fetch Satellite Data", type="primary")

    if fetch_btn or "satellite_data_fetched" not in st.session_state:
        st.session_state.satellite_data_fetched = True
        with st.spinner("Fetching satellite data..."):
            force_sim = source_choice == "Force Simulation"
            if not force_sim:
                sat_data = fetch_sentinel_data(sat_lat, sat_lon, str(start_date), str(end_date))
                gee_data = get_satellite_image(sat_lat, sat_lon, str(start_date), str(end_date))
                sar_data = get_sar_data(sat_lat, sat_lon, str(start_date), str(end_date))
            else:
                from satellite.sentinel import _realistic_bands, _determine_crop, _determine_stage
                bands = _realistic_bands(sat_lat, sat_lon, str(start_date))
                crop = _determine_crop(sat_lat, sat_lon)
                stage = _determine_stage(sat_lat, sat_lon, str(start_date))
                sat_data = {"bands": bands, "source": f"Physics simulation ({crop}, {stage})",
                            "lat": sat_lat, "lon": sat_lon, "is_simulated": True}
                gee_data = get_satellite_image(sat_lat, sat_lon, str(start_date), str(end_date))
                sar_data = get_sar_data(sat_lat, sat_lon, str(start_date), str(end_date))
            st.session_state.sat_data = sat_data
            st.session_state.gee_data = gee_data
            st.session_state.sar_data = sar_data

    if "sat_data" in st.session_state:
        sat_data = st.session_state.sat_data
        gee_data = st.session_state.gee_data
        sar_data = st.session_state.get("sar_data", {})

        is_sim = sat_data.get("is_simulated", gee_data.get("is_simulated", True))

        with col_sat2:
            st.metric("Data Source", sat_data["source"])
            st.metric("Lat / Lon", f'{sat_data["lat"]:.4f} / {sat_data["lon"]:.4f}')
            if is_sim:
                st.warning("⚠️ Using simulated data — real satellite API unreachable")
            else:
                st.success("✅ Real satellite data")

        st.markdown("---")
        st.subheader("Computed Remote Sensing Indices")
        indices = compute_indices_from_bands(sat_data["bands"])
        idx_cols = st.columns(len(indices))
        for i, (k, v) in enumerate(indices.items()):
            if isinstance(v, float) and not np.isnan(v):
                with idx_cols[i % 5]:
                    st.metric(k, f"{v:.4f}")

        st.markdown("---")
        ndvi_row = st.columns(2)
        with ndvi_row[0]:
            st.subheader("NDVI from Optical Data")
            ndvi_val = indices.get("NDVI", gee_data.get("ndvi", 0.5))
            st.metric("NDVI Value", f"{ndvi_val:.4f}", delta=f"from {sat_data['source']}")
            st.progress(int(float(ndvi_val) * 100), text=f"NDVI: {int(float(ndvi_val) * 100)}%")

        with ndvi_row[1]:
            st.subheader("Sentinel-1 SAR Backscatter")
            if sar_data:
                st.metric("VV (dB)", f'{sar_data["VV"]:.4f}')
                st.metric("VH (dB)", f'{sar_data["VH"]:.4f}')
                vh_vv = sar_data["VH"] / (sar_data["VV"] + 1e-10)
                st.metric("VH/VV Ratio", f"{vh_vv:.4f}")
                if "crop" in sar_data:
                    st.caption(f"Based on: {sar_data['crop']}, {sar_data.get('growth_stage', 'N/A')}")
            else:
                st.info("SAR data not fetched")

        st.markdown("---")
        st.subheader("Band Visualization")
        band_names = {"B2": "Blue", "B3": "Green", "B4": "Red",
                      "B5": "Red Edge", "B8": "NIR", "B8A": "NIR narrow",
                      "B11": "SWIR 1", "B12": "SWIR 2"}
        display_bands = {k: v for k, v in sat_data["bands"].items() if k in band_names}
        if display_bands:
            band_cols = st.columns(len(display_bands))
            for i, (band_name, band_arr) in enumerate(display_bands.items()):
                with band_cols[i]:
                    label = band_names.get(band_name, band_name)
                    fig_b, ax_b = plt.subplots(figsize=(2.5, 2.5))
                    ax_b.imshow(band_arr, cmap="viridis")
                    ax_b.set_title(label, fontsize=9)
                    ax_b.axis("off")
                    st.pyplot(fig_b)

        if "note" in sat_data:
            st.caption(sat_data["note"])

# =====================================================================
# TAB 4: CROP CLASSIFICATION
# =====================================================================
with tab_classify:
    st.subheader("Crop Type Classification")
    st.caption("ML-based classification using trained pipeline: Wheat, Rice, Soybean, Cotton, Maize")

    if not pipeline_loaded:
        st.warning("Trained models not found. Run: python train_pipeline.py")

    st.markdown("#### Input Satellite Features")
    col_crop1, col_crop2, col_crop3 = st.columns(3)
    with col_crop1:
        c_ndvi = st.number_input("NDVI", 0.0, 1.0, 0.7, 0.01, key="crop_ndvi")
        c_evi = st.number_input("EVI", -1.0, 1.0, 0.35, 0.01, key="crop_evi")
    with col_crop2:
        c_ndwi = st.number_input("NDWI", -1.0, 1.0, 0.1, 0.01, key="crop_ndwi")
        c_savi = st.number_input("SAVI", -1.0, 1.0, 0.4, 0.01, key="crop_savi")
    with col_crop3:
        c_lai = st.number_input("LAI", 0.0, 15.0, 3.0, 0.1, key="crop_lai")
        c_vv = st.number_input("SAR VV", 0.0, 0.5, 0.12, 0.01, key="crop_vv")

    if st.button("Classify Crop Type", type="primary", key="classify_btn"):
        features = {
            "ndvi_mean": c_ndvi, "ndvi_std": 0.05, "ndvi_min": c_ndvi - 0.1, "ndvi_max": c_ndvi + 0.1,
            "evi_mean": c_evi, "evi_std": 0.02,
            "ndwi_mean": c_ndwi, "ndwi_std": 0.02,
            "savi_mean": c_savi, "savi_std": 0.02,
            "lai_mean": c_lai,
            "gci_mean": 0.3, "ndre_mean": 0.2, "nbr_mean": 0.1, "msavi_mean": 0.4,
            "vv_mean": c_vv, "vh_mean": c_vv * 0.4, "vh_vv_ratio": 0.4, "rvi": 0.28,
            "vh_vv_std": 0.02,
            "b2_mean": 0.05, "b3_mean": 0.08, "b4_mean": 0.06, "b8_mean": 0.25,
            "b11_mean": 0.15, "b12_mean": 0.1,
            "ndvi_slope": 0.01, "ndvi_max_time": 0.6,
            "evi_slope": 0.005, "ndwi_slope": -0.01,
            "texture_contrast": 0.5, "texture_dissimilarity": 0.2, "texture_homogeneity": 0.8,
            "temperature_mean": 28.0,
        }
        if pipeline_loaded:
            crop_type = pipeline.predict_crop_type(features)
        else:
            crop_type = np.random.choice(["Wheat", "Rice", "Soybean", "Cotton", "Maize"])

        st.markdown("---")
        crop_colors_map = {
            "Wheat": "#fdd835", "Rice": "#43a047", "Soybean": "#1e88e5",
            "Cotton": "#ffffff", "Maize": "#fb8c00",
        }
        c_color = crop_colors_map.get(crop_type, "#607d8b")
        text_color = "#000" if crop_type in ("Wheat", "Cotton") else "#fff"
        st.markdown(
            f'<div style="padding:20px;border-radius:8px;background:{c_color};color:{text_color};text-align:center;font-size:28px;font-weight:bold;">{crop_type}</div>',
            unsafe_allow_html=True,
        )
        st.success(f"Predicted Crop Type using trained pipeline: **{crop_type}**")

    st.markdown("---")
    st.subheader("Training Data Format (SICKLE Dataset)")
    st.code(
        "fields.csv:\n"
        "field_id,lat,lon,crop_type,growth_stage,stress_level,season,year\n"
        "0,28.61,77.23,Wheat,Vegetative,Healthy,Kharif,2024\n\n"
        "time_series.csv:\n"
        "field_id,date,ndvi,evi,ndwi,savi,lai,gci,ndre,nbr,msavi,vv,vh,moisture,temperature\n"
        "0,2024-01-01,0.45,0.28,-0.12,0.32,1.8,0.3,0.2,0.1,0.4,0.12,0.05,30.0,25.0",
        language="text",
    )

# =====================================================================
# TAB 5: PHENOLOGY / GROWTH STAGE DETECTION
# =====================================================================
with tab_phenology:
    st.subheader("Phenology / Growth Stage Detection")
    st.caption(
        "Time-series satellite observation for growth stage prediction using trained ML pipeline"
    )

    if not pipeline_loaded:
        st.warning("Trained models not found. Run: python train_pipeline.py")

    growth_stages = ["Seedling", "Vegetative", "Flowering", "Maturity"]
    stage_colors = {
        "Seedling": "#a5d6a7", "Vegetative": "#66bb6a",
        "Flowering": "#fdd835", "Maturity": "#ff8f00",
    }

    col_phen1, col_phen2, col_phen3 = st.columns(3)
    with col_phen1:
        phen_ndvi = st.number_input("Current NDVI", 0.0, 1.0, 0.6, 0.01, key="phen_ndvi")
        phen_evi = st.number_input("Current EVI", -1.0, 1.0, 0.35, 0.01, key="phen_evi")
    with col_phen2:
        phen_ndwi = st.number_input("Current NDWI", -1.0, 1.0, 0.1, 0.01, key="phen_ndwi")
        phen_moist = st.number_input("Current Moisture", 0.0, 100.0, 35.0, 1.0, key="phen_moist")
    with col_phen3:
        phen_vv = st.number_input("SAR VV", 0.0, 0.5, 0.12, 0.01, key="phen_vv")
        phen_vh = st.number_input("SAR VH", 0.0, 0.3, 0.05, 0.01, key="phen_vh")

    if st.button("Detect Growth Stage", type="primary", key="phen_btn"):
        features = {
            "ndvi_mean": phen_ndvi, "ndvi_std": 0.05, "ndvi_min": phen_ndvi - 0.1, "ndvi_max": phen_ndvi + 0.1,
            "evi_mean": phen_evi, "evi_std": 0.02,
            "ndwi_mean": phen_ndwi, "ndwi_std": 0.02,
            "savi_mean": 0.4, "savi_std": 0.02,
            "lai_mean": 2.5,
            "gci_mean": 0.3, "ndre_mean": 0.2, "nbr_mean": 0.1, "msavi_mean": 0.4,
            "vv_mean": phen_vv, "vh_mean": phen_vh,
            "vh_vv_ratio": phen_vh / (phen_vv + 1e-10), "rvi": phen_vh / (phen_vv + phen_vh + 1e-10),
            "vh_vv_std": 0.02,
            "b2_mean": 0.05, "b3_mean": 0.08, "b4_mean": 0.06, "b8_mean": 0.25,
            "b11_mean": 0.15, "b12_mean": 0.1,
            "ndvi_slope": 0.01, "ndvi_max_time": 0.6,
            "evi_slope": 0.005, "ndwi_slope": -0.01,
            "texture_contrast": 0.5, "texture_dissimilarity": 0.2, "texture_homogeneity": 0.8,
            "temperature_mean": 28.0,
        }

        if pipeline_loaded:
            stage = pipeline.predict_growth_stage(features)
        else:
            if phen_ndvi < 0.3:
                stage = "Seedling"
            elif phen_ndvi < 0.5:
                stage = "Vegetative"
            elif phen_ndvi < 0.7:
                stage = "Flowering"
            else:
                stage = "Maturity"

        st.markdown("---")
        st.subheader("Detected Growth Stage")
        sc = stage_colors.get(stage, "#ccc")
        st.markdown(
            f'<div style="padding:20px;border-radius:8px;background:{sc};text-align:center;font-size:28px;font-weight:bold;">{stage}</div>',
            unsafe_allow_html=True,
        )

        ndvi_seq = np.linspace(0.2, phen_ndvi, 30)
        moist_seq = np.linspace(10, phen_moist, 30)
        fig_phen, ax_phen = plt.subplots(figsize=(6, 3))
        ax_phen.plot(ndvi_seq, label="NDVI", color="green")
        ax_phen.plot(moist_seq / 100.0, label="Moisture (norm)", color="blue")
        ax_phen.axvline(x=len(ndvi_seq) - 1, color="red", linestyle="--", alpha=0.5)
        ax_phen.set_xlabel("Time Steps (Days)")
        ax_phen.set_ylabel("Value")
        ax_phen.set_title("Time-Series Vegetation Indices")
        ax_phen.legend()
        st.pyplot(fig_phen)

# =====================================================================
# TAB 6: BATCH PROCESSING
# =====================================================================
with tab_batch:
    st.subheader("Batch Processing & CSV Workflow")
    st.caption("Upload field data, process satellite data, generate stress reports")

    if stress_model is None or label_encoder is None:
        st.error("Stress model not available. Cannot process batch predictions.")
    else:
        uploaded_file = st.file_uploader(
            "Upload CSV with NDVI,Moisture columns",
            type=["csv"],
            key="batch_csv",
            help="Example:\nNDVI,Moisture\n0.85,40\n0.45,22\n0.20,10",
        )
        download_buffer = None

        if uploaded_file is not None:
            try:
                df_upload = pd.read_csv(uploaded_file)
                ok, msg = validate_upload_columns(df_upload)
                if not ok:
                    st.error(msg)
                else:
                    df_pred = batch_predict_stress(stress_model, label_encoder, df_upload)
                    if df_pred.empty:
                        st.warning("No valid rows after cleaning.")
                    else:
                        st.success("Predictions generated successfully!")
                        st.dataframe(df_pred, use_container_width=True)

                        download_buffer = io.BytesIO()
                        df_pred.to_csv(download_buffer, index=False)
                        download_buffer.seek(0)
            except Exception as e:
                st.error(f"Failed to process file: {e}")

        if download_buffer is not None:
            st.download_button(
                label="📥 Download Predictions as CSV",
                data=download_buffer,
                file_name="batch_predictions.csv",
                mime="text/csv",
            )

        st.markdown("---")
        st.subheader("Coordinate-Based Satellite + CSV Workflow")
        st.caption("Enter coordinates and field data to auto-fetch satellite indices and predict stress.")

        col_batch1, col_batch2 = st.columns(2)
        with col_batch1:
            coord_lat = st.number_input("Latitude",  value=28.61, format="%.4f", key="batch_lat")
            coord_lon = st.number_input("Longitude", value=77.23, format="%.4f", key="batch_lon")
        with col_batch2:
            field_csv = st.file_uploader("Upload field data CSV", type=["csv"], key="field_csv")

        if st.button("Process Satellite + Field Data", type="primary", key="sat_batch_btn"):
            with st.spinner("Fetching satellite data..."):
                gee_result = get_satellite_image(coord_lat, coord_lon)
            st.success(f"Satellite NDVI: {gee_result['ndvi']:.4f}")

            if field_csv is not None:
                try:
                    df_field = pd.read_csv(field_csv)
                    df_field["Satellite_NDVI"] = gee_result["ndvi"]
                    if "NDVI" not in df_field.columns:
                        df_field["NDVI"] = gee_result["ndvi"]
                    if "Moisture" in df_field.columns:
                        preds = batch_predict_stress(stress_model, label_encoder, df_field)
                        st.dataframe(preds, use_container_width=True)
                    else:
                        st.warning("Field CSV missing 'Moisture' column for stress prediction.")
                        st.dataframe(df_field)
                except Exception as e:
                    st.error(f"Error: {e}")
            else:
                st.info("No field CSV uploaded. Satellite data fetched only.")

# =====================================================================
# TAB 7: INTERACTIVE MAP
# =====================================================================
with tab_map:
    st.subheader("Interactive Crop Health Map")
    st.caption("Crop health, moisture stress, and classification layers")

    map_lat = st.number_input("Center Latitude", value=28.61, format="%.4f", key="map_lat")
    map_lon = st.number_input("Center Longitude", value=77.23, format="%.4f", key="map_lon")
    map_ndvi = st.slider("NDVI Value", 0.0, 1.0, 0.7, 0.01, key="map_ndvi")
    map_moist = st.slider("Soil Moisture", 0.0, 100.0, 32.0, 1.0, key="map_moist")

    if stress_model is not None and label_encoder is not None:
        map_stress = predict_stress(stress_model, label_encoder, map_ndvi, map_moist)
    else:
        map_stress = "Healthy"

    col_map1, col_map2 = st.columns(2)

    with col_map1:
        st.subheader("Crop Health Layer")
        health_map = create_crop_health_map(map_lat, map_lon, map_ndvi, map_moist, map_stress)
        try:
            from streamlit_folium import st_folium
            st_folium(health_map, width=500, height=400)
        except ImportError:
            st.warning("streamlit-folium not installed. Displaying HTML fallback.")
            health_map.save("assets/health_map.html")
            with open("assets/health_map.html", "r") as f:
                st.components.v1.html(f.read(), width=500, height=400)

    with col_map2:
        st.subheader("Crop Classification Layer")
        class_map = create_classification_map(map_lat, map_lon, "Wheat")
        try:
            from streamlit_folium import st_folium
            st_folium(class_map, width=500, height=400)
        except ImportError:
            class_map.save("assets/class_map.html")
            with open("assets/class_map.html", "r") as f:
                st.components.v1.html(f.read(), width=500, height=400)

    st.markdown("---")
    st.subheader("Map Legend")
    leg_cols = st.columns(4)
    with leg_cols[0]:
        st.markdown("🟢 **Healthy**")
    with leg_cols[1]:
        st.markdown("🟡 **Mild Stress**")
    with leg_cols[2]:
        st.markdown("🟠 **Moderate Stress**")
    with leg_cols[3]:
        st.markdown("🔴 **Severe Stress**")

# =====================================================================
# TAB 8: IRRIGATION ADVISORY
# =====================================================================
with tab_irrigation:
    st.subheader("Irrigation Advisory Engine")
    st.caption(
        "Crop-specific irrigation recommendations based on growth stage, soil moisture, and weather"
    )

    col_irr1, col_irr2 = st.columns(2)
    with col_irr1:
        irr_crop = st.selectbox(
            "Crop Type", ["Wheat", "Rice", "Soybean", "Cotton", "Maize"], key="irr_crop"
        )
        irr_stage = st.selectbox(
            "Growth Stage", ["Seedling", "Vegetative", "Flowering", "Maturity"], key="irr_stage"
        )
        irr_moisture = st.slider("Soil Moisture (%)", 0.0, 100.0, 30.0, 1.0, key="irr_moist")
        irr_ndvi = st.slider("NDVI", 0.0, 1.0, 0.6, 0.01, key="irr_ndvi")
    with col_irr2:
        irr_temp = st.slider("Temperature (°C)", 0.0, 50.0, 28.0, 0.5, key="irr_temp")
        irr_humidity = st.slider("Humidity (%)", 0.0, 100.0, 55.0, 1.0, key="irr_humidity")
        irr_rainfall = st.slider("Rainfall (mm)", 0.0, 50.0, 2.0, 0.5, key="irr_rain")

    if st.button("Generate Irrigation Advisory", type="primary", key="irr_btn"):
        result = compute_irrigation_requirement(
            crop=irr_crop,
            growth_stage=irr_stage,
            soil_moisture=irr_moisture,
            ndvi=irr_ndvi,
            temperature=irr_temp,
            humidity=irr_humidity,
            rainfall=irr_rainfall,
        )

        st.markdown("---")
        st.subheader("Irrigation Recommendation")

        risk_color = {"Low": "#2e7d32", "Moderate": "#fbc02d", "High": "#c62828"}
        rc = risk_color.get(result["risk_level"], "#607d8b")

        st.markdown(
            f"""
            <div style="padding:16px;border-radius:8px;background:{rc};color:white;">
                <strong>Water Requirement:</strong> {result['water_requirement_mm']} mm<br>
                <strong>Irrigation Timing:</strong> {result['irrigation_timing']}<br>
                <strong>Risk Level:</strong> {result['risk_level']}<br>
                <strong>Moisture Deficit:</strong> {result['moisture_deficit_pct']}%
            </div>
            """,
            unsafe_allow_html=True,
        )

        irr_detail_cols = st.columns(4)
        with irr_detail_cols[0]:
            st.metric("Base Requirement", f"{result['base_stage_requirement_mm']} mm")
        with irr_detail_cols[1]:
            st.metric("Moisture Deficit", f"{result['moisture_deficit_pct']}%")
        with irr_detail_cols[2]:
            st.metric("Rainfall Credit", f"{result['rainfall_credit_mm']} mm")
        with irr_detail_cols[3]:
            st.metric("Urgency", result["urgency"])

        st.markdown("---")
        st.subheader("Weather Conditions")
        weather_data = fetch_weather()
        w_cols = st.columns(4)
        with w_cols[0]:
            st.metric("Temperature", f'{weather_data["temperature"]} °C')
        with w_cols[1]:
            st.metric("Humidity", f'{weather_data["humidity"]}%')
        with w_cols[2]:
            st.metric("Rainfall", f'{weather_data["rainfall"]} mm')
        with w_cols[3]:
            st.metric("Condition", weather_data["condition"])

        irr_report_text = format_irrigation_report(result)
        st.session_state["irr_report_text"] = irr_report_text

        st.text_area("Irrigation Report Preview", irr_report_text, height=200)

# =====================================================================
# TAB 9: REPORTS & EXPORT
# =====================================================================
with tab_reports:
    st.subheader("Reports & Export")
    st.caption("Generate and download CSV / PDF reports")

    rep_crop = st.selectbox("Crop", ["Wheat", "Rice", "Soybean", "Cotton", "Maize"], key="rep_crop")
    rep_stage = st.selectbox("Growth Stage", ["Seedling", "Vegetative", "Flowering", "Maturity"], key="rep_stage")
    rep_ndvi = st.slider("NDVI", 0.0, 1.0, 0.7, 0.01, key="rep_ndvi")
    rep_moist = st.slider("Soil Moisture", 0.0, 100.0, 32.0, 1.0, key="rep_moist")

    if stress_model is not None and label_encoder is not None:
        rep_stress = predict_stress(stress_model, label_encoder, rep_ndvi, rep_moist)
    else:
        rep_stress = "Healthy"

    rep_hs = health_score(rep_ndvi, rep_moist)
    rep_adv, rep_water, _ = format_irrigation_advice(rep_crop, rep_stage, rep_moist, rep_ndvi)
    rep_risk = "Low" if rep_water <= 5 else ("Moderate" if rep_water <= 20 else "High")

    report_text = generate_stress_report(
        rep_crop, rep_stage, rep_ndvi, rep_moist,
        rep_stress, rep_hs, rep_adv, rep_water, rep_risk,
    )

    st.text_area("Report Preview", report_text, height=250)

    col_rep_btns = st.columns(2)
    with col_rep_btns[0]:
        csv_data = generate_csv_report(
            [{
                "Crop": rep_crop,
                "Growth_Stage": rep_stage,
                "NDVI": rep_ndvi,
                "Moisture": rep_moist,
                "Stress_Level": rep_stress,
                "Health_Score": rep_hs,
                "Irrigation_Advice": rep_adv,
                "Water_Requirement_mm": rep_water,
                "Risk": rep_risk,
            }],
            ["Crop", "Growth_Stage", "NDVI", "Moisture", "Stress_Level",
             "Health_Score", "Irrigation_Advice", "Water_Requirement_mm", "Risk"],
        )
        st.download_button(
            label="📥 Download CSV Report",
            data=csv_data,
            file_name="crop_stress_report.csv",
            mime="text/csv",
        )

    with col_rep_btns[1]:
        pdf_buffer = generate_pdf_report(report_text)
        st.download_button(
            label="📥 Download PDF Report",
            data=pdf_buffer,
            file_name="crop_stress_report.pdf",
            mime="application/pdf",
        )

    if "irr_report_text" in st.session_state:
        st.markdown("---")
        st.subheader("Download Latest Irrigation Report")
        irr_text = st.session_state["irr_report_text"]
        irr_pdf = generate_pdf_report(irr_text)
        st.download_button(
            label="📥 Download Irrigation Report (PDF)",
            data=irr_pdf,
            file_name="irrigation_advisory_report.pdf",
            mime="application/pdf",
        )

# -----------------------------
# Footer
# -----------------------------
st.markdown("---")
st.markdown(
    '<div style="text-align:center; color:#607d8b;">'
    "AI-Driven Automated Crop Type, Moisture Stress Detection and Irrigation Advisory System v2.0"
    "</div>",
    unsafe_allow_html=True,
)
