import numpy as np


def fetch_weather(lat: float = 28.61, lon: float = 77.23) -> dict:
    np.random.seed(hash(f"weather{lat}{lon}") % (2**31))
    temp = round(22.0 + np.random.random() * 16.0, 1)
    humidity = round(40.0 + np.random.random() * 40.0, 1)
    rainfall = round(max(0, np.random.random() * 10.0 - 2.0), 1)
    wind_speed = round(2.0 + np.random.random() * 8.0, 1)
    return {
        "temperature": temp,
        "humidity": humidity,
        "rainfall": rainfall,
        "wind_speed": wind_speed,
        "condition": _condition_label(temp, humidity, rainfall),
        "forecast": _generate_forecast(),
    }


def fetch_forecast(lat: float = 28.61, lon: float = 77.23, days: int = 5) -> list:
    np.random.seed(hash(f"forecast{lat}{lon}") % (2**31))
    forecast = []
    base_temp = 25.0
    for d in range(days):
        temp = round(base_temp + np.random.random() * 10.0 - 5.0, 1)
        humidity = round(40.0 + np.random.random() * 40.0, 1)
        rain = round(max(0, np.random.random() * 8.0 - 1.0), 1)
        forecast.append(
            {
                "day": d + 1,
                "temperature": temp,
                "humidity": humidity,
                "rainfall": rain,
                "condition": _condition_label(temp, humidity, rain),
            }
        )
    return forecast


def _condition_label(temp: float, humidity: float, rainfall: float) -> str:
    if rainfall > 5:
        return "Rainy"
    if temp > 35:
        return "Hot"
    if temp < 10:
        return "Cold"
    if humidity > 70:
        return "Humid"
    return "Clear"


def _generate_forecast() -> list:
    return fetch_forecast()
