

import json
import joblib
import numpy as np
import pandas as pd
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

MODEL_PATH = settings.BASE_DIR / "model" / "student_model.pkl"
METRICS_PATH = settings.BASE_DIR / "model" / "model_metrics.json"

FEATURES = [
    "study_hours",
    "attendance",
    "previous_score",
    "assignments_completed",
    "sleep_hours",
    "extracurricular",
]

_CACHED_MODEL = None


def get_model():
    """Load the trained .pkl model once and reuse it across requests."""
    global _CACHED_MODEL
    if _CACHED_MODEL is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Trained model not found. Run 'python train_model.py' first."
            )
        _CACHED_MODEL = joblib.load(MODEL_PATH)
    return _CACHED_MODEL


def load_metrics():
    """Read saved evaluation metrics from model/model_metrics.json."""
    if not METRICS_PATH.exists():
        return {
            "best_model": "Linear Regression",
            "dataset_rows": 500,
            "r2_score": "N/A",
            "mae": "N/A",
            "rmse": "N/A",
        }

    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    best_name = data.get("best_model", "Linear Regression")
    best_stats = data.get("metrics", {}).get(best_name, {})
    return {
        "best_model": best_name,
        "dataset_rows": data.get("dataset_rows", 500),
        "r2_score": best_stats.get("r2_score", "N/A"),
        "mae": best_stats.get("mae", "N/A"),
        "rmse": best_stats.get("rmse", "N/A"),
    }


def evaluate_performance(score):
    """Map predicted exam score (0-100) to grade, standing, and risk level."""
    if score >= 85:
        return "A+", "Excellent", "Low Risk", "green"
    if score >= 75:
        return "A", "Very Good", "Low Risk", "green"
    if score >= 65:
        return "B", "Good Standing", "Low Risk", "green"
    if score >= 50:
        return "C", "Needs Focus", "Moderate Risk", "orange"
    if score >= 40:
        return "D", "Below Average", "High Risk", "red"
    return "F", "At Risk — Immediate Support", "High Risk", "red"


def generate_recommendations(inputs, score):
    """Identify weak areas and produce actionable study advice."""
    tips = []

    if inputs["study_hours"] < 3.5:
        tips.append(
            "Increase focused daily study time to at least 4–5 hours using short 45-minute study blocks."
        )
    if inputs["attendance"] < 75:
        tips.append(
            "Attendance is below 75%. Aim for 85%+ class attendance to stay aligned with lectures and exam topics."
        )
    if inputs["assignments_completed"] < 70:
        tips.append(
            "Complete pending assignments consistently—coursework completion directly reinforces exam concepts."
        )
    if inputs["sleep_hours"] < 6.5:
        tips.append(
            "You are getting too little sleep. Aim for 7–8 hours per night to improve focus and memory retention."
        )
    elif inputs["sleep_hours"] > 9.0:
        tips.append(
            "Try balancing sleep closer to 7.5–8 hours to free up productive revision time."
        )
    if inputs["previous_score"] < 60:
        tips.append(
            "Review core foundational topics from earlier terms and solve past question papers weekly."
        )
    if inputs["extracurricular"] == 0 and score >= 70:
        tips.append(
            "Strong academics! Consider joining one club or activity to build a well-rounded profile."
        )

    if not tips:
        tips.append(
            "Your study habits are well-balanced. Keep practicing timed mock tests to push your score even higher."
        )

    return tips


def generate_what_if_tip(model, inputs, current_score):
    """Use the ML model to simulate a quick, realistic habit improvement."""
    if current_score >= 95:
        return "You are already near the top score range—maintain your current routine."

    improved = inputs.copy()
    action_text = ""

    if inputs["study_hours"] <= 8.0:
        improved["study_hours"] = round(min(inputs["study_hours"] + 1.5, 10.0), 1)
        action_text = "studying +1.5 hrs more per day"
    elif inputs["attendance"] < 90:
        improved["attendance"] = round(min(inputs["attendance"] + 10.0, 100.0), 1)
        action_text = "raising attendance by +10%"
    else:
        improved["assignments_completed"] = 100.0
        action_text = "reaching 100% assignment completion"

    df_sim = pd.DataFrame([improved], columns=FEATURES)
    new_score = round(float(np.clip(model.predict(df_sim)[0], 0, 100)), 1)
    gain = round(new_score - current_score, 1)

    if gain > 0.5:
        return f"What-If Insight: By {action_text}, your predicted score could rise to ~{new_score}% (+{gain} pts)."
    return "Consistent weekly revision and mock tests will give the highest boost from here."


def index(request):
    """Render the main dashboard with live ML model metrics."""
    metrics = load_metrics()
    return render(request, "predictor/index.html", {"metrics": metrics})


@require_POST
def predict(request):
    """API endpoint: validate inputs, run ML model, and return JSON results."""
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON request body."}, status=400)

    bounds = {
        "study_hours": (0.0, 12.0),
        "attendance": (0.0, 100.0),
        "previous_score": (0.0, 100.0),
        "assignments_completed": (0.0, 100.0),
        "sleep_hours": (3.0, 12.0),
    }

    cleaned = {}
    try:
        for field, (low, high) in bounds.items():
            val = float(payload[field])
            if not (low <= val <= high):
                return JsonResponse(
                    {"error": f"{field} must be between {low} and {high}."},
                    status=400,
                )
            cleaned[field] = val

        extra = int(payload["extracurricular"])
        if extra not in (0, 1):
            return JsonResponse(
                {"error": "extracurricular must be 0 (No) or 1 (Yes)."},
                status=400,
            )
        cleaned["extracurricular"] = extra
    except (KeyError, TypeError, ValueError):
        return JsonResponse(
            {"error": "Missing or invalid input fields."}, status=400
        )

    try:
        model = get_model()
    except FileNotFoundError as exc:
        return JsonResponse({"error": str(exc)}, status=500)

    # Pass a DataFrame with exact column names matching train_model.py
    input_df = pd.DataFrame([cleaned], columns=FEATURES)
    raw_prediction = float(model.predict(input_df)[0])
    predicted_score = round(float(np.clip(raw_prediction, 0, 100)), 1)

    grade, status, risk_level, risk_color = evaluate_performance(predicted_score)
    recommendations = generate_recommendations(cleaned, predicted_score)
    what_if = generate_what_if_tip(model, cleaned, predicted_score)
    metrics = load_metrics()

    return JsonResponse(
        {
            "predicted_score": predicted_score,
            "grade": grade,
            "status": status,
            "risk_level": risk_level,
            "risk_color": risk_color,
            "recommendations": recommendations,
            "what_if": what_if,
            "model_used": metrics["best_model"],
        }
    )