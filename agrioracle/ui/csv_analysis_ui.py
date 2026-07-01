import streamlit as st
import pandas as pd
import io
from utils.csv_analyzer import analyze_csv
from utils.report_generator import generate_csv_report
from ui.dashboard import render_priority_table


def render_csv_analysis():
    st.markdown("## 📂 Bulk CSV Analysis")
    st.markdown("Upload a CSV file with multiple fields for batch analysis.")

    with st.expander("📋 CSV Format Requirements", expanded=False):
        st.markdown("""
        **Required Columns:**
        - `Field_ID` - Unique field identifier
        - `Crop_Type` - Wheat, Rice, Soybean, Cotton, or Maize
        - `NDVI` - Normalized Difference Vegetation Index (0.0-1.0)
        - `Soil_Moisture_%` - Soil moisture percentage
        - `Temperature_C` - Temperature in Celsius
        - `Rainfall_mm` - Rainfall in millimeters

        **Optional Columns:**
        - `Growth_Stage` - Seedling, Vegetative, Flowering, Maturity
        - `EVI`, `NDWI`, `SAVI` - Additional vegetation indices
        """)

    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"],
                                     help="Upload a CSV file with field data for bulk analysis.")

    if uploaded_file is not None:
        df_preview = pd.read_csv(uploaded_file)
        st.markdown(f"**File Preview:** {len(df_preview)} fields detected")
        st.dataframe(df_preview.head(10), use_container_width=True)

        uploaded_file.seek(0)

        if st.button("🚀 Run Bulk Analysis", use_container_width=True, type="primary"):
            with st.spinner("Analyzing all fields... This may take a moment..."):
                try:
                    result = analyze_csv(uploaded_file)
                    summary_df = result["summary_df"]
                    ranking = result["ranking"]

                    st.markdown("---")
                    st.markdown("### 📊 Analysis Summary")

                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        total = len(summary_df)
                        st.metric("Total Fields", total)
                    with col2:
                        stressed = len(summary_df[summary_df["Stress_Level"].isin(["Severe", "Moderate Stress"])])
                        st.metric("Stressed Fields", stressed, f"{stressed/total*100:.0f}%" if total else "0%")
                    with col3:
                        critical_irr = len(summary_df[summary_df["Irrigation_Priority"] == "Critical"])
                        st.metric("Critical Irrigation", critical_irr)
                    with col4:
                        avg_yield = summary_df["Yield_Without_Irrigation"].mean()
                        st.metric("Avg Yield (no irrig)", f"{avg_yield:.2f} t/ha")

                    st.markdown("### 🏆 Priority Ranking")
                    if ranking:
                        fig = render_priority_table(ranking)
                        if fig:
                            st.plotly_chart(fig, use_container_width=True)

                    st.markdown("### 📋 Complete Analysis Results")
                    display_cols = ["Field_ID", "Crop_Type", "Growth_Stage", "Stress_Level",
                                    "Recommended_Water_mm", "Irrigation_Priority",
                                    "Yield_Without_Irrigation", "Yield_Improvement_%", "Yield_Loss_Risk_%"]
                    display_df = summary_df[[c for c in display_cols if c in summary_df.columns]]
                    st.dataframe(display_df, use_container_width=True, height=400)

                    csv_buffer = generate_csv_report(summary_df.to_dict("records"))
                    st.download_button(
                        label="📥 Download CSV Report",
                        data=csv_buffer,
                        file_name="agrioracle_analysis_report.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )

                    with st.expander("🔍 View Full Data with All Columns"):
                        st.dataframe(summary_df, use_container_width=True)

                except Exception as e:
                    st.error(f"Error analyzing CSV: {str(e)}")
                    st.info("Please ensure your CSV has all required columns and correct data types.")
    else:
        st.info("👆 Upload a CSV file to begin bulk analysis")

        st.markdown("### 📥 Download Sample CSV")
        if st.button("Generate Sample CSV", use_container_width=True):
            from utils.data_generator import generate_sample_csv
            import tempfile
            with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tmp:
                generate_sample_csv(20, tmp.name)
                with open(tmp.name, "rb") as f:
                    st.download_button(
                        label="📥 Download Sample Data",
                        data=f,
                        file_name="sample_fields.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )

    st.markdown("---")
    st.markdown(
        "<p style='text-align:center;color:#888;font-size:0.8rem;'>"
        "Bulk CSV analysis enables rapid assessment of large farming operations.</p>",
        unsafe_allow_html=True,
    )
