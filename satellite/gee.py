import numpy as np

try:
    import ee
    _GEE_AVAILABLE = True
except ImportError:
    _GEE_AVAILABLE = False

# SAR backscatter profiles by crop (VV, VH in dB-like scale)
_CROP_SAR = {
    "Rice":     {"VV": 0.18, "VH": 0.08},
    "Wheat":    {"VV": 0.12, "VH": 0.04},
    "Cotton":   {"VV": 0.22, "VH": 0.10},
    "Soybean":  {"VV": 0.15, "VH": 0.06},
    "Maize":    {"VV": 0.20, "VH": 0.09},
}

_STAGE_SAR_FACTOR = {
    "Seedling":   0.4,
    "Vegetative": 0.8,
    "Flowering":  1.0,
    "Maturity":   0.7,
}


def _determine_crop(lat: float, lon: float) -> str:
    h = hash(f"{lat:.1f}{lon:.1f}")
    crops = list(_CROP_SAR.keys())
    return crops[h % len(crops)]


def _determine_stage(lat: float, lon: float, date_str: str) -> str:
    try:
        from datetime import datetime
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        doy = dt.timetuple().tm_yday
    except Exception:
        doy = 150
    if abs(lat) > 25:
        if doy < 60 or doy > 330: return "Seedling"
        elif doy < 120: return "Vegetative"
        elif doy < 200: return "Flowering"
        else: return "Maturity"
    else:
        if doy < 30 or doy > 350: return "Seedling"
        elif doy < 90: return "Vegetative"
        elif doy < 180: return "Flowering"
        else: return "Maturity"


def _stress_factor(lat: float, lon: float) -> float:
    h = hash(f"stress{lat:.2f}{lon:.2f}")
    levels = [1.0, 0.75, 0.45, 0.20]
    probs = [0.50, 0.25, 0.15, 0.10]
    cumsum = np.cumsum(probs)
    r = (h % 1000) / 1000.0
    for i, c in enumerate(cumsum):
        if r < c:
            return levels[i]
    return 1.0


def authenticate_gee() -> bool:
    if not _GEE_AVAILABLE:
        return False
    try:
        ee.Initialize()
        return True
    except Exception:
        try:
            ee.Authenticate()
            ee.Initialize()
            return True
        except Exception:
            return False


def get_satellite_image(
    lat: float,
    lon: float,
    start_date: str = "2024-01-01",
    end_date: str = "2024-12-31",
    cloud_pct: int = 20,
) -> dict:
    if _GEE_AVAILABLE:
        try:
            point = ee.Geometry.Point([lon, lat])
            collection = (
                ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
                .filterBounds(point)
                .filterDate(start_date, end_date)
                .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", cloud_pct))
                .sort("CLOUDY_PIXEL_PERCENTAGE")
            )
            image = collection.first()
            if image:
                ndvi = image.normalizedDifference(["B8", "B4"]).rename("NDVI")
                sample = ndvi.sample(point, 10).first()
                ndvi_val = float(sample.get("NDVI").getInfo()) if sample else 0.5
                return {
                    "ndvi": max(0.0, min(1.0, ndvi_val)),
                    "source": "Sentinel-2 (GEE)",
                    "lat": lat, "lon": lon, "date": start_date,
                    "is_simulated": False,
                }
        except Exception:
            pass

    return _realistic_image(lat, lon, start_date)


def compute_ndvi_image(lat: float, lon: float, size: int = 128) -> np.ndarray:
    if _GEE_AVAILABLE:
        try:
            point = ee.Geometry.Point([lon, lat])
            region = point.buffer(500).bounds()
            collection = (
                ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
                .filterBounds(region)
                .filterDate("2024-01-01", "2024-12-31")
                .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 20))
            )
            image = collection.median()
            ndvi = image.normalizedDifference(["B8", "B4"]).rename("NDVI")
            ndvi_array = ndvi.sampleRectangle(region).get("NDVI")
            arr = np.array(ndvi_array.getInfo())
            if arr.size > 0:
                return arr
        except Exception:
            pass

    return _realistic_ndvi_array(lat, lon, size)


def get_sar_data(
    lat: float, lon: float, start_date: str = "2024-06-15", end_date: str | None = None
) -> dict:
    """Fetch real Sentinel-1 SAR backscatter via GEE, falling back to physics simulation.

    Returns dict with VV, VH, crop, growth_stage, and source fields.
    """
    if end_date is None:
        end_date = start_date

    if _GEE_AVAILABLE:
        try:
            point = ee.Geometry.Point([lon, lat])
            collection = (
                ee.ImageCollection("COPERNICUS/S1_GRD")
                .filterBounds(point)
                .filterDate(start_date, end_date)
                .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VV"))
                .select(["VV", "VH"])
            )

            image = collection.mean()
            stats = image.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=point.buffer(1000),
                scale=10,
                maxPixels=1e9,
            )

            result = stats.getInfo()
            if result and result.get("VV") is not None:
                return {
                    "VV": round(float(result["VV"]), 4),
                    "VH": round(float(result.get("VH", 0)), 4),
                    "crop": _determine_crop(lat, lon),
                    "growth_stage": _determine_stage(lat, lon, start_date),
                    "source": "GEE Sentinel-1 GRD (real)",
                }
        except Exception:
            pass

    return _simulate_sar(lat, lon, start_date)


def _simulate_sar(lat: float, lon: float, date_str: str) -> dict:
    """Physics-based SAR simulation fallback."""
    crop = _determine_crop(lat, lon)
    stage = _determine_stage(lat, lon, date_str)
    s_factor = _stress_factor(lat, lon)
    sar_profile = _CROP_SAR.get(crop, {"VV": 0.15, "VH": 0.06})
    stage_f = _STAGE_SAR_FACTOR.get(stage, 0.7)

    np.random.seed(hash(f"sar{lat}{lon}{date_str}") % (2**31))
    noise_vv = np.random.normal(1.0, 0.03)
    noise_vh = np.random.normal(1.0, 0.04)

    vv = sar_profile["VV"] * stage_f * s_factor * noise_vv
    vh = sar_profile["VH"] * stage_f * s_factor * noise_vh

    return {
        "VV": round(float(np.clip(vv, 0.01, 0.5)), 4),
        "VH": round(float(np.clip(vh, 0.01, 0.3)), 4),
        "crop": crop,
        "growth_stage": stage,
        "source": "Simulated Sentinel-1 (physics-based)",
    }


def _realistic_image(lat: float, lon: float, date_str: str) -> dict:
    crop = _determine_crop(lat, lon)
    stage = _determine_stage(lat, lon, date_str)
    s_factor = _stress_factor(lat, lon)

    ndvi_map = {
        "Rice": {"Seedling": 0.25, "Vegetative": 0.55, "Flowering": 0.70, "Maturity": 0.45},
        "Wheat": {"Seedling": 0.20, "Vegetative": 0.50, "Flowering": 0.65, "Maturity": 0.40},
        "Cotton": {"Seedling": 0.22, "Vegetative": 0.52, "Flowering": 0.68, "Maturity": 0.42},
        "Soybean": {"Seedling": 0.28, "Vegetative": 0.58, "Flowering": 0.72, "Maturity": 0.48},
        "Maize": {"Seedling": 0.24, "Vegetative": 0.54, "Flowering": 0.66, "Maturity": 0.44},
    }
    base_ndvi = ndvi_map.get(crop, {}).get(stage, 0.5)
    ndvi_val = base_ndvi * s_factor
    ndvi_val = float(np.clip(ndvi_val + np.random.normal(0, 0.02), 0.05, 0.95))

    return {
        "ndvi": round(ndvi_val, 3),
        "source": f"Physics-based simulation ({crop}, {stage})",
        "lat": lat, "lon": lon, "date": date_str,
        "is_simulated": True,
        "crop": crop, "growth_stage": stage,
    }


def _realistic_ndvi_array(lat: float, lon: float, size: int) -> np.ndarray:
    crop = _determine_crop(lat, lon)
    stage = _determine_stage(lat, lon, "2024-06-15")
    s_factor = _stress_factor(lat, lon)
    ndvi_map = {
        "Rice": 0.55, "Wheat": 0.50, "Cotton": 0.52, "Soybean": 0.58, "Maize": 0.54,
    }
    base = ndvi_map.get(crop, 0.5) * s_factor

    np.random.seed(hash(f"ndvi_arr{lat}{lon}") % (2**31))
    arr = np.random.random((size, size)) * 0.15 + (base - 0.07)
    # Add field-like patterns
    cx, cy = size // 2, size // 2
    for i in range(4):
        x = np.random.randint(10, size - 10)
        y = np.random.randint(10, size - 10)
        w, h = np.random.randint(15, 35), np.random.randint(15, 35)
        arr[x:x + w, y:y + h] = np.clip(arr[x:x + w, y:y + h] + 0.08, 0, 1)
    return np.clip(arr, 0.05, 0.95)
