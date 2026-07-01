import numpy as np
import joblib
import os
from utils.models import MODELS_DIR, STRESS_LEVELS, train_stress_classifier


def detect_moisture_stress(ndvi, soil_moisture, temperature, rainfall):
    model_path = os.path.join(MODELS_DIR, "stress_model.pkl")
    scaler_path = os.path.join(MODELS_DIR, "stress_scaler.pkl")
    if os.path.exists(model_path) and os.path.exists(scaler_path):
        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)
    else:
        model, scaler = train_stress_classifier()
    features = np.array([[ndvi, soil_moisture, temperature, rainfall]])
    features_scaled = scaler.transform(features)
    probs = model.predict_proba(features_scaled)[0]
    pred_idx = int(model.predict(features_scaled)[0])
    stress_level = STRESS_LEVELS[pred_idx] if pred_idx < len(STRESS_LEVELS) else "Unknown"
    confidence = float(probs[pred_idx] * 100)
    all_probs = {}
    for i, s in enumerate(STRESS_LEVELS):
        if i < len(probs):
            all_probs[s] = float(probs[i] * 100)
    ndvi_score = max(0, min(100, (1 - ndvi / 0.9) * 100))
    moisture_score = max(0, min(100, (1 - soil_moisture / 60) * 100))
    temp_score = max(0, min(100, max(0, temperature - 25) / 20 * 100))
    rain_score = max(0, min(100, (1 - rainfall / 100) * 100))
    composite_score = int(ndvi_score * 0.3 + moisture_score * 0.35 + temp_score * 0.2 + rain_score * 0.15)
    return {
        "stress_level": stress_level,
        "confidence": round(confidence, 1),
        "composite_stress_score": composite_score,
        "ndvi_contribution": round(ndvi_score, 1),
        "moisture_contribution": round(moisture_score, 1),
        "temperature_contribution": round(temp_score, 1),
        "rainfall_contribution": round(rain_score, 1),
        "all_probabilities": dict(sorted(all_probs.items(), key=lambda x: x[1], reverse=True)),
    }
