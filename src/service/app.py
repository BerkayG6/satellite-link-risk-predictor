from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import joblib
import pandas as pd
import numpy as np
from datetime import datetime
import requests
from fastapi.middleware.cors import CORSMiddleware
MODEL_PATH = "models/rf_baseline.joblib"

app = FastAPI(title="Satellite Link Risk API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # DEV için en kolay (sonra kısıtlarız)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---- Pydantic modelleri (API input/output şeması) ----
class PredictRequest(BaseModel):
    temperature_2m: float
    relative_humidity_2m: float
    precipitation: float
    wind_speed_10m: float
    cloud_cover: float

    # optional: timestamp hour feature’ları için (yoksa 0 kabul edeceğiz)
    hour_sin: Optional[float] = 0.0
    hour_cos: Optional[float] = 0.0

    # band feature’ları (biz Ku ile ürettik; kullanıcı girmezse Ku kabul edeceğiz)
    frequency_band: Optional[str] = "Ku"


class PredictResponse(BaseModel):
    risk_level: str
    risk_probability: float
    top_factors: List[str]


# ---- Modeli yükle (uygulama başlarken) ----
model_bundle = None

def band_to_multiplier(band: str) -> float:
    return 1.0 if (band or "").strip().lower() == "ku" else 1.35

@app.on_event("startup")
def load_model():
    global model_bundle
    try:
        model_bundle = joblib.load(MODEL_PATH)
    except Exception as e:
        model_bundle = None
        print(f"[ERROR] Model yüklenemedi: {e}")


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model_bundle is not None}


@app.get("/model-info")
def model_info():
    if model_bundle is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    model = model_bundle["model"]
    return {
        "model_type": type(model).__name__,
        "n_features": len(model_bundle["feature_cols"]),
        "features": model_bundle["feature_cols"],
        "labels": model_bundle["label_map"],
    }


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    if model_bundle is None:
        raise HTTPException(status_code=500, detail="Model not loaded")

    model = model_bundle["model"]
    feature_cols = model_bundle["feature_cols"]
    label_map = model_bundle["label_map"]  # {0:"Low",1:"Medium",2:"High"}

    # ---- request -> feature engineering (servis tarafında) ----
    m = band_to_multiplier(req.frequency_band)

    # Eğitimde kullandığımız feature set’e göre satır oluşturuyoruz.
    # severity_score'u çıkarmıştık, o yok.
    row = {
        "temperature_2m": req.temperature_2m,
        "relative_humidity_2m": req.relative_humidity_2m,
        "precipitation": req.precipitation,
        "wind_speed_10m": req.wind_speed_10m,
        "cloud_cover": req.cloud_cover,
        "hour_sin": req.hour_sin or 0.0,
        "hour_cos": req.hour_cos or 0.0,
        "humidity_x_band": (req.relative_humidity_2m) * m,
        "precip_x_band": (req.precipitation) * m,
        "wind_x_band": (req.wind_speed_10m) * m,
    }

    X = pd.DataFrame([row])

    # Feature sırasını eğitimdeki sırayla aynı yap
    missing = [c for c in feature_cols if c not in X.columns]
    if missing:
        raise HTTPException(status_code=400, detail=f"Missing features after FE: {missing}")

    X = X[feature_cols].fillna(0)

    # ---- tahmin ----
    pred_class = int(model.predict(X)[0])

    # Olasılık: RandomForest predict_proba veriyor
    proba = model.predict_proba(X)[0]
    risk_probability = float(np.max(proba))
    risk_level = label_map[pred_class]

    # ---- top_factors: feature importance'tan ilk 3 ----
    # RandomForestClassifier -> feature_importances_
    try:
        importances = model.feature_importances_
        top_idx = np.argsort(importances)[::-1][:3]
        top_factors = [feature_cols[i] for i in top_idx]
    except Exception:
        top_factors = []

    return PredictResponse(
        risk_level=risk_level,
        risk_probability=risk_probability,
        top_factors=top_factors,
    )
# Forecast için aynı hourly alanlar
FORECAST_HOURLY_VARS = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "cloud_cover",
]

LAT = 39.9334
LON = 32.8597
TZ = "Europe/Istanbul"


def fetch_forecast_next_24h(lat: float, lon: float) -> pd.DataFrame:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(FORECAST_HOURLY_VARS),
        "timezone": TZ,
        "forecast_days": 2,
    }
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()

    hourly = data["hourly"]
    df = pd.DataFrame({"timestamp": hourly["time"]})
    for v in FORECAST_HOURLY_VARS:
        df[v] = hourly[v]

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    now = pd.Timestamp.now(tz=TZ).tz_localize(None)
    df = df[df["timestamp"] >= now].head(24).reset_index(drop=True)
    return df


@app.get("/forecast-24h")
def forecast_24h(band: str = "Ku"):
    """
    band: Ku veya Ka
    çıktı: önümüzdeki 24 saat için risk_level ve risk_probability listesi
    """
    if model_bundle is None:
        raise HTTPException(status_code=500, detail="Model not loaded")

    model = model_bundle["model"]
    feature_cols = model_bundle["feature_cols"]
    label_map = model_bundle["label_map"]

    df = fetch_forecast_next_24h(LAT, LON)

    # feature engineering (servis tarafında)
    m = band_to_multiplier(band)

    hour = df["timestamp"].dt.hour.astype(float)
    df["hour_sin"] = np.sin(2 * np.pi * hour / 24.0)
    df["hour_cos"] = np.cos(2 * np.pi * hour / 24.0)

    df["humidity_x_band"] = df["relative_humidity_2m"].fillna(0) * m
    df["precip_x_band"] = df["precipitation"].fillna(0) * m
    df["wind_x_band"] = df["wind_speed_10m"].fillna(0) * m

    X = df[feature_cols].fillna(0)

    proba = model.predict_proba(X)
    pred = model.predict(X).astype(int)

    out = []
    for i in range(len(df)):
        out.append({
            "timestamp": df.loc[i, "timestamp"].strftime("%Y-%m-%d %H:%M:%S"),
            "band": band,
            "risk_level": label_map[int(pred[i])],
            "risk_probability": float(np.max(proba[i])),
            # (İstersen hava değerlerini de ekledim, dashboard için faydalı)
            "temperature_2m": float(df.loc[i, "temperature_2m"]),
            "relative_humidity_2m": float(df.loc[i, "relative_humidity_2m"]),
            "precipitation": float(df.loc[i, "precipitation"]),
            "wind_speed_10m": float(df.loc[i, "wind_speed_10m"]),
            "cloud_cover": float(df.loc[i, "cloud_cover"]),
        })

    return out