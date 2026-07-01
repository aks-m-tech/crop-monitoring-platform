import numpy as np
import pandas as pd
from typing import Tuple, Optional
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split


def train_growth_stage_detector(
    df: pd.DataFrame,
    feature_cols: Optional[list] = None,
) -> Tuple[GradientBoostingClassifier, LabelEncoder, StandardScaler]:
    le = LabelEncoder()
    y = le.fit_transform(df["growth_stage"])

    if feature_cols is None:
        feature_cols = [c for c in df.columns if c not in (
            "field_id", "crop_type", "growth_stage", "stress_level", "season", "year"
        )]

    X = df[feature_cols].values
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    clf = GradientBoostingClassifier(
        n_estimators=200, max_depth=5, learning_rate=0.1,
        random_state=42, subsample=0.8,
    )
    clf.fit(X_scaled, y)

    return clf, le, scaler


def predict_growth_stage(
    model: GradientBoostingClassifier,
    le: LabelEncoder,
    scaler: StandardScaler,
    features: np.ndarray,
) -> str:
    X = scaler.transform(features.reshape(1, -1))
    pred = model.predict(X)[0]
    return le.inverse_transform([pred])[0]
