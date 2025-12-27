import os
import numpy as np
import pandas as pd

IN_PATH = "data/processed/processed_features.csv"
OUT_PATH = "data/processed/labeled_dataset.csv"

def ensure_dirs():
    os.makedirs("data/processed", exist_ok=True)

def sigmoid(x):
    return 1 / (1 + np.exp(-x))

def main():
    ensure_dirs()
    df = pd.read_csv(IN_PATH)

    # --- p(degradation) (prototip) ---
    # Mantık: weather_severity_score yükseldikçe p artsın.
    sev = df["weather_severity_score"].fillna(0).astype(float)

    # Seviyeyi ölçekleyip sigmoid'e sokuyoruz (prototip)
    z = 6.0 * (sev - 0.55)
    df["p_degradation"] = sigmoid(z)

    # --- Low / Medium / High (quantile tabanlı) ---
    # Hedef: Low ~%70, Medium ~%20, High ~%10
    q70 = df["p_degradation"].quantile(0.70)
    q90 = df["p_degradation"].quantile(0.90)

    def to_level(p):
        if p < q70:
            return "Low"
        elif p < q90:
            return "Medium"
        else:
            return "High"

    df["risk_level"] = df["p_degradation"].apply(to_level)

    mapping = {"Low": 0, "Medium": 1, "High": 2}
    df["risk_class"] = df["risk_level"].map(mapping).astype(int)

    df.to_csv(OUT_PATH, index=False)
    print(f"[OK] Wrote {len(df)} rows -> {OUT_PATH}")
    print(f"[INFO] thresholds: q70={q70:.4f}, q90={q90:.4f}")
    print(df["risk_level"].value_counts(dropna=False))

if __name__ == "__main__":
    main()
