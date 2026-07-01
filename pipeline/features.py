import numpy as np
import pandas as pd
from typing import Dict, Optional, List


def compute_ndvi(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
    denom = nir + red
    denom = np.where(denom == 0, 1e-10, denom)
    return (nir - red) / denom


def compute_evi(nir: np.ndarray, red: np.ndarray, blue: np.ndarray) -> np.ndarray:
    denom = nir + 6.0 * red - 7.5 * blue + 1.0
    denom = np.where(denom == 0, 1e-10, denom)
    return 2.5 * (nir - red) / denom


def compute_ndwi(green: np.ndarray, nir: np.ndarray) -> np.ndarray:
    denom = green + nir
    denom = np.where(denom == 0, 1e-10, denom)
    return (green - nir) / denom


def compute_savi(nir: np.ndarray, red: np.ndarray, L: float = 0.5) -> np.ndarray:
    denom = nir + red + L
    denom = np.where(denom == 0, 1e-10, denom)
    return ((nir - red) / denom) * (1.0 + L)


def compute_lai(ndvi: np.ndarray) -> np.ndarray:
    return np.clip(0.57 * np.exp(2.33 * ndvi), 0, 15)


def compute_gci(green: np.ndarray, red: np.ndarray) -> np.ndarray:
    denom = red.copy()
    denom = np.where(denom == 0, 1e-10, denom)
    return (green - red) / denom


def compute_ndre(nir: np.ndarray, re: np.ndarray) -> np.ndarray:
    denom = nir + re
    denom = np.where(denom == 0, 1e-10, denom)
    return (nir - re) / denom


def compute_nbr(nir: np.ndarray, swir: np.ndarray) -> np.ndarray:
    denom = nir + swir
    denom = np.where(denom == 0, 1e-10, denom)
    return (nir - swir) / denom


def compute_msavi(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
    return 0.5 * (2 * nir + 1 - np.sqrt((2 * nir + 1) ** 2 - 8 * (nir - red)))


def compute_all_indices(bands: Dict[str, np.ndarray]) -> Dict[str, float]:
    nir = bands.get("B8")
    red = bands.get("B4")
    green = bands.get("B3")
    blue = bands.get("B2")
    re = bands.get("B5")
    swir = bands.get("B11")

    results = {}

    if nir is not None and red is not None:
        ndvi = compute_ndvi(nir, red)
        results["ndvi_mean"] = float(np.nanmean(ndvi))
        results["ndvi_std"] = float(np.nanstd(ndvi))
        results["ndvi_min"] = float(np.nanmin(ndvi))
        results["ndvi_max"] = float(np.nanmax(ndvi))
        results["savi_mean"] = float(np.nanmean(compute_savi(nir, red)))
        results["savi_std"] = float(np.nanstd(compute_savi(nir, red)))
        results["msavi_mean"] = float(np.nanmean(compute_msavi(nir, red)))

    if nir is not None and red is not None and blue is not None:
        evi = compute_evi(nir, red, blue)
        results["evi_mean"] = float(np.nanmean(evi))
        results["evi_std"] = float(np.nanstd(evi))

    if green is not None and nir is not None:
        ndwi = compute_ndwi(green, nir)
        results["ndwi_mean"] = float(np.nanmean(ndwi))
        results["ndwi_std"] = float(np.nanstd(ndwi))
        results["gci_mean"] = float(np.nanmean(compute_gci(green, red))) if red is not None else 0.0

    if nir is not None and re is not None:
        results["ndre_mean"] = float(np.nanmean(compute_ndre(nir, re)))

    if nir is not None and swir is not None:
        results["nbr_mean"] = float(np.nanmean(compute_nbr(nir, swir)))

    if nir is not None and red is not None:
        lai = compute_lai(ndvi) if "ndvi_mean" in results else compute_lai(np.full_like(nir, 0.5))
        results["lai_mean"] = float(np.nanmean(lai))

    for k in results:
        if np.isnan(results[k]) or np.isinf(results[k]):
            results[k] = 0.0

    return results


def compute_sar_features(vv: np.ndarray, vh: np.ndarray) -> Dict[str, float]:
    vv_mean = float(np.nanmean(vv))
    vh_mean = float(np.nanmean(vh))
    vh_vv_ratio = vh_mean / (vv_mean + 1e-10)
    rvi = vh_mean / (vv_mean + vh_mean + 1e-10)
    vh_vv_std = float(np.nanstd(vh / (vv + 1e-10)))
    return {
        "vv_mean": vv_mean,
        "vh_mean": vh_mean,
        "vh_vv_ratio": vh_vv_ratio,
        "rvi": rvi,
        "vh_vv_std": vh_vv_std,
    }


def compute_texture_features(band: np.ndarray) -> Dict[str, float]:
    try:
        from skimage.feature import graycomatrix, graycoprops
    except ImportError:
        return {"texture_contrast": 0.0, "texture_dissimilarity": 0.0, "texture_homogeneity": 0.0}
    try:
        band_norm = ((band - band.min()) / (band.max() - band.min() + 1e-10) * 255).astype(np.uint8)
        glcm = graycomatrix(band_norm, distances=[1], angles=[0], symmetric=True, normed=True)
        contrast = float(graycoprops(glcm, "contrast")[0, 0])
        dissimilarity = float(graycoprops(glcm, "dissimilarity")[0, 0])
        homogeneity = float(graycoprops(glcm, "homogeneity")[0, 0])
        return {"texture_contrast": contrast, "texture_dissimilarity": dissimilarity, "texture_homogeneity": homogeneity}
    except Exception:
        return {"texture_contrast": 0.0, "texture_dissimilarity": 0.0, "texture_homogeneity": 0.0}


def compute_temporal_features(ts_df: pd.DataFrame, value_col: str = "ndvi") -> Dict[str, float]:
    if ts_df.empty or len(ts_df) < 2:
        return {f"{value_col}_slope": 0.0, f"{value_col}_max_time": 0.0}
    try:
        ts = ts_df.sort_values("date")[value_col].values
        x = np.linspace(0, 1, len(ts))
        slope = np.polyfit(x, ts, 1)[0]
        max_idx = np.argmax(ts) / len(ts)
        return {f"{value_col}_slope": float(slope), f"{value_col}_max_time": float(max_idx)}
    except Exception:
        return {f"{value_col}_slope": 0.0, f"{value_col}_max_time": 0.0}


class FeatureEngine:
    def __init__(self):
        self._fitted = False
        self.feature_cols = []

    def fit(self, df: pd.DataFrame, target_col: Optional[str] = None):
        exclude = {"field_id", "crop_type", "growth_stage", "stress_level",
                    "season", "year", "lat", "lon", "date", target_col} if target_col else set()
        self.feature_cols = [c for c in df.columns if c not in exclude]
        self._fitted = True
        return self

    def transform(self, df: pd.DataFrame) -> np.ndarray:
        if not self._fitted:
            raise RuntimeError("FeatureEngine must be fitted before transform")
        missing = set(self.feature_cols) - set(df.columns)
        for col in missing:
            df[col] = 0.0
        return df[self.feature_cols].values

    def fit_transform(self, df: pd.DataFrame, target_col: Optional[str] = None) -> np.ndarray:
        self.fit(df, target_col)
        return self.transform(df)
