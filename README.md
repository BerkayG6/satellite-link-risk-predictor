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
