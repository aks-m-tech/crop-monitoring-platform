from typing import Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder


def train_crop_classifier(df: pd.DataFrame) -> Tuple[RandomForestClassifier, LabelEncoder]:
    le = LabelEncoder()
    y = le.fit_transform(df["Crop_Type"])
    feature_cols = [c for c in df.columns if c not in ("Crop_Type", "CropType")]
    X = df[feature_cols].values
    clf = RandomForestClassifier(n_estimators=150, max_depth=8, random_state=42)
    clf.fit(X, y)
    return clf, le


def predict_crop_type(
    model: RandomForestClassifier,
    le: LabelEncoder,
    features: np.ndarray,
) -> str:
    pred_idx = model.predict(features.reshape(1, -1))[0]
    return le.inverse_transform([pred_idx])[0]
