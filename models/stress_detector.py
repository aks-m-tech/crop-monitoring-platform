import numpy as np
import pandas as pd
from typing import Tuple, Optional
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split


def train_stress_detector(
    df: pd.DataFrame,
    feature_cols: Optional[list] = None,
) -> Tuple[RandomForestClassifier, LabelEncoder, StandardScaler]:
    le = LabelEncoder()
    y = le.fit_transform(df["stress_level"])

    if feature_cols is None:
        feature_cols = [c for c in df.columns if c not in (
            "field_id", "crop_type", "growth_stage", "stress_level", "season", "year"
        )]

    X = df[feature_cols].values
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    clf = RandomForestClassifier(
        n_estimators=300, max_depth=10, min_samples_leaf=3,
        random_state=42, class_weight="balanced", n_jobs=-1,
    )
    clf.fit(X_scaled, y)

    return clf, le, scaler


def predict_stress_level(
    model: RandomForestClassifier,
    le: LabelEncoder,
    scaler: StandardScaler,
    features: np.ndarray,
) -> str:
    X = scaler.transform(features.reshape(1, -1))
    pred = model.predict(X)[0]
    return le.inverse_transform([pred])[0]
