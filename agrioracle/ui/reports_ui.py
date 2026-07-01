import streamlit as st
from utils.crop_doctor import diagnose_crop
from utils.moisture_stress import detect_moisture_stress
from utils.irrigation_advisor import get_irrigation_advice
from utils.yield_predictor import predict_yield
from utils.water_savings import calculate_water_savings
from utils.climate_resilience import calculate_climate_resilience
from utils.risk_score import calculate_farm_risk
from utils.report_generator import generate_pdf_report, generate_csv_report


def render_reports():
    st.markdown("## 📄 Export Reports")
    st.markdown("Generate comprehensive PDF and CSV reports for your crop analysis.")

    with st.expander("🌾 Report Parameters", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            crop_type = st.selectbox("Crop Type", ["Wheat", "Rice", "Soybean", "Cotton", "Maize"],
                                     key="rp_crop")
            growth_stage = st.selectbox("Growth Stage", ["Seedling", "Vegetative", "Flowering", "Maturity"],
                                        key="rp_stage")
            field_id = st.text_input("Field ID / Report Title", "Field-001")
        with col2:
            ndvi = st.slider("NDVI", 0.0, 1.0, 0.45, 0.01, key="rp_ndvi")
            soil_moisture = st.slider("Soil Moisture (%)", 0.0, 60.0, 22.0, 0.5, key="rp_moist")
            temperature = st.slider("Temperature (°C)", 15.0, 45.0, 32.0, 0.5, key="rp_temp")
            rainfall = st.slider("Rainfall (mm)", 0.0, 100.0, 15.0, 1.0, key="rp_rain")

    col1, col2 = st.columns(2)
    with col1:
        gen_pdf = st.button("📕 Generate PDF Report", use_container_width=True, type="primary")
    with col2:
        gen_csv = st.button("📗 Generate CSV Report", use_container_width=True)

    if gen_pdf or gen_csv:
        with st.spinner("Generating comprehensive crop report..."):
            diagnosis = diagnose_crop(ndvi, soil_moisture, temperature, rainfall, crop_type, growth_stage)
            stress = detect_moisture_stress(ndvi, soil_moisture, temperature, rainfall)
            irrigation = get_irrigation_advice(ndvi, soil_moisture, temperature, rainfall, crop_type, growth_stage)
            stress_num = {"Healthy": 0, "Mild Stress": 1, "Moderate Stress": 2, "Severe": 3}.get(stress["stress_level"], 0)
            yield_pred = predict_yield(ndvi, soil_moisture, temperature, rainfall, stress_num)
            water_savings = calculate_water_savings(crop_type, irrigation["recommended_water_mm"])
            resilience = calculate_climate_resilience(ndvi, soil_moisture, rainfall, temperature, crop_type)
            risk = calculate_farm_risk(ndvi, soil_moisture, temperature, rainfall, stress_num)

            if gen_pdf:
                pdf_buffer = generate_pdf_report(diagnosis, stress, irrigation, yield_pred,
                                                 water_savings, resilience, risk)
                st.download_button(
                    label="📥 Download PDF Report",
                    data=pdf_buffer,
                    file_name=f"AgriOracle_Report_{field_id}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )

            if gen_csv:
                csv_data = {
                    "Field_ID": field_id,
                    "Crop_Type": crop_type,
                    "Growth_Stage": growth_stage,
                    "NDVI": ndvi,
                    "Soil_Moisture_%": soil_moisture,
                    "Temperature_C": temperature,
                    "Rainfall_mm": rainfall,
                    "Stress_Level": stress["stress_level"],
                    "Stress_Confidence_%": stress["confidence"],
                    "Composite_Stress_Score": stress["composite_stress_score"],
                    "Recommended_Water_mm": irrigation["recommended_water_mm"],
                    "Irrigation_Window": irrigation["irrigation_window"],
                    "Irrigation_Priority": irrigation["priority"],
                    "Yield_Without_Irrigation": yield_pred["yield_without_irrigation_tons_per_ha"],
                    "Yield_With_Irrigation": yield_pred["yield_with_irrigation_tons_per_ha"],
                    "Yield_Improvement_%": yield_pred["improvement_percentage"],
                    "Yield_Loss_Risk_%": yield_pred["yield_loss_risk_percentage"],
                    "Traditional_Water_mm": water_savings["traditional_irrigation_mm"],
                    "AI_Water_mm": water_savings["ai_recommended_mm"],
                    "Water_Saved_%": water_savings["water_saved_percentage"],
                    "Cost_Saved_per_ha": water_savings["cost_saved_per_ha_usd"],
                    "Energy_Saved_kWh": water_savings["energy_saved_kwh_per_ha"],
                    "Climate_Resilience_Score": resilience["resilience_score"],
                    "Resilience_Risk_Level": resilience["risk_level"],
                    "Farm_Risk_Score": risk["risk_score"],
                    "Farm_Risk_Category": risk["risk_category"],
                }
                csv_buffer = generate_csv_report([csv_data])
                st.download_button(
                    label="📥 Download CSV Report",
                    data=csv_buffer,
                    file_name=f"AgriOracle_Report_{field_id}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            with st.expander("📋 Report Preview"):
                st.json({
                    "Crop_Diagnosis": {
                        "stress_level": diagnosis["stress_level"],
                        "reasons": diagnosis["reasons"],
                        "recommendations": diagnosis["recommendations"],
                    },
                    "Irrigation_Plan": {
                        "water_mm": irrigation["recommended_water_mm"],
                        "window": irrigation["irrigation_window"],
                        "priority": irrigation["priority"],
                    },
                    "Yield_Forecast": yield_pred,
                    "Water_Savings": {
                        "saved_pct": water_savings["water_saved_percentage"],
                        "cost_saved": water_savings["cost_saved_per_ha_usd"],
                    },
                })

    st.markdown("---")
    st.markdown("### 📑 Report Features")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("✅ **PDF Report**")
        st.markdown("- Crop diagnosis with explanations")
        st.markdown("- Stress analysis with confidence")
        st.markdown("- Irrigation advisory plan")
    with col2:
        st.markdown("✅ **Yield Forecast**")
        st.markdown("- With/without irrigation comparison")
        st.markdown("- Improvement percentage")
        st.markdown("- Loss risk assessment")
    with col3:
        st.markdown("✅ **Sustainability Metrics**")
        st.markdown("- Water savings analysis")
        st.markdown("- Climate resilience score")
        st.markdown("- Farm risk assessment")

    st.markdown("---")
    st.markdown(
        "<p style='text-align:center;color:#888;font-size:0.8rem;'>"
        "Reports are generated on-demand with real-time AI analysis.</p>",
        unsafe_allow_html=True,
    )
