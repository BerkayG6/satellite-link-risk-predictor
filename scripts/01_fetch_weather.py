import os
import time
from datetime import date, timedelta
import requests
import pandas as pd

ANKARA_LAT = 39.9334
ANKARA_LON = 32.8597

HOURLY_VARS = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "cloud_cover",
]

CACHE_PATH = "data/cache/last_success_raw.csv"
OUT_PATH = "data/raw/raw_weather.csv"


def ensure_dirs():
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/cache", exist_ok=True)


def fetch_open_meteo_hourly_archive(lat: float, lon: float, start: str, end: str) -> pd.DataFrame:
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "hourly": ",".join(HOURLY_VARS),
        "timezone": "Europe/Istanbul",
    }

    last_err = None
    for attempt in range(3):
        try:
            r = requests.get(url, params=params, timeout=30)
            r.raise_for_status()
            data = r.json()

            hourly = data.get("hourly", {})
            times = hourly.get("time", [])
            if not times:
                raise RuntimeError("API boş veri döndürdü. 'hourly.time' yok.")

            df = pd.DataFrame({"timestamp": times})
            for v in HOURLY_VARS:
                df[v] = hourly.get(v)

            df["lat"] = lat
            df["lon"] = lon
            return df

        except Exception as e:
            last_err = e
            print(f"[WARN] attempt={attempt+1} fetch failed: {e}")
            time.sleep(1.5 * (attempt + 1))

    raise RuntimeError(f"Fetch başarısız: {last_err}")


def main():
    ensure_dirs()

    today = date.today()

    # Historical API: son günlerde gecikme var -> end_date'i bugün-5 yapıyoruz (güvenli)
    safe_end = today - timedelta(days=5)

    # Son 7 günü almak istiyoruz ama safe_end'e göre ayarlıyoruz
    start = safe_end - timedelta(days=7)

    start_s = start.isoformat()
    end_s = safe_end.isoformat()

    print(f"[INFO] Using archive window: {start_s} -> {end_s}")

    try:
        df = fetch_open_meteo_hourly_archive(ANKARA_LAT, ANKARA_LON, start_s, end_s)
        df = df.dropna(subset=["temperature_2m", "relative_humidity_2m"], how="any")

        df.to_csv(OUT_PATH, index=False)
        df.to_csv(CACHE_PATH, index=False)
        print(f"[OK] Wrote {len(df)} rows -> {OUT_PATH}")

    except Exception as e:
        print(f"[ERROR] {e}")
        # cache fallback
        try:
            cached = pd.read_csv(CACHE_PATH)
            cached.to_csv(OUT_PATH, index=False)
            print(f"[OK] Used cache -> {OUT_PATH} (rows={len(cached)})")
        except Exception as e2:
            raise RuntimeError(f"Cache de yok/okunamadı: {e2}")


if __name__ == "__main__":
    main()
