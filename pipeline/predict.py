import os
import joblib
import numpy as np
import pandas as pd
from typing import Optional, Tuple, Dict
from .config import CROP_TYPES, GROWTH_STAGES, STRESS_LEVELS, CROP_WATER_REQUIREMENTS, CROP_DEFAULTS, IRRIGATION_THRESHOLDS

MODEL_DIR = "models/checkpoints"


class CropMonitorPipeline:
    def __init__(self, model_dir: str = MODEL_DIR):
        self.model_dir = model_dir
        self.crop_model = None
        self.crop_le = None
        self.crop_scaler = None
        self.crop_features = None
        self.gs_model = None
        self.gs_le = None
        self.gs_scaler = None
        self.gs_features = None
        self.stress_model = None
        self.stress_le = None
        self.stress_scaler = None
        self.stress_features = None
        self._models_loaded = False

    def load_models(self) -> bool:
        try:
            self.crop_model = joblib.load(f"{self.model_dir}/crop_type_model.pkl")
            self.crop_le = joblib.load(f"{self.model_dir}/crop_type_le.pkl")
            self.crop_scaler = joblib.load(f"{self.model_dir}/crop_type_scaler.pkl")
            self.crop_features = joblib.load(f"{self.model_dir}/crop_type_features.pkl")
            self.gs_model = joblib.load(f"{self.model_dir}/growth_stage_model.pkl")
            self.gs_le = joblib.load(f"{self.model_dir}/growth_stage_le.pkl")
            self.gs_scaler = joblib.load(f"{self.model_dir}/growth_stage_scaler.pkl")
            self.gs_features = joblib.load(f"{self.model_dir}/growth_stage_features.pkl")
            self.stress_model = joblib.load(f"{self.model_dir}/stress_model.pkl")
            self.stress_le = joblib.load(f"{self.model_dir}/stress_le.pkl")
            self.stress_scaler = joblib.load(f"{self.model_dir}/stress_scaler.pkl")
            self.stress_features = joblib.load(f"{self.model_dir}/stress_features.pkl")
            self._models_loaded = True
            return True
        except (FileNotFoundError, Exception):
            self._models_loaded = False
            return False

    def _build_vector(self, features: Dict, feature_cols: list) -> np.ndarray:
        vec = np.zeros(len(feature_cols))
        for i, col in enumerate(feature_cols):
            val = features.get(col, 0.0)
            if not isinstance(val, (int, float, np.integer, np.floating)):
                val = 0.0
            vec[i] = float(val)
        return vec.reshape(1, -1)

    def predict_crop_type(self, features: Dict[str, float]) -> str:
        if not self._models_loaded or self.crop_model is None:
            return "Unknown"
        vec = self._build_vector(features, self.crop_features)
        X = self.crop_scaler.transform(vec)
        pred = self.crop_model.predict(X)[0]
        return self.crop_le.inverse_transform([pred])[0]

    def predict_growth_stage(self, features: Dict[str, float]) -> str:
        if not self._models_loaded or self.gs_model is None:
            return "Unknown"
        vec = self._build_vector(features, self.gs_features)
        X = self.gs_scaler.transform(vec)
        pred = self.gs_model.predict(X)[0]
        return self.gs_le.inverse_transform([pred])[0]

    def predict_stress(self, features: Dict[str, float]) -> str:
        if not self._models_loaded or self.stress_model is None:
            return "Healthy"
        vec = self._build_vector(features, self.stress_features)
        X = self.stress_scaler.transform(vec)
        pred = self.stress_model.predict(X)[0]
        return self.stress_le.inverse_transform([pred])[0]

    def predict_all(self, features: Dict[str, float]) -> Dict[str, str]:
        return {
            "crop_type": self.predict_crop_type(features),
            "growth_stage": self.predict_growth_stage(features),
            "stress_level": self.predict_stress(features),
        }

    def generate_irrigation_advisory(
        self,
        crop: str,
        growth_stage: str,
        soil_moisture: float,
        ndvi: float,
        temperature: float = 25.0,
        humidity: float = 60.0,
        rainfall: float = 0.0,
    ) -> Dict:
        stage_water = CROP_WATER_REQUIREMENTS.get(crop, {}).get(
            growth_stage, CROP_DEFAULTS.get(crop, 25)
        )
        moisture_deficit = max(0.0, 1.0 - soil_moisture / 100.0)
        temp_factor = min(1.5, max(0.5, temperature / 25.0))
        humidity_factor = max(0.6, 1.0 - humidity / 200.0)
        ndvi_factor = max(0.3, 1.0 - ndvi)
        rainfall_credit = min(rainfall * 0.8, stage_water * 0.5)

        gross = stage_water * moisture_deficit * temp_factor * humidity_factor * (0.5 + ndvi_factor)
        net = max(0.0, gross - rainfall_credit)
        net = round(net, 1)

        if net <= IRRIGATION_THRESHOLDS["low"]:
            timing = "No irrigation needed"
            urgency = "Low"
            risk = "Low"
        elif net <= IRRIGATION_THRESHOLDS["moderate"]:
            timing = "Irrigate within 48 hours"
            urgency = "Medium"
            risk = "Moderate"
        else:
            timing = "Urgent irrigation required"
            urgency = "High"
            risk = "High"

        return {
            "water_requirement_mm": net,
            "irrigation_timing": timing,
            "urgency": urgency,
            "risk_level": risk,
            "moisture_deficit_pct": round(moisture_deficit * 100, 1),
            "base_stage_requirement_mm": stage_water,
            "rainfall_credit_mm": round(rainfall_credit, 1),
        }
