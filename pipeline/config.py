CROP_TYPES = ["Rice", "Wheat", "Cotton", "Soybean", "Maize"]

GROWTH_STAGES = ["Seedling", "Vegetative", "Flowering", "Maturity"]

STRESS_LEVELS = ["Healthy", "Mild Stress", "Moderate Stress", "Severe Stress"]

SENTINEL2_BANDS = ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B9", "B11", "B12"]

SENTINEL1_BANDS = ["VV", "VH"]

LANDSAT_BANDS = [
    "SR_B1", "SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B6", "SR_B7",
    "ST_B10",
]

FEATURE_COLS = [
    "ndvi_mean", "ndvi_std", "ndvi_min", "ndvi_max",
    "evi_mean", "evi_std",
    "ndwi_mean", "ndwi_std",
    "savi_mean", "savi_std",
    "lai_mean",
    "gci_mean",
    "ndre_mean",
    "nbr_mean",
    "msavi_mean",
    "vv_mean", "vh_mean", "vh_vv_ratio", "rvi",
    "vh_vv_std",
    "b2_mean", "b3_mean", "b4_mean", "b8_mean",
    "b11_mean", "b12_mean",
    "ndvi_slope", "ndvi_max_time",
    "evi_slope",
    "ndwi_slope",
    "texture_contrast", "texture_dissimilarity", "texture_homogeneity",
    "temperature_mean",
]

CROP_WATER_REQUIREMENTS = {
    "Wheat": {"Seedling": 15, "Vegetative": 30, "Flowering": 40, "Maturity": 20},
    "Rice": {"Seedling": 20, "Vegetative": 40, "Flowering": 50, "Maturity": 25},
    "Maize": {"Seedling": 18, "Vegetative": 35, "Flowering": 45, "Maturity": 22},
    "Soybean": {"Seedling": 12, "Vegetative": 28, "Flowering": 35, "Maturity": 18},
    "Cotton": {"Seedling": 10, "Vegetative": 25, "Flowering": 38, "Maturity": 15},
}

CROP_DEFAULTS = {"Wheat": 25, "Rice": 35, "Maize": 30, "Soybean": 25, "Cotton": 22}

IRRIGATION_THRESHOLDS = {"low": 5.0, "moderate": 20.0}
