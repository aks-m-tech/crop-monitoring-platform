import folium
from folium import plugins
import numpy as np


def create_crop_health_map(
    lat: float = 28.61,
    lon: float = 77.23,
    ndvi: float = 0.7,
    moisture: float = 30.0,
    stress_label: str = "Healthy",
) -> folium.Map:
    m = folium.Map(location=[lat, lon], zoom_start=12, control_scale=True)
    folium.TileLayer("OpenStreetMap").add_to(m)
    folium.TileLayer(
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
        name="Satellite",
    ).add_to(m)

    plugins.Fullscreen().add_to(m)

    stress_colors = {"Healthy": "green", "Mild Stress": "orange", "Moderate Stress": "gold", "Severe Stress": "red"}
    color = stress_colors.get(stress_label, "gray")

    folium.Marker(
        [lat, lon],
        popup=folium.Popup(
            f"<b>Crop Health</b><br>NDVI: {ndvi:.2f}<br>Moisture: {moisture:.0f}%<br>Status: {stress_label}",
            max_width=250,
        ),
        tooltip="Click for details",
        icon=folium.Icon(color=color, icon="leaf", prefix="fa"),
    ).add_to(m)

    plugins.HeatMap(
        np.random.randn(50, 2) * 0.01 + np.array([[lat, lon]]),
        radius=15,
        blur=10,
        name="Heat Map",
    ).add_to(m)

    folium.LayerControl().add_to(m)

    return m


def create_classification_map(lat: float, lon: float, crop_type: str = "Wheat") -> folium.Map:
    m = folium.Map(location=[lat, lon], zoom_start=13)
    crop_colors = {"Wheat": "green", "Rice": "blue", "Maize": "orange", "Soybean": "purple", "Cotton": "white"}
    color = crop_colors.get(crop_type, "gray")
    folium.Marker(
        [lat, lon],
        popup=f"Crop: {crop_type}",
        icon=folium.Icon(color=color, icon="tint", prefix="fa"),
    ).add_to(m)
    return m
