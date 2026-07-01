import numpy as np
import joblib
import os
from sklearn.preprocessing import StandardScaler
from utils.models import CROP_TYPES, MODELS_DIR, train_crop_classifier


def classify_crop(ndvi, evi, ndwi, savi):
    model_path = os.path.join(MODELS_DIR, "crop_classifier.pkl")
    scaler_path = os.path.join(MODELS_DIR, "crop_scaler.pkl")
    if os.path.exists(model_path) and os.path.exists(scaler_path):
        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)
    else:
        model, scaler = train_crop_classifier()
    features = np.array([[ndvi, evi, ndwi, savi]])
    features_scaled = scaler.transform(features)
    probs = model.predict_proba(features_scaled)[0]
    pred_idx = np.argmax(probs)
    confidence = float(probs[pred_idx] * 100)
    crop_type = CROP_TYPES[pred_idx] if pred_idx < len(CROP_TYPES) else "Unknown"
    all_probs = {CROP_TYPES[i]: float(probs[i] * 100) for i in range(len(CROP_TYPES)) if i < len(probs)}
    return {
        "predicted_crop": crop_type,
        "confidence": round(confidence, 1),
        "all_probabilities": dict(sorted(all_probs.items(), key=lambda x: x[1], reverse=True)),
    }
