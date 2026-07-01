import numpy as np


def calculate_climate_resilience(ndvi, soil_moisture, rainfall, temperature, crop_type="Wheat"):
    ndvi_score = min(100, max(0, ndvi / 0.9 * 100))
    moisture_score = min(100, max(0, soil_moisture / 50 * 100))
    rainfall_score = min(100, max(0, rainfall / 80 * 100))
    temp_optimal = 25
    temp_deviation = abs(temperature - temp_optimal)
    temp_score = min(100, max(0, 100 - temp_deviation * 5))
    resilience_score = int(ndvi_score * 0.3 + moisture_score * 0.25 + rainfall_score * 0.2 + temp_score * 0.25)
    resilience_score = max(0, min(100, resilience_score))
    if resilience_score >= 70:
        risk_level = "Low"
    elif resilience_score >= 40:
        risk_level = "Moderate"
    else:
        risk_level = "High"
    recommendations = []
    if ndvi_score < 50:
        recommendations.append("Improve vegetation cover through better crop management")
    if moisture_score < 50:
        recommendations.append("Implement water conservation practices like mulching and drip irrigation")
    if rainfall_score < 50:
        recommendations.append("Develop rainwater harvesting infrastructure")
    if temp_score < 50:
        recommendations.append("Use temperature-resilient crop varieties and shade management")
    if resilience_score < 40:
        recommendations.append("Consider crop diversification to spread climate risk")
        recommendations.append("Implement agroforestry practices for microclimate regulation")
    elif resilience_score < 70:
        recommendations.append("Adopt conservation agriculture practices")
        recommendations.append("Improve soil organic matter for better water retention")
    else:
        recommendations.append("Maintain current good practices")
        recommendations.append("Monitor for emerging climate threats")
    return {
        "resilience_score": resilience_score,
        "risk_level": risk_level,
        "component_scores": {
            "NDVI_Health": round(ndvi_score, 1),
            "Soil_Moisture": round(moisture_score, 1),
            "Rainfall_Adequacy": round(rainfall_score, 1),
            "Temperature_Optimality": round(temp_score, 1),
        },
        "recommendations": recommendations,
    }
