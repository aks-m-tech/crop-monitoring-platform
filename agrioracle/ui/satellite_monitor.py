import streamlit as st
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils.satellite_utils import generate_health_map_data, classify_health, compute_ndvi, compute_evi, compute_ndwi, compute_savi


def render_satellite_monitor():
    st.markdown("## 🛰️ Satellite Monitoring Module")
    st.markdown("Simulated satellite-derived vegetation indices and crop health maps.")

    tab1, tab2, tab3 = st.tabs(["🗺️ Health Maps", "📊 Vegetation Indices", "🔍 Band Analysis"])

    with tab1:
        st.markdown("### Crop Health Map (Simulated NDVI)")
        col1, col2 = st.columns([3, 1])
        with col2:
            map_size = st.slider("Map Resolution", 10, 50, 25)
            base_health = st.slider("Base Health", 0.2, 0.9, 0.55, 0.05)

        ndvi_grid = generate_health_map_data(map_size, map_size, base_health)

        fig = go.Figure(data=go.Heatmap(
            z=ndvi_grid,
            colorscale=[
                [0, "#d32f2f"],
                [0.25, "#f57c00"],
                [0.5, "#ffc107"],
                [0.75, "#8bc34a"],
                [1, "#2e7d32"],
            ],
            zmin=0.1,
            zmax=0.9,
            colorbar=dict(title="NDVI", thickness=20),
        ))
        fig.update_layout(
            title="Crop Health (NDVI) Map",
            xaxis_title="Column",
            yaxis_title="Row",
            height=500,
            template="plotly_white",
            yaxis=dict(autorange="reversed"),
        )
        st.plotly_chart(fig, use_container_width=True)

        with col1:
            avg_ndvi = np.mean(ndvi_grid)
            health_pct = np.sum(ndvi_grid >= 0.6) / ndvi_grid.size * 100
            stress_pct = np.sum(ndvi_grid < 0.3) / ndvi_grid.size * 100
            m1, m2, m3 = st.columns(3)
            with m1:
                st.metric("Average NDVI", f"{avg_ndvi:.2f}")
            with m2:
                st.metric("Healthy Area", f"{health_pct:.1f}%")
            with m3:
                st.metric("Stressed Area", f"{stress_pct:.1f}%")

    with tab2:
        st.markdown("### Vegetation Indices Comparison")
        nir = np.random.uniform(0.3, 0.9, 100)
        red = np.random.uniform(0.05, 0.3, 100)
        green = np.random.uniform(0.1, 0.4, 100)
        blue = np.random.uniform(0.02, 0.15, 100)

        ndvi_vals = compute_ndvi(nir, red)
        evi_vals = compute_evi(nir, red, blue)
        ndwi_vals = compute_ndwi(green, nir)
        savi_vals = compute_savi(nir, red)

        fig = make_subplots(rows=2, cols=2,
                            subplot_titles=("NDVI", "EVI", "NDWI", "SAVI"))
        fig.add_trace(go.Histogram(x=ndvi_vals, nbinsx=30, marker_color="#4caf50",
                                   name="NDVI"), row=1, col=1)
        fig.add_trace(go.Histogram(x=evi_vals, nbinsx=30, marker_color="#2196f3",
                                   name="EVI"), row=1, col=2)
        fig.add_trace(go.Histogram(x=ndwi_vals, nbinsx=30, marker_color="#ff9800",
                                   name="NDWI"), row=2, col=1)
        fig.add_trace(go.Histogram(x=savi_vals, nbinsx=30, marker_color="#9c27b0",
                                   name="SAVI"), row=2, col=2)

        fig.update_layout(
            title="Distribution of Vegetation Indices",
            height=500,
            showlegend=False,
            template="plotly_white",
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("### Index Values (First 10 Samples)")
        indices_df = {
            "NIR": nir[:10],
            "Red": red[:10],
            "NDVI": ndvi_vals[:10],
            "EVI": evi_vals[:10],
            "NDWI": ndwi_vals[:10],
            "SAVI": savi_vals[:10],
        }
        st.dataframe(indices_df, use_container_width=True)

    with tab3:
        st.markdown("### Spectral Band Analysis")
        bands = ["Coastal", "Blue", "Green", "Red", "Red Edge 1", "Red Edge 2",
                 "Red Edge 3", "NIR", "SWIR 1", "SWIR 2"]
        band_values = np.random.uniform(0.05, 0.7, 10)
        fig = go.Figure(data=go.Scatter(
            x=bands,
            y=band_values,
            mode="lines+markers",
            line=dict(color="#2e7d32", width=3),
            marker=dict(size=10, color=band_values, colorscale="Greens", showscale=True),
        ))
        fig.update_layout(
            title="Sentinel-2 Spectral Signature",
            xaxis_title="Band",
            yaxis_title="Reflectance",
            height=400,
            template="plotly_white",
            xaxis=dict(tickangle=45),
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        **Satellite Data Sources:**
        - 🛰️ **Sentinel-2**: 10m resolution, 5-day revisit
        - 🛰️ **Landsat 8/9**: 30m resolution, 16-day revisit
        - 🛰️ **MODIS**: 250m-1km resolution, daily revisit
        - 🌐 **Google Earth Engine**: Cloud-based satellite data processing
        """)

    st.markdown("---")
    st.markdown(
        "<p style='text-align:center;color:#888;font-size:0.8rem;'>"
        "Satellite data integration enables large-scale crop monitoring without ground sensors.</p>",
        unsafe_allow_html=True,
    )
