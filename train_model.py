import json
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

DATA_PATH = os.path.join("data", "student_performance.csv")
MODEL_DIR = "model"
MODEL_PATH = os.path.join(MODEL_DIR, "student_model.pkl")
METRICS_PATH = os.path.join(MODEL_DIR, "model_metrics.json")

FEATURES = [
    "study_hours",
    "attendance",
    "previous_score",
    "assignments_completed",
    "sleep_hours",
    "extracurricular",
]
TARGET = "final_score"


def generate_dataset(path):
    """Create a realistic 500-student synthetic dataset if CSV is missing."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.random.seed(42)
    n = 500

    study_hours = np.round(np.random.uniform(0.5, 10.0, n), 1)
    attendance = np.round(np.random.uniform(45.0, 100.0, n), 1)
    previous_score = np.round(np.random.uniform(35.0, 98.0, n), 1)
    assignments_completed = np.round(np.random.uniform(30.0, 100.0, n), 1)
    sleep_hours = np.round(np.random.uniform(4.5, 9.5, n), 1)
    extracurricular = np.random.choice([0, 1], size=n, p=[0.45, 0.55])

    # Optimal sleep effect centered around 7.5 hours + small random noise
    sleep_effect = -1.2 * (sleep_hours - 7.5) ** 2 + 4.0
    noise = np.random.normal(0, 3.2, n)

    raw_score = (
        0.42 * previous_score
        + 2.8 * study_hours
        + 0.22 * attendance
        + 0.16 * assignments_completed
        + sleep_effect
        + 1.8 * extracurricular
        + noise
        - 8.0
    )
    final_score = np.round(np.clip(raw_score, 0, 100), 1)

    df = pd.DataFrame({
        "study_hours": study_hours,
        "attendance": attendance,
        "previous_score": previous_score,
        "assignments_completed": assignments_completed,
        "sleep_hours": sleep_hours,
        "extracurricular": extracurricular,
        "final_score": final_score,
    })
    df.to_csv(path, index=False)
    print(f"Generated dataset: {path} ({len(df)} rows)")
    return df


def train():
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
        print(f"Loaded existing dataset: {DATA_PATH} ({len(df)} rows)")
    else:
        df = generate_dataset(DATA_PATH)

    X = df[FEATURES]
    y = df[TARGET]

    # 80% training data, 20% testing data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=150, random_state=42),
    }

    best_name = None
    best_model = None
    best_r2 = -float("inf")
    results = {}

    for name, model in models.items():
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        r2 = r2_score(y_test, preds)
        mae = mean_absolute_error(y_test, preds)
        rmse = float(np.sqrt(mean_squared_error(y_test, preds)))

        results[name] = {
            "r2_score": round(r2, 4),
            "mae": round(mae, 2),
            "rmse": round(rmse, 2),
        }

        if r2 > best_r2:
            best_r2 = r2
            best_name = name
            best_model = model

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(best_model, MODEL_PATH)

    summary = {
        "best_model": best_name,
        "features": FEATURES,
        "dataset_rows": len(df),
        "metrics": results,
    }
    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"\nTraining complete! Best model: {best_name}")
    print(json.dumps(summary["metrics"], indent=2))
    print(f"Saved model to: {MODEL_PATH}")
    print(f"Saved metrics to: {METRICS_PATH}")

    # Quick sanity check using the saved model on your 3 Day 1 presets
    loaded_model = joblib.load(MODEL_PATH)
    samples = pd.DataFrame([
        {
            "study_hours": 7.5,
            "attendance": 94,
            "previous_score": 88,
            "assignments_completed": 95,
            "sleep_hours": 7.5,
            "extracurricular": 1,
        },
        {
            "study_hours": 4.0,
            "attendance": 76,
            "previous_score": 68,
            "assignments_completed": 72,
            "sleep_hours": 7.0,
            "extracurricular": 1,
        },
        {
            "study_hours": 1.5,
            "attendance": 52,
            "previous_score": 45,
            "assignments_completed": 40,
            "sleep_hours": 5.0,
            "extracurricular": 0,
        },
    ])
    preds = np.round(np.clip(loaded_model.predict(samples), 0, 100), 1)
    print("\nQuick test predictions (loaded from .pkl):")
    for label, score in zip(["High Performer", "Average Student", "At-Risk Student"], preds):
        print(f"  {label}: {score}%")


if __name__ == "__main__":
    train()

