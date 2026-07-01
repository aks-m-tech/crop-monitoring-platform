import numpy as np
import joblib
import os
from utils.models import MODELS_DIR, train_yield_predictor


def predict_yield(ndvi, soil_moisture, temperature, rainfall, stress_level_num):
    model_path = os.path.join(MODELS_DIR, "yield_model.pkl")
    scaler_path = os.path.join(MODELS_DIR, "yield_scaler.pkl")
    if os.path.exists(model_path) and os.path.exists(scaler_path):
        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)
    else:
        model, scaler = train_yield_predictor()
    features = np.array([[ndvi, soil_moisture, temperature, rainfall, stress_level_num]])
    features_scaled = scaler.transform(features)
    yield_no_irrigation = max(0.5, float(model.predict(features_scaled)[0]))
    improved_ndvi = min(0.9, ndvi + 0.15)
    improved_moisture = min(60, soil_moisture + 15)
    improved_stress = max(0, stress_level_num - 1)
    improved_features = np.array([[improved_ndvi, improved_moisture, temperature, rainfall, improved_stress]])
    improved_features_scaled = scaler.transform(improved_features)
    yield_with_irrigation = max(0.5, float(model.predict(improved_features_scaled)[0]))
    improvement_pct = round(((yield_with_irrigation - yield_no_irrigation) / max(0.1, yield_no_irrigation)) * 100, 1)
    yield_loss_risk = round(max(0, min(100, (1 - ndvi / 0.9) * 30 + (1 - soil_moisture / 60) * 25 + max(0, temperature - 30) * 2)), 1)
    return {
        "yield_without_irrigation_tons_per_ha": round(yield_no_irrigation, 2),
        "yield_with_irrigation_tons_per_ha": round(yield_with_irrigation, 2),
        "improvement_percentage": improvement_pct,
        "yield_loss_risk_percentage": yield_loss_risk,
    }
