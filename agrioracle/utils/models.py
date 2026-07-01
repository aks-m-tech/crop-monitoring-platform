import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from xgboost import XGBClassifier, XGBRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
import joblib
import os

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

CROP_TYPES = ["Wheat", "Rice", "Soybean", "Cotton", "Maize"]
GROWTH_STAGES = ["Seedling", "Vegetative", "Flowering", "Maturity"]
STRESS_LEVELS = ["Healthy", "Mild Stress", "Moderate Stress", "Severe Stress"]

CROP_THRESHOLDS = {
    "Wheat": {"ndvi_min": 0.3, "moisture_min": 20, "temp_max": 32, "rain_min": 25},
    "Rice": {"ndvi_min": 0.4, "moisture_min": 35, "temp_max": 38, "rain_min": 50},
    "Soybean": {"ndvi_min": 0.35, "moisture_min": 25, "temp_max": 35, "rain_min": 30},
    "Cotton": {"ndvi_min": 0.3, "moisture_min": 20, "temp_max": 40, "rain_min": 20},
    "Maize": {"ndvi_min": 0.35, "moisture_min": 25, "temp_max": 36, "rain_min": 30},
}

STAGE_NDVI_RANGES = {
    "Seedling": (0.15, 0.35),
    "Vegetative": (0.35, 0.65),
    "Flowering": (0.45, 0.75),
    "Maturity": (0.2, 0.5),
}

STAGE_DURATION_DAYS = {
    "Seedling": 20,
    "Vegetative": 40,
    "Flowering": 30,
    "Maturity": 25,
}


def train_stress_classifier():
    np.random.seed(42)
    n = 2000
    data = pd.DataFrame({
        "NDVI": np.random.uniform(0.1, 0.9, n),
        "Soil_Moisture": np.random.uniform(5, 60, n),
        "Temperature": np.random.uniform(15, 45, n),
        "Rainfall": np.random.uniform(0, 100, n),
    })
    conditions = [
        (data["NDVI"] >= 0.5) & (data["Soil_Moisture"] >= 25) & (data["Rainfall"] >= 20),
        (data["NDVI"] >= 0.3) & (data["Soil_Moisture"] >= 15) & (data["Rainfall"] >= 10),
        (data["NDVI"] >= 0.15) & (data["Soil_Moisture"] >= 8),
        (data["NDVI"] < 0.15) | (data["Soil_Moisture"] < 8),
    ]
    choices = [0, 1, 2, 3]
    data["Stress_Level"] = np.select(conditions, choices, default=2)
    X = data[["NDVI", "Soil_Moisture", "Temperature", "Rainfall"]].values
    y = data["Stress_Level"].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model = XGBClassifier(n_estimators=150, max_depth=6, learning_rate=0.1, random_state=42)
    model.fit(X_scaled, y)
    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(MODELS_DIR, "stress_model.pkl"))
    joblib.dump(scaler, os.path.join(MODELS_DIR, "stress_scaler.pkl"))
    return model, scaler


def train_crop_classifier():
    np.random.seed(42)
    n = 2000
    data = pd.DataFrame({
        "NDVI": np.random.uniform(0.1, 0.9, n),
        "EVI": np.random.uniform(0.05, 0.7, n),
        "NDWI": np.random.uniform(-0.3, 0.5, n),
        "SAVI": np.random.uniform(0.05, 0.6, n),
    })
    crop_map = {c: i for i, c in enumerate(CROP_TYPES)}
    labels = np.random.choice(list(crop_map.values()), n)
    for crop_idx in range(len(CROP_TYPES)):
        mask = labels == crop_idx
        base_ndvi = [0.5, 0.6, 0.55, 0.45, 0.5][crop_idx]
        base_evi = [0.35, 0.45, 0.4, 0.3, 0.35][crop_idx]
        data.loc[mask, "NDVI"] = np.random.normal(base_ndvi, 0.08, mask.sum())
        data.loc[mask, "EVI"] = np.random.normal(base_evi, 0.06, mask.sum())
        data.loc[mask, "NDWI"] = np.random.normal([0.1, 0.2, 0.1, -0.05, 0.05][crop_idx], 0.05, mask.sum())
        data.loc[mask, "SAVI"] = np.random.normal([0.3, 0.4, 0.35, 0.25, 0.3][crop_idx], 0.05, mask.sum())
    X = data[["NDVI", "EVI", "NDWI", "SAVI"]].values
    y = labels
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model = RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42)
    model.fit(X_scaled, y)
    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(MODELS_DIR, "crop_classifier.pkl"))
    joblib.dump(scaler, os.path.join(MODELS_DIR, "crop_scaler.pkl"))
    return model, scaler


def train_yield_predictor():
    np.random.seed(42)
    n = 2000
    data = pd.DataFrame({
        "NDVI": np.random.uniform(0.1, 0.9, n),
        "Soil_Moisture": np.random.uniform(5, 60, n),
        "Temperature": np.random.uniform(15, 45, n),
        "Rainfall": np.random.uniform(0, 120, n),
        "Stress_Level": np.random.randint(0, 4, n),
    })
    base_yield = 3.0 + data["NDVI"] * 3.0 + data["Soil_Moisture"] * 0.03 + data["Rainfall"] * 0.01
    base_yield -= data["Stress_Level"] * 0.8
    base_yield -= np.maximum(0, data["Temperature"] - 35) * 0.05
    base_yield += np.random.normal(0, 0.3, n)
    data["Yield"] = np.maximum(0.5, base_yield)
    X = data[["NDVI", "Soil_Moisture", "Temperature", "Rainfall", "Stress_Level"]].values
    y = data["Yield"].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model = XGBRegressor(n_estimators=150, max_depth=6, learning_rate=0.1, random_state=42)
    model.fit(X_scaled, y)
    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(MODELS_DIR, "yield_model.pkl"))
    joblib.dump(scaler, os.path.join(MODELS_DIR, "yield_scaler.pkl"))
    return model, scaler


def train_growth_stage_model():
    np.random.seed(42)
    n = 2000
    stages = []
    ndvi_vals = []
    evi_vals = []
    for _ in range(n):
        stage = np.random.choice(GROWTH_STAGES)
        stages.append(stage)
        ndvi_range = STAGE_NDVI_RANGES[stage]
        ndvi_vals.append(np.random.uniform(*ndvi_range))
        evi_vals.append(np.random.uniform(ndvi_range[0] * 0.7, ndvi_range[1] * 0.7))
    data = pd.DataFrame({"NDVI": ndvi_vals, "EVI": evi_vals})
    le = LabelEncoder()
    y = le.fit_transform(stages)
    X = data[["NDVI", "EVI"]].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model = RandomForestClassifier(n_estimators=150, max_depth=8, random_state=42)
    model.fit(X_scaled, y)
    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(MODELS_DIR, "growth_stage_model.pkl"))
    joblib.dump(scaler, os.path.join(MODELS_DIR, "growth_stage_scaler.pkl"))
    joblib.dump(le, os.path.join(MODELS_DIR, "growth_stage_encoder.pkl"))
    return model, scaler, le


def load_or_train_model(model_name, train_fn):
    path = os.path.join(MODELS_DIR, f"{model_name}.pkl")
    if os.path.exists(path):
        try:
            return joblib.load(path)
        except Exception:
            pass
    result = train_fn()
    if isinstance(result, tuple):
        return result[0]
    return result


def load_or_train_all():
    models = {}
    models["stress_model"], models["stress_scaler"] = load_or_train_model(
        "stress_model", train_stress_classifier
    ), None
    if not isinstance(models["stress_model"], tuple):
        models["stress_model"], models["stress_scaler"] = train_stress_classifier()

    models["crop_model"], models["crop_scaler"] = train_crop_classifier()
    models["yield_model"], models["yield_scaler"] = train_yield_predictor()
    models["growth_model"], models["growth_scaler"], models["growth_encoder"] = train_growth_stage_model()
    return models
