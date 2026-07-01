import os
import numpy as np
import pandas as pd
from typing import Optional, List, Tuple
from .config import CROP_TYPES, GROWTH_STAGES, STRESS_LEVELS, SENTINEL2_BANDS, SENTINEL1_BANDS


class SICKLEDataset:
    """Loader for SICKLE-format India agricultural satellite dataset.

    Expected directory structure:
    sickle_root/
        train/
            fields.csv          # field_id, lat, lon, crop_type, growth_stage, stress_level
            time_series.csv     # field_id, date, ndvi, evi, ndwi, savi, lai, vv, vh, moisture
        test/
            fields.csv
            time_series.csv
    """

    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        self.train_fields = None
        self.train_ts = None
        self.test_fields = None
        self.test_ts = None

    def load(self) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        train_f = os.path.join(self.root_dir, "train", "fields.csv")
        train_t = os.path.join(self.root_dir, "train", "time_series.csv")
        test_f = os.path.join(self.root_dir, "test", "fields.csv")
        test_t = os.path.join(self.root_dir, "test", "time_series.csv")

        self.train_fields = pd.read_csv(train_f) if os.path.exists(train_f) else pd.DataFrame()
        self.train_ts = pd.read_csv(train_t) if os.path.exists(train_t) else pd.DataFrame()
        self.test_fields = pd.read_csv(test_f) if os.path.exists(test_f) else pd.DataFrame()
        self.test_ts = pd.read_csv(test_t) if os.path.exists(test_t) else pd.DataFrame()

        return self.train_fields, self.train_ts, self.test_fields, self.test_ts

    def get_field_time_series(self, field_id: int, split: str = "train") -> pd.DataFrame:
        ts = self.train_ts if split == "train" else self.test_ts
        if ts.empty:
            return pd.DataFrame()
        return ts[ts["field_id"] == field_id].sort_values("date")

    def get_field_info(self, field_id: int, split: str = "train") -> dict:
        fields = self.train_fields if split == "train" else self.test_fields
        if fields.empty:
            return {}
        row = fields[fields["field_id"] == field_id]
        if row.empty:
            return {}
        return row.iloc[0].to_dict()


class Sentinel2Loader:
    """Load Sentinel-2 imagery (real or simulated)."""

    @staticmethod
    def load_bands(tiff_path: str) -> Optional[dict]:
        try:
            import rasterio
            bands = {}
            with rasterio.open(tiff_path) as src:
                for i in range(1, src.count + 1):
                    bands[f"B{i}"] = src.read(i)
            return bands
        except ImportError:
            return None
        except Exception:
            return None

    @staticmethod
    def simulate_bands(num_pixels: int = 1000) -> pd.DataFrame:
        np.random.seed(42)
        data = {
            "B2": np.random.normal(0.05, 0.02, num_pixels).clip(0, 0.2),
            "B3": np.random.normal(0.08, 0.03, num_pixels).clip(0, 0.3),
            "B4": np.random.normal(0.06, 0.04, num_pixels).clip(0, 0.3),
            "B5": np.random.normal(0.1, 0.04, num_pixels).clip(0, 0.4),
            "B6": np.random.normal(0.15, 0.05, num_pixels).clip(0, 0.5),
            "B7": np.random.normal(0.2, 0.06, num_pixels).clip(0, 0.6),
            "B8": np.random.normal(0.25, 0.08, num_pixels).clip(0, 0.7),
            "B8A": np.random.normal(0.2, 0.06, num_pixels).clip(0, 0.6),
            "B11": np.random.normal(0.15, 0.05, num_pixels).clip(0, 0.5),
            "B12": np.random.normal(0.1, 0.04, num_pixels).clip(0, 0.4),
        }
        return pd.DataFrame(data)


class Sentinel1Loader:
    """Load Sentinel-1 SAR imagery."""

    @staticmethod
    def load_sar(tiff_path: str) -> Optional[dict]:
        try:
            import rasterio
            bands = {}
            with rasterio.open(tiff_path) as src:
                desc = src.descriptions
                for i in range(1, src.count + 1):
                    name = desc[i - 1] if desc else f"B{i}"
                    bands[name] = src.read(i)
            return bands
        except ImportError:
            return None
        except Exception:
            return None

    @staticmethod
    def simulate_sar(num_pixels: int = 1000) -> pd.DataFrame:
        np.random.seed(42)
        data = {
            "VV": np.random.exponential(0.1, num_pixels).clip(0, 0.5),
            "VH": np.random.exponential(0.05, num_pixels).clip(0, 0.3),
        }
        return pd.DataFrame(data)


class LandsatLoader:
    """Load Landsat-8/9 imagery."""

    @staticmethod
    def load_bands(tiff_path: str) -> Optional[dict]:
        try:
            import rasterio
            bands = {}
            with rasterio.open(tiff_path) as src:
                for i in range(1, src.count + 1):
                    bands[f"SR_B{i}"] = src.read(i)
            return bands
        except ImportError:
            return None
        except Exception:
            return None

    @staticmethod
    def simulate_bands(num_pixels: int = 1000) -> pd.DataFrame:
        np.random.seed(42)
        data = {
            "SR_B1": np.random.normal(0.05, 0.02, num_pixels).clip(0, 0.2),
            "SR_B2": np.random.normal(0.06, 0.02, num_pixels).clip(0, 0.25),
            "SR_B3": np.random.normal(0.08, 0.03, num_pixels).clip(0, 0.3),
            "SR_B4": np.random.normal(0.06, 0.04, num_pixels).clip(0, 0.3),
            "SR_B5": np.random.normal(0.25, 0.08, num_pixels).clip(0, 0.7),
            "SR_B6": np.random.normal(0.2, 0.06, num_pixels).clip(0, 0.6),
            "SR_B7": np.random.normal(0.15, 0.05, num_pixels).clip(0, 0.5),
            "ST_B10": np.random.normal(300, 10, num_pixels),
        }
        return pd.DataFrame(data)


def generate_training_data(
    num_fields: int = 1000,
    time_steps: int = 20,
    output_dir: str = "data/training",
    seed: int = 42,
) -> Tuple[str, str]:
    os.makedirs(f"{output_dir}/train", exist_ok=True)
    os.makedirs(f"{output_dir}/test", exist_ok=True)
    np.random.seed(seed)

    n_train = int(num_fields * 0.7)
    n_test = num_fields - n_train

    for split_name, n in [("train", n_train), ("test", n_test)]:
        fields_list = []
        ts_list = []

        for field_id in range(n):
            crop = np.random.choice(CROP_TYPES)
            stage = np.random.choice(GROWTH_STAGES)
            stress = np.random.choice(STRESS_LEVELS, p=[0.4, 0.25, 0.2, 0.15])
            lat = 28.0 + np.random.random() * 4.0
            lon = 77.0 + np.random.random() * 4.0

            fields_list.append({
                "field_id": field_id,
                "lat": round(lat, 4),
                "lon": round(lon, 4),
                "crop_type": crop,
                "growth_stage": stage,
                "stress_level": stress,
                "season": np.random.choice(["Kharif", "Rabi"]),
                "year": 2024,
            })

            base_ndvi = {"Rice": 0.5, "Wheat": 0.45, "Cotton": 0.55, "Soybean": 0.6, "Maize": 0.5}[crop]
            for t in range(time_steps):
                noise = np.random.normal(0, 0.05)
                ndvi_t = base_ndvi + 0.3 * np.sin(t / time_steps * np.pi) + noise
                ndvi_t = float(np.clip(ndvi_t, 0.05, 0.95))
                moisture_t = float(np.clip(20 + 30 * np.random.random() + 10 * np.sin(t / time_steps * 2 * np.pi), 5, 95))
                vv_t = float(np.clip(np.random.exponential(0.1), 0.01, 0.5))
                vh_t = float(np.clip(np.random.exponential(0.05), 0.01, 0.3))

                ts_list.append({
                    "field_id": field_id,
                    "date": f"2024-{(t % 12) + 1:02d}-{(t % 28) + 1:02d}",
                    "ndvi": round(ndvi_t, 4),
                    "evi": round(2.5 * (ndvi_t - 0.1) / (1.0 + 6.0 * 0.1 - 7.5 * 0.05 + 1.0), 4),
                    "ndwi": round((0.3 - ndvi_t) / (0.3 + ndvi_t + 1e-10), 4),
                    "savi": round(((ndvi_t - 0.1) / (ndvi_t + 0.1 + 0.5)) * 1.5, 4),
                    "lai": round(0.57 * np.exp(2.33 * ndvi_t), 3),
                    "gci": round((0.08 - 0.06) / 0.06, 4),
                    "ndre": round((ndvi_t - 0.05) / (ndvi_t + 0.05 + 1e-10), 4),
                    "nbr": round((0.25 - 0.15) / (0.25 + 0.15 + 1e-10), 4),
                    "msavi": round(0.5 * (2 * ndvi_t + 1 - np.sqrt((2 * ndvi_t + 1) ** 2 - 8 * (ndvi_t - 0.1))), 4),
                    "vv": round(vv_t, 4),
                    "vh": round(vh_t, 4),
                    "moisture": round(moisture_t, 2),
                    "temperature": round(25 + 10 * np.sin(t / time_steps * 2 * np.pi) + np.random.normal(0, 2), 1),
                })

        df_fields = pd.DataFrame(fields_list)
        df_ts = pd.DataFrame(ts_list)

        fields_path = f"{output_dir}/{split_name}/fields.csv"
        ts_path = f"{output_dir}/{split_name}/time_series.csv"
        df_fields.to_csv(fields_path, index=False)
        df_ts.to_csv(ts_path, index=False)

    return f"{output_dir}/train/fields.csv", f"{output_dir}/train/time_series.csv"


def load_training_csv(fields_path: str, ts_path: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    df_fields = pd.read_csv(fields_path) if os.path.exists(fields_path) else pd.DataFrame()
    df_ts = pd.read_csv(ts_path) if os.path.exists(ts_path) else pd.DataFrame()
    return df_fields, df_ts


def prepare_features(df_fields: pd.DataFrame, df_ts: pd.DataFrame) -> pd.DataFrame:
    if df_fields.empty or df_ts.empty:
        return pd.DataFrame()

    ts_agg = df_ts.groupby("field_id").agg({
        "ndvi": ["mean", "std", "min", "max"],
        "evi": ["mean", "std"],
        "ndwi": ["mean", "std"],
        "savi": ["mean", "std"],
        "lai": "mean",
        "gci": "mean",
        "ndre": "mean",
        "nbr": "mean",
        "msavi": "mean",
        "vv": "mean",
        "vh": "mean",
        "moisture": "mean",
        "temperature": "mean",
    })
    ts_agg.columns = [f"{col[0]}_{col[1]}" for col in ts_agg.columns]
    ts_agg = ts_agg.reset_index()

    ts_agg["vh_vv_ratio"] = ts_agg["vh_mean"] / (ts_agg["vv_mean"] + 1e-10)
    ts_agg["rvi"] = ts_agg["vh_mean"] / (ts_agg["vv_mean"] + ts_agg["vh_mean"] + 1e-10)

    df_features = df_fields.merge(ts_agg, on="field_id", how="left")

    return df_features
