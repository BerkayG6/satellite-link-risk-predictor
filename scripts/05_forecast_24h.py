import os
import math
import requests
import pandas as pd
import numpy as np
import joblib
from datetime import datetime, timezone

LAT = 39.9334
LON = 32.8597
TZ = "Europe/Istanbul"

MODEL_PATH = "models/rf_baseline.joblib"
OUT_PATH = "data/processed/forecast_24h_risk.csv"

HOURLY_VARS = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "cloud_cover",
]

def ensure_dirs():
    os.makedirs("data/processed", exist_ok=True)

def band_to_multiplier(band: str) -> float:
    return 1.0 if (band or "").strip().lower() == "ku" else 1.35

def fetch_forecast_24h(lat: float, lon: float) -> pd.DataFrame:
    # Forecast API docs: hourly param + forecast_days, timezone :contentReference[oaicite:2]{index=2}
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(HOURLY_VARS),
        "timezone": TZ,
        "forecast_days": 2,   # 2 gün çekiyoruz, sonra ilk 24 saati alacağız
    }
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()

    hourly = data["hourly"]
    df = pd.DataFrame({"timestamp": hourly["time"]})
    for v in HOURLY_VARS:
        df[v] = hourly[v]

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    # Şu andan itibaren ilk 24 saat
    now = pd.Timestamp.now(tz=TZ).tz_localize(None)
    df = df[df["timestamp"] >= now].head(24).reset_index(drop=True)
    return df

def add_features(df: pd.DataFrame, band: str) -> pd.DataFrame:
    df = df.copy()
    m = band_to_multiplier(band)

    hour = df["timestamp"].dt.hour.astype(float)
    df["hour_sin"] = np.sin(2 * np.pi * hour / 24.0)
    df["hour_cos"] = np.cos(2 * np.pi * hour / 24.0)

    df["humidity_x_band"] = df["relative_humidity_2m"].fillna(0) * m
    df["precip_x_band"] = df["precipitation"].fillna(0) * m
    df["wind_x_band"] = df["wind_speed_10m"].fillna(0) * m
    df["frequency_band"] = band
    return df

def main(band="Ku"):
    ensure_dirs()

    bundle = joblib.load(MODEL_PATH)
    model = bundle["model"]
    feature_cols = bundle["feature_cols"]
    label_map = bundle["label_map"]

    df = fetch_forecast_24h(LAT, LON)
    df = add_features(df, band)

    X = df[feature_cols].fillna(0)
    proba = model.predict_proba(X)
    pred = model.predict(X).astype(int)

    df["risk_level"] = [label_map[int(c)] for c in pred]
    df["risk_probability"] = np.max(proba, axis=1)

    # Kaydet
    df[["timestamp", "frequency_band", "risk_level", "risk_probability"] + HOURLY_VARS].to_csv(OUT_PATH, index=False)
    print(f"[OK] Wrote 24h forecast risk -> {OUT_PATH}")
    print(df[["timestamp", "risk_level", "risk_probability"]].head(5))

if __name__ == "__main__":
    # Ku veya Ka yazabilirsin
    main(band="Ku")
