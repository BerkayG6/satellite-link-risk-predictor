import os
import numpy as np
import pandas as pd

IN_PATH = "data/raw/raw_weather.csv"
OUT_PATH = "data/processed/processed_features.csv"

BANDS = ["Ku", "Ka"]

def ensure_dirs():
    os.makedirs("data/processed", exist_ok=True)

def band_to_multiplier(band: str) -> float:
    return 1.0 if band.strip().lower() == "ku" else 1.35

def clip01(x):
    return np.clip(x, 0, 1)

def build_features_for_band(df_raw: pd.DataFrame, band: str) -> pd.DataFrame:
    df = df_raw.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["frequency_band"] = band

    hour = df["timestamp"].dt.hour.astype(float)
    df["hour_sin"] = np.sin(2 * np.pi * hour / 24.0)
    df["hour_cos"] = np.cos(2 * np.pi * hour / 24.0)

    m = band_to_multiplier(band)

    df["humidity_x_band"] = df["relative_humidity_2m"].fillna(0) * m
    df["precip_x_band"] = df["precipitation"].fillna(0) * m
    df["wind_x_band"] = df["wind_speed_10m"].fillna(0) * m

    precip_n = clip01(df["precipitation"].fillna(0) / 10.0)
    hum_n    = clip01(df["relative_humidity_2m"].fillna(0) / 100.0)
    wind_n   = clip01(df["wind_speed_10m"].fillna(0) / 20.0)
    cloud_n  = clip01(df["cloud_cover"].fillna(0) / 100.0)

    df["weather_severity_score"] = (0.40 * precip_n + 0.25 * hum_n + 0.20 * wind_n + 0.15 * cloud_n) * m
    return df

def main():
    ensure_dirs()
    df_raw = pd.read_csv(IN_PATH)

    out = []
    for b in BANDS:
        out.append(build_features_for_band(df_raw, b))

    df_all = pd.concat(out, ignore_index=True)
    df_all.to_csv(OUT_PATH, index=False)

    print(f"[OK] Wrote {len(df_all)} rows -> {OUT_PATH}")
    print(df_all["frequency_band"].value_counts())

if __name__ == "__main__":
    main()
