from typing import Tuple
import pandas as pd
import numpy as np


def validate_numeric(
    name: str, value: float, min_val: float, max_val: float
) -> Tuple[bool, str]:
    if value is None or pd.isna(value):
        return False, f"{name} is required."
    if value < min_val or value > max_val:
        return False, f"{name} must be between {min_val} and {max_val}."
    return True, ""


def stress_color(label: str) -> str:
    mapping = {
        "Healthy": "#2e7d32",
        "Mild Stress": "#ffa000",
        "Moderate": "#fbc02d",
        "Moderate Stress": "#e65100",
        "Severe": "#c62828",
        "Severe Stress": "#b71c1c",
    }
    return mapping.get(label, "#607d8b")


def health_score(ndvi: float, moisture: float) -> int:
    return int((ndvi * 100.0 + moisture) / 2.0)


compute_health_score = health_score


def validate_upload_columns(df: pd.DataFrame) -> Tuple[bool, str]:
    required_cols = {"NDVI", "Moisture"}
    missing = required_cols - set(df.columns)
    if missing:
        return False, f"Uploaded CSV is missing columns: {', '.join(sorted(missing))}"
    return True, ""


def format_irrigation_advice(
    crop: str,
    growth_stage: str,
    moisture: float,
    ndvi: float,
    temperature: float = 25.0,
    humidity: float = 60.0,
) -> Tuple[str, float, str]:
    base_water = {
        "Wheat": {"Seedling": 15, "Vegetative": 30, "Flowering": 40, "Maturity": 20},
        "Rice": {"Seedling": 20, "Vegetative": 40, "Flowering": 50, "Maturity": 25},
        "Maize": {"Seedling": 18, "Vegetative": 35, "Flowering": 45, "Maturity": 22},
        "Soybean": {"Seedling": 12, "Vegetative": 28, "Flowering": 35, "Maturity": 18},
        "Cotton": {"Seedling": 10, "Vegetative": 25, "Flowering": 38, "Maturity": 15},
    }
    crop_defaults = {"Wheat": 25, "Rice": 35, "Maize": 30, "Soybean": 25, "Cotton": 22}
    stage_water = base_water.get(crop, {}).get(growth_stage, crop_defaults.get(crop, 25))

    moisture_factor = max(0.0, 1.0 - moisture / 100.0)
    temp_factor = min(1.5, max(0.5, temperature / 25.0))
    humidity_factor = max(0.6, 1.0 - humidity / 200.0)
    ndvi_factor = max(0.3, 1.0 - ndvi)

    water_req = stage_water * moisture_factor * temp_factor * humidity_factor * (0.5 + ndvi_factor)
    water_req = round(max(0.0, water_req), 1)

    if water_req <= 5:
        timing = "No irrigation needed"
        risk = "Low"
    elif water_req <= 20:
        timing = "Irrigate within 48 hours"
        risk = "Moderate"
    else:
        timing = "Urgent irrigation required"
        risk = "High"

    return timing, water_req, risk
