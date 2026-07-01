import streamlit as st
import plotly.graph_objects as go
from utils.irrigation_advisor import get_irrigation_advice
from utils.water_savings import calculate_water_savings
from utils.yield_predictor import predict_yield
from utils.priority_ranking import rank_fields
from ui.dashboard import render_comparison_bar, render_gauge, render_yield_forecast_chart, render_priority_table


def render_irrigation_advisory():
    st.markdown("## 💧 Smart Irrigation Advisory")
    st.markdown("AI-powered precision irrigation recommendations for optimal water management.")

    with st.expander("🌾 Field Parameters", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            crop_type = st.selectbox("Crop Type", ["Wheat", "Rice", "Soybean", "Cotton", "Maize"],
                                     key="irr_crop")
            growth_stage = st.selectbox("Growth Stage", ["Seedling", "Vegetative", "Flowering", "Maturity"],
                                        key="irr_stage")
            ndvi = st.slider("NDVI", 0.0, 1.0, 0.4, 0.01, key="irr_ndvi")
        with col2:
            soil_moisture = st.slider("Soil Moisture (%)", 0.0, 60.0, 18.0, 0.5, key="irr_moist")
            temperature = st.slider("Temperature (°C)", 15.0, 45.0, 34.0, 0.5, key="irr_temp")
            rainfall = st.slider("Rainfall (mm)", 0.0, 100.0, 10.0, 1.0, key="irr_rain")
        forecast_rain = st.slider("Expected Rainfall in Next 48 Hours (mm)", 0, 50, 5, 1)

    col1, col2 = st.columns(2)
    with col1:
        run_btn = st.button("💧 Generate Irrigation Plan", use_container_width=True, type="primary")
    with col2:
        if st.button("🔄 Optimize for Water Saving", use_container_width=True):
            st.session_state.irr_optimized = True

    if run_btn or st.session_state.get("irr_optimized"):
        with st.spinner("Computing optimal irrigation strategy..."):
            irrigation = get_irrigation_advice(ndvi, soil_moisture, temperature, rainfall,
                                               crop_type, growth_stage, forecast_rain)
            water_savings = calculate_water_savings(crop_type, irrigation["recommended_water_mm"])

            priority_colors = {"Critical": "#d32f2f", "High": "#f57c00",
                               "Moderate": "#ffc107", "Low": "#4caf50"}
            pcolor = priority_colors.get(irrigation["priority"], "#888")

            st.markdown("---")
            st.markdown("### 📋 Irrigation Plan")

            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(
                    f"""
                    <div class="kpi-card" style="text-align:center;">
                        <h4>Recommended Water</h4>
                        <h1 style="color:#2196f3; font-size:2.5rem;">{irrigation['recommended_water_mm']}</h1>
                        <p style="color:#666;">mm</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with c2:
                st.markdown(
                    f"""
                    <div class="kpi-card" style="text-align:center;">
                        <h4>Irrigation Window</h4>
                        <h3 style="color:#2e7d32;">{irrigation['irrigation_window']}</h3>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with c3:
                st.markdown(
                    f"""
                    <div class="kpi-card" style="text-align:center; border-left-color: {pcolor};">
                        <h4>Priority</h4>
                        <h2 style="color:{pcolor};">{irrigation['priority']}</h2>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown("### 💰 Water Savings Analysis")
            c1, c2 = st.columns(2)
            with c1:
                st.plotly_chart(
                    render_comparison_bar(water_savings["traditional_irrigation_mm"],
                                          water_savings["ai_recommended_mm"]),
                    use_container_width=True,
                )
            with c2:
                m1, m2, m3 = st.columns(3)
                with m1:
                    st.metric("Water Saved", f"{water_savings['water_saved_percentage']}%",
                              f"{water_savings['water_saved_mm']} mm")
                with m2:
                    st.metric("Cost Saved", f"${water_savings['cost_saved_per_ha_usd']}/ha")
                with m3:
                    st.metric("Energy Saved", f"{water_savings['energy_saved_kwh_per_ha']} kWh/ha")

            st.markdown("### 📊 Yield Impact")
            stress_num_map = {"Healthy": 0, "Mild Stress": 1, "Moderate Stress": 2, "Severe": 3}
            stress_num = 2 if irrigation["priority"] in ["Critical", "High"] else 1
            yield_pred = predict_yield(ndvi, soil_moisture + 10, temperature, rainfall, stress_num)
            st.plotly_chart(
                render_yield_forecast_chart(yield_pred["yield_without_irrigation_tons_per_ha"],
                                            yield_pred["yield_with_irrigation_tons_per_ha"]),
                use_container_width=True,
            )

            with st.expander("📝 Detailed Advisory Report"):
                st.json({
                    "Irrigation": irrigation,
                    "Water_Savings": water_savings,
                    "Yield_Forecast": yield_pred,
                })

    st.markdown("---")
    st.markdown("### 🏆 Multi-Field Priority Ranking")
    st.markdown("Simulate ranking for multiple fields:")

    if st.button("🔄 Generate Sample Fields & Rank", use_container_width=True):
        with st.spinner("Ranking fields by irrigation priority..."):
            from utils.data_generator import generate_synthetic_field
            fields = []
            for i in range(5):
                f = generate_synthetic_field(seed=i)
                from utils.crop_doctor import diagnose_crop
                diag = diagnose_crop(f["NDVI"], f["Soil_Moisture_%"], f["Temperature_C"],
                                     f["Rainfall_mm"], f["Crop_Type"], f["Growth_Stage"])
                fields.append({
                    "Field_ID": f["Field_ID"],
                    "crop_type": f["Crop_Type"],
                    "stress_level": diag["stress_level"],
                    "soil_moisture": f["Soil_Moisture_%"],
                    "growth_stage": f["Growth_Stage"],
                })
            ranking = rank_fields(fields)
            fig = render_priority_table(ranking)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            st.markdown("**Ranking Summary:**")
            for r in ranking:
                st.markdown(f"- **{r['field_id']}** ({r['crop_type']}) → {r['priority']} | Stress: {r['stress_level']} | Moisture: {r['soil_moisture']}%")
