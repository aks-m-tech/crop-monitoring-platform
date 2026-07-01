import numpy as np


def compute_ndvi(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
    """Normalized Difference Vegetation Index."""
    denom = nir + red
    denom = np.where(denom == 0, 1e-10, denom)
    return (nir - red) / denom


def compute_evi(nir: np.ndarray, red: np.ndarray, blue: np.ndarray) -> np.ndarray:
    """Enhanced Vegetation Index."""
    denom = nir + 6.0 * red - 7.5 * blue + 1.0
    denom = np.where(denom == 0, 1e-10, denom)
    return 2.5 * (nir - red) / denom


def compute_ndwi(green: np.ndarray, nir: np.ndarray) -> np.ndarray:
    """Normalized Difference Water Index."""
    denom = green + nir
    denom = np.where(denom == 0, 1e-10, denom)
    return (green - nir) / denom


def compute_savi(nir: np.ndarray, red: np.ndarray, L: float = 0.5) -> np.ndarray:
    """Soil Adjusted Vegetation Index."""
    denom = nir + red + L
    denom = np.where(denom == 0, 1e-10, denom)
    return ((nir - red) / denom) * (1.0 + L)


def compute_lai(ndvi: np.ndarray) -> np.ndarray:
    """Leaf Area Index approximated from NDVI."""
    return np.clip(0.57 * np.exp(2.33 * ndvi), 0, 15)
