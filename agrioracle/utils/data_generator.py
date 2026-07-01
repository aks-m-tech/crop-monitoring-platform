import numpy as np
import pandas as pd
from utils.models import CROP_TYPES, GROWTH_STAGES


def generate_synthetic_field(seed=None):
    if seed is not None:
        np.random.seed(seed)
    crop = np.random.choice(CROP_TYPES)
    stage = np.random.choice(GROWTH_STAGES)
    stage_progress = np.random.uniform(0, 1)
    ndvi = np.clip(np.random.normal(0.6, 0.15), 0.1, 0.9)
    evi = ndvi * np.random.uniform(0.6, 0.8)
    ndwi = np.clip(np.random.normal(0.1, 0.15), -0.3, 0.5)
    savi = ndvi * np.random.uniform(0.65, 0.85)
    soil_moisture = np.clip(np.random.normal(30, 12), 5, 60)
    temperature = np.clip(np.random.normal(28, 6), 15, 45)
    rainfall = np.clip(np.random.normal(40, 20), 0, 100)
    humidity = np.clip(np.random.normal(65, 15), 20, 100)
    return {
        "Field_ID": f"FLD_{np.random.randint(1000, 9999)}",
        "Crop_Type": crop,
        "Growth_Stage": stage,
        "Stage_Progress": round(stage_progress, 2),
        "NDVI": round(ndvi, 3),
        "EVI": round(evi, 3),
        "NDWI": round(ndwi, 3),
        "SAVI": round(savi, 3),
        "Soil_Moisture_%": round(soil_moisture, 1),
        "Temperature_C": round(temperature, 1),
        "Rainfall_mm": round(rainfall, 1),
        "Humidity_%": round(humidity, 1),
    }


def generate_sample_csv(num_fields=50, filepath=None):
    records = [generate_synthetic_field(seed=i) for i in range(num_fields)]
    df = pd.DataFrame(records)
    cols = ["Field_ID", "Crop_Type", "Growth_Stage", "NDVI", "EVI", "NDWI", "SAVI",
            "Soil_Moisture_%", "Temperature_C", "Rainfall_mm", "Humidity_%"]
    df = df[cols]
    if filepath:
        df.to_csv(filepath, index=False)
    return df


def generate_time_series_ndvi(days=180, base_ndvi=0.3, noise=0.05):
    t = np.linspace(0, 2 * np.pi, days)
    trend = base_ndvi + 0.4 * np.sin(t - np.pi / 2)
    trend = np.clip(trend, 0.1, 0.9)
    noise_arr = np.random.normal(0, noise, days)
    return np.clip(trend + noise_arr, 0.1, 0.9)


def generate_weather_forecast(days=7):
    forecast = []
    for d in range(days):
        forecast.append({
            "Day": d + 1,
            "Temp_Max": round(np.random.uniform(28, 38), 1),
            "Temp_Min": round(np.random.uniform(18, 25), 1),
            "Humidity": round(np.random.uniform(40, 85), 1),
            "Rain_Chance_%": round(np.random.uniform(0, 80), 1),
            "Rainfall_mm": round(np.random.exponential(5), 1),
            "Wind_kmh": round(np.random.uniform(5, 25), 1),
        })
    return forecast
