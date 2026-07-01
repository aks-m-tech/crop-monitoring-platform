import numpy as np


def calculate_farm_risk(ndvi, soil_moisture, temperature, rainfall, stress_level_num):
    ndvi_risk = max(0, min(100, (1 - ndvi / 0.9) * 100))
    moisture_risk = max(0, min(100, (1 - soil_moisture / 60) * 100))
    temp_risk = max(0, min(100, max(0, temperature - 25) / 20 * 100))
    rain_risk = max(0, min(100, (1 - rainfall / 100) * 100))
    stress_risk = (stress_level_num / 3) * 100
    risk_score = int(ndvi_risk * 0.2 + moisture_risk * 0.25 + temp_risk * 0.2 + rain_risk * 0.15 + stress_risk * 0.2)
    risk_score = max(0, min(100, risk_score))
    if risk_score <= 30:
        risk_category = "Safe"
        icon = "🟢"
    elif risk_score <= 60:
        risk_category = "Watch"
        icon = "🟡"
    elif risk_score <= 80:
        risk_category = "Warning"
        icon = "🟠"
    else:
        risk_category = "Critical"
        icon = "🔴"
    return {
        "risk_score": risk_score,
        "risk_category": risk_category,
        "icon": icon,
        "component_risks": {
            "NDVI_Risk": round(ndvi_risk, 1),
            "Moisture_Risk": round(moisture_risk, 1),
            "Temperature_Risk": round(temp_risk, 1),
            "Rainfall_Risk": round(rain_risk, 1),
            "Stress_Risk": round(stress_risk, 1),
        },
    }
