import os
import joblib
import numpy as np
import pandas as pd
from typing import Tuple, Optional
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from .dataset import generate_training_data, prepare_features
from .config import CROP_TYPES, GROWTH_STAGES, STRESS_LEVELS, FEATURE_COLS

MODEL_DIR = "models/checkpoints"
os.makedirs(MODEL_DIR, exist_ok=True)


def _save_features(cols: list, path: str):
    joblib.dump(cols, path)


def _load_features(path: str) -> list:
    return joblib.load(path)


def train_crop_type_model(
    df_features: pd.DataFrame,
    model_path: str = f"{MODEL_DIR}/crop_type_model.pkl",
    le_path: str = f"{MODEL_DIR}/crop_type_le.pkl",
    scaler_path: str = f"{MODEL_DIR}/crop_type_scaler.pkl",
    features_path: str = f"{MODEL_DIR}/crop_type_features.pkl",
) -> Tuple[RandomForestClassifier, LabelEncoder, StandardScaler, list]:
    le = LabelEncoder()
    y = le.fit_transform(df_features["crop_type"])

    feature_cols = [c for c in FEATURE_COLS if c in df_features.columns]
    X = df_features[feature_cols].values

    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    clf = RandomForestClassifier(
        n_estimators=300, max_depth=12, min_samples_leaf=2,
        random_state=42, class_weight="balanced", n_jobs=-1,
    )
    clf.fit(X_scaled, y)

    joblib.dump(clf, model_path)
    joblib.dump(le, le_path)
    joblib.dump(scaler, scaler_path)
    _save_features(feature_cols, features_path)

    return clf, le, scaler, feature_cols


def train_growth_stage_model(
    df_features: pd.DataFrame,
    model_path: str = f"{MODEL_DIR}/growth_stage_model.pkl",
    le_path: str = f"{MODEL_DIR}/growth_stage_le.pkl",
    scaler_path: str = f"{MODEL_DIR}/growth_stage_scaler.pkl",
    features_path: str = f"{MODEL_DIR}/growth_stage_features.pkl",
) -> Tuple[GradientBoostingClassifier, LabelEncoder, StandardScaler, list]:
    le = LabelEncoder()
    y = le.fit_transform(df_features["growth_stage"])

    feature_cols = [c for c in FEATURE_COLS if c in df_features.columns]
    X = df_features[feature_cols].values
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    clf = GradientBoostingClassifier(
        n_estimators=200, max_depth=6, learning_rate=0.1,
        random_state=42, subsample=0.8,
    )
    clf.fit(X_scaled, y)

    joblib.dump(clf, model_path)
    joblib.dump(le, le_path)
    joblib.dump(scaler, scaler_path)
    _save_features(feature_cols, features_path)

    return clf, le, scaler, feature_cols


def train_stress_model_full(
    df_features: pd.DataFrame,
    model_path: str = f"{MODEL_DIR}/stress_model.pkl",
    le_path: str = f"{MODEL_DIR}/stress_le.pkl",
    scaler_path: str = f"{MODEL_DIR}/stress_scaler.pkl",
    features_path: str = f"{MODEL_DIR}/stress_features.pkl",
) -> Tuple[RandomForestClassifier, LabelEncoder, StandardScaler, list]:
    le = LabelEncoder()
    y = le.fit_transform(df_features["stress_level"])

    feature_cols = [c for c in FEATURE_COLS if c in df_features.columns]
    X = df_features[feature_cols].values
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    clf = RandomForestClassifier(
        n_estimators=300, max_depth=10, min_samples_leaf=3,
        random_state=42, class_weight="balanced", n_jobs=-1,
    )
    clf.fit(X_scaled, y)

    joblib.dump(clf, model_path)
    joblib.dump(le, le_path)
    joblib.dump(scaler, scaler_path)
    _save_features(feature_cols, features_path)

    return clf, le, scaler, feature_cols


def train_all_models(
    data_dir: str = "data/training",
    force_generate: bool = False,
) -> dict:
    train_fields = f"{data_dir}/train/fields.csv"
    train_ts = f"{data_dir}/train/time_series.csv"

    if not os.path.exists(train_fields) or not os.path.exists(train_ts) or force_generate:
        print("Generating synthetic training data (SICKLE format)...")
        generate_training_data(num_fields=1000, time_steps=20, output_dir="data/training")

    df_fields = pd.read_csv(train_fields)
    df_ts = pd.read_csv(train_ts)
    df_features = prepare_features(df_fields, df_ts)

    results = {}

    print("Training crop type classifier...")
    clf_crop, le_crop, scaler_crop, crop_fc = train_crop_type_model(df_features)
    y_crop = le_crop.transform(df_features["crop_type"])
    X_crop = scaler_crop.transform(np.nan_to_num(df_features[crop_fc].values))
    crop_acc = accuracy_score(y_crop, clf_crop.predict(X_crop))
    results["crop_type"] = {"accuracy": crop_acc, "classes": le_crop.classes_.tolist(), "features": len(crop_fc)}
    print(f"  Accuracy: {crop_acc:.4f} ({len(crop_fc)} features)")

    print("Training growth stage model...")
    clf_gs, le_gs, scaler_gs, gs_fc = train_growth_stage_model(df_features)
    y_gs = le_gs.transform(df_features["growth_stage"])
    X_gs = scaler_gs.transform(np.nan_to_num(df_features[gs_fc].values))
    gs_acc = accuracy_score(y_gs, clf_gs.predict(X_gs))
    results["growth_stage"] = {"accuracy": gs_acc, "classes": le_gs.classes_.tolist(), "features": len(gs_fc)}
    print(f"  Accuracy: {gs_acc:.4f} ({len(gs_fc)} features)")

    print("Training stress detection model...")
    clf_stress, le_stress, scaler_stress, stress_fc = train_stress_model_full(df_features)
    y_stress = le_stress.transform(df_features["stress_level"])
    X_stress = scaler_stress.transform(np.nan_to_num(df_features[stress_fc].values))
    stress_acc = accuracy_score(y_stress, clf_stress.predict(X_stress))
    results["stress"] = {"accuracy": stress_acc, "classes": le_stress.classes_.tolist(), "features": len(stress_fc)}
    print(f"  Accuracy: {stress_acc:.4f} ({len(stress_fc)} features)")

    print(f"\nAll models saved to {MODEL_DIR}/")
    return results
