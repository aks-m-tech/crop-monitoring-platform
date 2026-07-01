import numpy as np
from utils.models import CROP_THRESHOLDS


def get_irrigation_advice(ndvi, soil_moisture, temperature, rainfall, crop_type, growth_stage, forecast_rain=0):
    thresholds = CROP_THRESHOLDS.get(crop_type, CROP_THRESHOLDS["Wheat"])
    moisture_deficit = max(0, thresholds["moisture_min"] - soil_moisture)
    ndvi_factor = max(0, (thresholds["ndvi_min"] - ndvi) / thresholds["ndvi_min"]) if ndvi < thresholds["ndvi_min"] else 0
    temp_factor = max(0, (temperature - thresholds["temp_max"]) / 10) if temperature > thresholds["temp_max"] else 0

    base_water = moisture_deficit * 1.5
    ndvi_penalty = ndvi_factor * 20
    temp_penalty = temp_factor * 15
    forecast_deduction = min(forecast_rain * 0.8, base_water * 0.5) if forecast_rain > 5 else 0

    water_requirement = max(0, base_water + ndvi_penalty + temp_penalty - forecast_deduction)
    water_requirement = round(min(water_requirement, 80), 1)

    if water_requirement > 35:
        priority = "Critical"
        urgency = "Within 12 hours"
    elif water_requirement > 20:
        priority = "High"
        urgency = "Within 24 hours"
    elif water_requirement > 10:
        priority = "Moderate"
        urgency = "Within 48 hours"
    else:
        priority = "Low"
        urgency = "Within 72 hours"

    irrigation_window = urgency

    growth_stage_factor = {
        "Seedling": 0.8,
        "Vegetative": 1.2,
        "Flowering": 1.5,
        "Maturity": 0.7,
    }.get(growth_stage, 1.0)

    adjusted_water = round(water_requirement * growth_stage_factor, 1)

    return {
        "recommended_water_mm": adjusted_water,
        "base_water_requirement_mm": water_requirement,
        "irrigation_window": irrigation_window,
        "priority": priority,
        "moisture_deficit_mm": round(moisture_deficit, 1),
        "growth_stage_factor": growth_stage_factor,
        "forecast_rain_deduction_mm": round(forecast_deduction, 1),
    }
