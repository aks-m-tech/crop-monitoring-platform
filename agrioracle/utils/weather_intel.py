import numpy as np


def analyze_weather(temperature, humidity, rainfall, forecast_days=None):
    if temperature > 35:
        temp_risk = "High"
        temp_impact = "Heat stress likely for most crops"
    elif temperature > 30:
        temp_risk = "Medium"
        temp_impact = "Mild heat stress for sensitive crops"
    else:
        temp_risk = "Low"
        temp_impact = "Temperature favorable for crop growth"
    if humidity > 80:
        humidity_risk = "High"
        humidity_impact = "High disease pressure (fungal, bacterial)"
    elif humidity > 60:
        humidity_risk = "Medium"
        humidity_impact = "Moderate disease risk"
    else:
        humidity_risk = "Low"
        humidity_impact = "Low disease pressure"
    if rainfall > 50:
        rain_risk = "High"
        rain_impact = "Risk of waterlogging and nutrient leaching"
    elif rainfall > 20:
        rain_risk = "Medium"
        rain_impact = "Adequate rainfall, monitor for excess"
    elif rainfall > 5:
        rain_risk = "Low"
        rain_impact = "Low rainfall, irrigation may be needed"
    else:
        rain_risk = "High"
        rain_impact = "Drought risk, irrigation essential"
    combined_risk_levels = [temp_risk, humidity_risk, rain_risk]
    risk_scores = {"Low": 1, "Medium": 2, "High": 3}
    avg_risk_score = np.mean([risk_scores.get(r, 1) for r in combined_risk_levels])
    if avg_risk_score >= 2.5:
        overall_risk = "High"
    elif avg_risk_score >= 1.5:
        overall_risk = "Medium"
    else:
        overall_risk = "Low"
    result = {
        "temperature": {"value": temperature, "risk": temp_risk, "impact": temp_impact},
        "humidity": {"value": humidity, "risk": humidity_risk, "impact": humidity_impact},
        "rainfall": {"value": rainfall, "risk": rain_risk, "impact": rain_impact},
        "overall_risk": overall_risk,
    }
    if forecast_days:
        result["forecast"] = forecast_days
    return result


def get_weather_forecast():
    forecast = []
    for d in range(7):
        forecast.append({
            "day": d + 1,
            "temp_max": round(np.random.uniform(28, 38), 1),
            "temp_min": round(np.random.uniform(18, 25), 1),
            "humidity": round(np.random.uniform(40, 85), 1),
            "rain_probability": round(np.random.uniform(0, 80), 1),
            "rainfall_mm": round(np.random.exponential(5), 1),
            "condition": np.random.choice(["Sunny", "Partly Cloudy", "Cloudy", "Light Rain", "Rainy"], p=[0.3, 0.25, 0.2, 0.15, 0.1]),
        })
    return forecast
