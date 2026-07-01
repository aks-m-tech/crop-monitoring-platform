import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.crop_doctor import diagnose_crop
from utils.moisture_stress import detect_moisture_stress
from utils.irrigation_advisor import get_irrigation_advice
from utils.yield_predictor import predict_yield
from utils.water_savings import calculate_water_savings
from utils.climate_resilience import calculate_climate_resilience
from utils.risk_score import calculate_farm_risk
from ui.dashboard import (render_risk_gauge, render_gauge, render_radar_chart,
                          render_comparison_bar, render_yield_forecast_chart)


def render_analytics():
    st.markdown("## 📊 Comprehensive Crop Analytics")
    st.markdown("Multi-dimensional analysis combining all AgriOracle AI modules.")

    with st.expander("🌾 Set Crop Parameters", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            crop_type = st.selectbox("Crop Type", ["Wheat", "Rice", "Soybean", "Cotton", "Maize"],
                                     key="an_crop")
            growth_stage = st.selectbox("Growth Stage", ["Seedling", "Vegetative", "Flowering", "Maturity"],
                                        key="an_stage")
            ndvi = st.slider("NDVI", 0.0, 1.0, 0.4, 0.01, key="an_ndvi")
        with col2:
            soil_moisture = st.slider("Soil Moisture (%)", 0.0, 60.0, 20.0, 0.5, key="an_moist")
            temperature = st.slider("Temperature (°C)", 15.0, 45.0, 32.0, 0.5, key="an_temp")
            rainfall = st.slider("Rainfall (mm)", 0.0, 100.0, 18.0, 1.0, key="an_rain")

    if st.button("📊 Run Full Analysis", use_container_width=True, type="primary"):
        with st.spinner("Running comprehensive AI analysis..."):
            diagnosis = diagnose_crop(ndvi, soil_moisture, temperature, rainfall, crop_type, growth_stage)
            stress = detect_moisture_stress(ndvi, soil_moisture, temperature, rainfall)
            irrigation = get_irrigation_advice(ndvi, soil_moisture, temperature, rainfall, crop_type, growth_stage)
            stress_num = {"Healthy": 0, "Mild Stress": 1, "Moderate Stress": 2, "Severe": 3}.get(stress["stress_level"], 0)
            yield_pred = predict_yield(ndvi, soil_moisture, temperature, rainfall, stress_num)
            water_savings = calculate_water_savings(crop_type, irrigation["recommended_water_mm"])
            resilience = calculate_climate_resilience(ndvi, soil_moisture, rainfall, temperature, crop_type)
            risk = calculate_farm_risk(ndvi, soil_moisture, temperature, rainfall, stress_num)

            st.markdown("---")

            k1, k2, k3, k4 = st.columns(4)
            with k1:
                st.markdown(
                    f"""<div class="kpi-card" style="text-align:center;">
                    <h4>Stress Level</h4>
                    <h2 style="color:{'#d32f2f' if diagnosis['stress_level']=='Severe' else '#f57c00' if diagnosis['stress_level']=='Moderate' else '#4caf50'};">{diagnosis['stress_level']}</h2>
                    </div>""", unsafe_allow_html=True)
            with k2:
                st.markdown(
                    f"""<div class="kpi-card" style="text-align:center;">
                    <h4>Yield Forecast</h4>
                    <h2 style="color:#2e7d32;">{yield_pred['yield_with_irrigation_tons_per_ha']}</h2>
                    <p style="color:#666;">tons/ha</p>
                    </div>""", unsafe_allow_html=True)
            with k3:
                st.markdown(
                    f"""<div class="kpi-card" style="text-align:center;">
                    <h4>Water Needed</h4>
                    <h2 style="color:#2196f3;">{irrigation['recommended_water_mm']}</h2>
                    <p style="color:#666;">mm</p>
                    </div>""", unsafe_allow_html=True)
            with k4:
                st.markdown(
                    f"""<div class="kpi-card" style="text-align:center;">
                    <h4>Resilience</h4>
                    <h2 style="color:{'#4caf50' if resilience['resilience_score']>=70 else '#f57c00' if resilience['resilience_score']>=40 else '#d32f2f'};">{resilience['resilience_score']}</h2>
                    <p style="color:#666;">/100</p>
                    </div>""", unsafe_allow_html=True)

            st.markdown("### 🎯 Risk Assessment & Climate Resilience")
            c1, c2 = st.columns(2)
            with c1:
                st.plotly_chart(render_risk_gauge(risk["risk_score"]), use_container_width=True)
            with c2:
                st.plotly_chart(render_radar_chart(
                    resilience["component_scores"],
                    "Climate Resilience Components"
                ), use_container_width=True)

            st.markdown("### 💧 Irrigation & Water Savings")
            c1, c2 = st.columns(2)
            with c1:
                st.plotly_chart(render_comparison_bar(water_savings["traditional_irrigation_mm"],
                                                      water_savings["ai_recommended_mm"]),
                                use_container_width=True)
            with c2:
                m1, m2 = st.columns(2)
                with m1:
                    st.metric("Water Saved", f"{water_savings['water_saved_percentage']}%",
                              f"{water_savings['water_saved_mm']} mm")
                    st.metric("Cost Saved", f"${water_savings['cost_saved_per_ha_usd']}/ha")
                with m2:
                    st.metric("Energy Saved", f"{water_savings['energy_saved_kwh_per_ha']} kWh/ha")
                    st.metric("CO₂ Saved", f"{water_savings['co2_saved_kg_per_ha']} kg/ha")

            st.markdown("### 📈 Yield Forecast")
            st.plotly_chart(render_yield_forecast_chart(yield_pred["yield_without_irrigation_tons_per_ha"],
                                                        yield_pred["yield_with_irrigation_tons_per_ha"]),
                            use_container_width=True)

            with st.expander("📋 Detailed Analysis Report"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown("**Crop Diagnosis**")
                    st.json(diagnosis)
                with col2:
                    st.markdown("**Stress Analysis**")
                    st.json(stress)
                    st.markdown("**Irrigation Plan**")
                    st.json(irrigation)
                with col3:
                    st.markdown("**Yield & Risk**")
                    st.json(yield_pred)
                    st.markdown("**Resilience**")
                    st.json(resilience)
