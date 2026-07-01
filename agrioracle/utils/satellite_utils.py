import numpy as np


def compute_ndvi(nir, red):
    nir = np.array(nir, dtype=float)
    red = np.array(red, dtype=float)
    denom = nir + red
    denom = np.where(denom == 0, 1e-6, denom)
    return (nir - red) / denom


def compute_evi(nir, red, blue, L=1, C1=6, C2=7.5, G=2.5):
    nir = np.array(nir, dtype=float)
    red = np.array(red, dtype=float)
    blue = np.array(blue, dtype=float)
    denom = nir + C1 * red - C2 * blue + L
    denom = np.where(denom == 0, 1e-6, denom)
    return G * (nir - red) / denom


def compute_ndwi(green, nir):
    green = np.array(green, dtype=float)
    nir = np.array(nir, dtype=float)
    denom = green + nir
    denom = np.where(denom == 0, 1e-6, denom)
    return (green - nir) / denom


def compute_savi(nir, red, L=0.5):
    nir = np.array(nir, dtype=float)
    red = np.array(red, dtype=float)
    denom = nir + red + L
    denom = np.where(denom == 0, 1e-6, denom)
    return ((nir - red) / denom) * (1 + L)


def generate_health_map_data(rows=20, cols=20, base_ndvi=0.6, seed=None):
    if seed is not None:
        np.random.seed(seed)
    grid = np.zeros((rows, cols))
    for i in range(rows):
        for j in range(cols):
            center_dist = np.sqrt((i - rows / 2) ** 2 + (j - cols / 2) ** 2) / (rows / 2)
            ndvi = base_ndvi - 0.3 * center_dist + np.random.normal(0, 0.05)
            grid[i, j] = np.clip(ndvi, 0.1, 0.9)
    return grid


def classify_health(ndvi_value):
    if ndvi_value >= 0.6:
        return "Healthy"
    elif ndvi_value >= 0.4:
        return "Moderate"
    elif ndvi_value >= 0.2:
        return "Stressed"
    else:
        return "Barren"
