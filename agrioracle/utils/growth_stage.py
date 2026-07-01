import numpy as np
import joblib
import os
from utils.models import GROWTH_STAGES, STAGE_DURATION_DAYS, MODELS_DIR, train_growth_stage_model


def detect_growth_stage(ndvi, evi):
    model_path = os.path.join(MODELS_DIR, "growth_stage_model.pkl")
    scaler_path = os.path.join(MODELS_DIR, "growth_stage_scaler.pkl")
    encoder_path = os.path.join(MODELS_DIR, "growth_stage_encoder.pkl")
    if all(os.path.exists(p) for p in [model_path, scaler_path, encoder_path]):
        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)
        le = joblib.load(encoder_path)
    else:
        model, scaler, le = train_growth_stage_model()
    features = np.array([[ndvi, evi]])
    features_scaled = scaler.transform(features)
    probs = model.predict_proba(features_scaled)[0]
    pred_idx = int(model.predict(features_scaled)[0])
    stage = le.inverse_transform([pred_idx])[0]
    confidence = float(probs[pred_idx] * 100)
    stage_idx = GROWTH_STAGES.index(stage) if stage in GROWTH_STAGES else 0
    days_in_stage = STAGE_DURATION_DAYS.get(stage, 30)
    days_remaining = int(days_in_stage * (1 - 0.5))
    all_probs = {}
    for i, s in enumerate(le.classes_):
        if i < len(probs):
            all_probs[s] = float(probs[i] * 100)
    next_stage = None
    if stage_idx < len(GROWTH_STAGES) - 1:
        next_stage = GROWTH_STAGES[stage_idx + 1]
    return {
        "current_stage": stage,
        "confidence": round(confidence, 1),
        "days_to_next_stage": days_remaining,
        "next_stage": next_stage,
        "all_probabilities": dict(sorted(all_probs.items(), key=lambda x: x[1], reverse=True)),
    }
