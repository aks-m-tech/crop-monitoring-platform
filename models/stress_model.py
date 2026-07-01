import io
from typing import Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder


def train_stress_model(
    df: pd.DataFrame,
) -> Tuple[RandomForestClassifier, LabelEncoder]:
    le = LabelEncoder()
    y = le.fit_transform(df["Status"])
    X = df[["NDVI", "Moisture"]].values
    unique = len(np.unique(y))
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=min(0.3, max(0.2, 1 - len(df) / (len(df) + 1))),
        random_state=42,
        stratify=y if unique > 1 else None,
    )
    clf = RandomForestClassifier(
        n_estimators=200, max_depth=5, random_state=42, class_weight="balanced"
    )
    clf.fit(X_train, y_train)
    return clf, le


def predict_stress(
    model: RandomForestClassifier, le: LabelEncoder, ndvi: float, moisture: float
) -> str:
    X = np.array([[ndvi, moisture]])
    pred_idx = model.predict(X)[0]
    return le.inverse_transform([pred_idx])[0]


def batch_predict_stress(
    model: RandomForestClassifier, le: LabelEncoder, df: pd.DataFrame
) -> pd.DataFrame:
    temp = df.copy()
    temp["NDVI"] = pd.to_numeric(temp["NDVI"], errors="coerce")
    temp["Moisture"] = pd.to_numeric(temp["Moisture"], errors="coerce")
    temp = temp.dropna(subset=["NDVI", "Moisture"])
    if temp.empty:
        return temp
    X = temp[["NDVI", "Moisture"]].values
    preds = model.predict(X)
    temp["Prediction"] = le.inverse_transform(preds)
    return temp
