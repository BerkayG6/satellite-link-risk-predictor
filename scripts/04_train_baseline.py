import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.ensemble import RandomForestClassifier


IN_PATH = "data/processed/labeled_dataset.csv"
MODEL_PATH = "models/rf_baseline.joblib"


def ensure_dirs():
    os.makedirs("models", exist_ok=True)


def main():
    ensure_dirs()
    df = pd.read_csv(IN_PATH)

    # ---- Features / Target ----
    # SRS'teki core alanlar + ürettiğimiz feature'lar:
    feature_cols = [
        "temperature_2m",
        "relative_humidity_2m",
        "precipitation",
        "wind_speed_10m",
        "cloud_cover",
        "hour_sin",
        "hour_cos",
        "humidity_x_band",
        "precip_x_band",
        "wind_x_band",
        #"weather_severity_score",
    ]

    # Güvenlik: eksik kolon var mı?
    missing = [c for c in feature_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Eksik feature kolonları: {missing}")

    X = df[feature_cols].fillna(0)
    y = df["risk_class"].astype(int)  # 0/1/2

    # Stratify ile sınıf oranlarını koru
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    # ---- Model ----
    # Baseline: RandomForest (SRS baseline örneği) :contentReference[oaicite:2]{index=2}
    clf = RandomForestClassifier(
        n_estimators=300,
        random_state=42,
        class_weight="balanced_subsample",
        n_jobs=-1,
    )

    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)

    # ---- Metrics (SRS: accuracy + F1 + confusion matrix) :contentReference[oaicite:3]{index=3} ----
    print("\n[CONFUSION MATRIX]")
    print(confusion_matrix(y_test, preds))

    print("\n[CLASSIFICATION REPORT]")
    # 0/1/2 -> Low/Medium/High
    target_names = ["Low", "Medium", "High"]
    print(classification_report(y_test, preds, target_names=target_names, digits=4))

    # ---- Save model ----
    joblib.dump(
        {
            "model": clf,
            "feature_cols": feature_cols,
            "label_map": {0: "Low", 1: "Medium", 2: "High"},
        },
        MODEL_PATH,
    )
    print(f"\n[OK] Saved model -> {MODEL_PATH}")


if __name__ == "__main__":
    main()
