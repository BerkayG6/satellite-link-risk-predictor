
---

```markdown
# Satellite Link Risk Predictor (Ku / Ka)

> **Predict satellite link degradation risks using meteorological data and machine learning.**

This project is a predictive system designed to estimate the risk of satellite link degradation caused by atmospheric conditions. It leverages machine learning to forecast risks for both **Ku** and **Ka** bands, providing real-time assessments and 24-hour forecasts via a REST API and an interactive Flutter dashboard.

---

## Motivation

Satellite communication links are heavily influenced by weather conditions.
* **Ka-band** links provide higher bandwidth but are significantly more sensitive to atmospheric attenuation (rain fade, cloud cover) than **Ku-band** links.
* This project explicitly models these differences to demonstrate how weather-driven risks can be predicted and visualized ahead of time, allowing for proactive link management.

## Features

* **Band-Aware Analysis:** Distinct risk modeling for Ku and Ka band sensitivities.
* **Real-Time Prediction:** Instant risk assessment based on current weather data.
* **24-Hour Forecasting:** Predictive timeline for the next day using meteorological forecasts.
* **Explainable AI:** Provides risk probability scores and identifying factors.
* **Interactive Dashboard:** A Flutter-based UI to compare Ku vs. Ka risks visually.
* **Alert System:** Visual indicators/banners for high-risk hours.

## 🛠 Tech Stack

### Backend & ML
* **Language:** Python
* **Framework:** FastAPI + Uvicorn
* **Machine Learning:** scikit-learn (RandomForest), pandas
* **Data Source:** Open-Meteo API (Live weather & forecasts)

### Frontend
* **Framework:** Flutter (Dart)
* **Platform:** Cross-platform (tested on Chrome/Web)

---

## Getting Started

Follow these instructions to run the project locally.

### 1. Backend Setup (FastAPI)

Navigate to the backend directory and set up the Python environment.

```bash
# Clone the repository (if applicable)
# git clone <repository-url>

cd sat-risk

# Create a virtual environment
python -m venv .venv

# Activate the virtual environment
# On Windows:
.\.venv\Scripts\activate
# On macOS/Linux:
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
python -m uvicorn src.service.app:app --reload

```

> The API will be available at:
> * **Health Check:** `http://127.0.0.1:8000/health`
> * **API Docs (Swagger UI):** `http://127.0.0.1:8000/docs`
> 
> 

### 2. Dashboard Setup (Flutter)

Open a new terminal and navigate to the dashboard directory.

```bash
cd sat_risk_dashboard

# Install dependencies
flutter pub get

# Run the application (Web)
flutter run -d chrome

```

---

## Usage & Output

Once both services are running, the dashboard will visualize the data:

* **Risk Levels:** Classified as `Low`, `Medium`, or `High`.
* **Probability Scores:** Confidence level of the degradation risk.
* **Timeline:** A 24-hour chart showing risk trends.
* **Comparison:** Toggle or side-by-side view of Ku vs. Ka band performance under the same weather conditions.

---

## Project Status

**Current State:** MVP Complete

### Future Improvements

* [ ] **Multi-city Support:** Allow users to select different geographical locations.
* [ ] **Advanced Models:** Experiment with LSTM or Transformers for time-series forecasting.
* [ ] **SLA Monitoring:** Automated alerting based on Service Level Agreement thresholds.

---

## License

This project is open-source and available under the MIT License.

```

