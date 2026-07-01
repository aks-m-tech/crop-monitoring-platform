import streamlit as st
import pandas as pd
from utils.crop_doctor import diagnose_crop, generate_natural_language_report
from utils.crop_classifier import classify_crop
from utils.growth_stage import detect_growth_stage
from utils.moisture_stress import detect_moisture_stress
from ui.dashboard import render_gauge, render_radar_chart


def render_crop_doctor():
    st.markdown("##  AI Crop Doctor")
    st.markdown("Explainable AI-powered crop stress diagnosis with actionable recommendations.")

    with st.expander(" Enter Crop Parameters", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            crop_type = st.selectbox("Crop Type", ["Wheat", "Rice", "Soybean", "Cotton", "Maize"])
            growth_stage = st.selectbox("Growth Stage", ["Seedling", "Vegetative", "Flowering", "Maturity"])
            ndvi = st.slider("NDVI", 0.0, 1.0, 0.45, 0.01)
        with col2:
            soil_moisture = st.slider("Soil Moisture (%)", 0.0, 60.0, 22.0, 0.5)
            temperature = st.slider("Temperature (°C)", 15.0, 45.0, 32.0, 0.5)
        with col3:
            rainfall = st.slider("Rainfall (mm)", 0.0, 100.0, 15.0, 1.0)
            humidity = st.slider("Humidity (%)", 20, 100, 60, 1)

    if st.button(" Run Diagnosis", use_container_width=True, type="primary"):
        with st.spinner("Analyzing crop health with AI models..."):
            diagnosis = diagnose_crop(ndvi, soil_moisture, temperature, rainfall, crop_type, growth_stage)
            stress = detect_moisture_stress(ndvi, soil_moisture, temperature, rainfall)
            detection = detect_growth_stage(ndvi, ndvi * 0.7)

            st.markdown("---")
            st.markdown("###  Diagnosis Results")

            stress_color = {"Healthy": "success-card", "Mild": "kpi-card",
                            "Moderate": "diagnosis-card", "Severe": "alert-card"}
            card_class = stress_color.get(diagnosis["stress_level"], "kpi-card")

            col1, col2 = st.columns([2, 1])
            with col1:
                st.markdown(
                    f"""
                    <div class="{card_class}">
                        <h3>Stress Level: {diagnosis['stress_level']}</h3>
                        <p><strong>Stress Index:</strong> {diagnosis['stress_score']}/100</p>
                        <p><strong>Crop:</strong> {diagnosis['crop_type']} | <strong>Stage:</strong> {diagnosis['growth_stage']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col2:
                st.plotly_chart(
                    render_gauge(diagnosis["stress_score"], "Stress Index"),
                    use_container_width=True,
                )

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("####  Reasons for Stress")
                for r in diagnosis["reasons"]:
                    st.markdown(f"- {r}")

                st.markdown("####  Impact on Crop")
                for imp in diagnosis["impacts"]:
                    st.markdown(f"- {imp}")

            with col2:
                st.markdown("####  Recommended Actions")
                for rec in diagnosis["recommendations"]:
                    st.markdown(f"- {rec}")

                st.markdown("####  Moisture Stress Analysis")
                ms = stress
                st.metric("Stress Level", ms["stress_level"], f"{ms['confidence']}% confidence")
                st.metric("Composite Stress Score", f"{ms['composite_stress_score']}/100")

                st.markdown("####  Factor Contributions")
                contribs = {
                    "NDVI": ms["ndvi_contribution"],
                    "Soil Moisture": ms["moisture_contribution"],
                    "Temperature": ms["temperature_contribution"],
                    "Rainfall": ms["rainfall_contribution"],
                }
                st.plotly_chart(render_radar_chart(contribs, "Stress Factor Analysis"), use_container_width=True)

            with st.expander(" View Full Diagnosis Report"):
                report = generate_natural_language_report(diagnosis)
                st.text(report)

            with st.expander(" Crop Classification Result"):
                crop_class = classify_crop(ndvi, ndvi * 0.7, ndvi * 0.2, ndvi * 0.65)
                st.json(crop_class)

            with st.expander(" Growth Stage Detection"):
                st.json(detection)

    st.markdown("---")
    st.markdown(
        "<p style='text-align:center;color:#888;font-size:0.8rem;'>"
        "AgriOracle AI uses explainable AI to provide transparent, interpretable crop health diagnoses.</p>",
        unsafe_allow_html=True,
    )
