# Satellite Link Risk Predictor (Ku / Ka)

This project predicts **satellite link degradation risk** using
meteorological data and machine learning.

It supports:
- **Ku vs Ka band sensitivity**
- **Current risk prediction**
- **24-hour ahead risk forecasting**
- **REST API (FastAPI)**
- **Interactive Flutter dashboard**

---

## Tech Stack
- Python (pandas, scikit-learn)
- FastAPI + Uvicorn
- RandomForest (baseline ML model)
- Open-Meteo API (weather & forecast)
- Flutter (dashboard)

---

## Features
- Band-aware feature engineering (Ku / Ka)
- Explainable predictions (risk probability & factors)
- 24-hour forecast risk estimation
- Ku–Ka comparison dashboard
- Alert banner for high-risk hours

---

## How to Run

### Backend (FastAPI)
```bash
cd sat-risk
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn src.service.app:app --reload

Check:
     http://127.0.0.1:8000/health
     http://127.0.0.1:8000/docs

Dashboard (Flutter)
    cd sat_risk_dashboard
    flutter pub get
    flutter run -d chrome

Example Output
    Risk level: Low / Medium / High
    Risk probability
    24h risk timeline
    Ku vs Ka band comparison

Motivation
    Ka band links are more sensitive to atmospheric conditions than Ku band.
    This project explicitly models that difference and demonstrates
    how weather-driven risk can be forecasted ahead of time.

Status
    MVP complete
    Possible extensions:
    Multi-city support
    Advanced models (LSTM / Transformers)
    SLA-based alerting