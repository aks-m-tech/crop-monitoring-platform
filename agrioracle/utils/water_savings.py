import numpy as np

TRADITIONAL_IRRIGATION_MM = {
    "Wheat": 120,
    "Rice": 200,
    "Soybean": 100,
    "Cotton": 130,
    "Maize": 110,
}

COST_PER_MM_PER_HA = 2.5
ENERGY_PER_MM_PER_HA = 1.2


def calculate_water_savings(crop_type, ai_recommended_mm):
    traditional_mm = TRADITIONAL_IRRIGATION_MM.get(crop_type, 100)
    water_saved_mm = max(0, traditional_mm - ai_recommended_mm)
    water_saved_pct = round((water_saved_mm / max(1, traditional_mm)) * 100, 1)
    cost_saved = round(water_saved_mm * COST_PER_MM_PER_HA, 2)
    cost_saved_per_ha = round(cost_saved, 2)
    energy_saved_kwh = round(water_saved_mm * ENERGY_PER_MM_PER_HA, 2)
    co2_saved_kg = round(energy_saved_kwh * 0.4, 2)
    return {
        "traditional_irrigation_mm": traditional_mm,
        "ai_recommended_mm": ai_recommended_mm,
        "water_saved_mm": water_saved_mm,
        "water_saved_percentage": water_saved_pct,
        "cost_saved_per_ha_usd": cost_saved_per_ha,
        "energy_saved_kwh_per_ha": energy_saved_kwh,
        "co2_saved_kg_per_ha": co2_saved_kg,
    }
