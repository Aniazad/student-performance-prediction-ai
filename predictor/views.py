import csv
import json
import joblib
import pandas as pd
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import PredictionRecord

MODEL_PATH = settings.BASE_DIR / "model" / "student_model.pkl"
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
    """Load the trained ML model once and keep it in memory."""
    global _CACHED_MODEL
    if _CACHED_MODEL is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Trained model not found. Run 'python train_model.py' first."
            )
        _CACHED_MODEL = joblib.load(MODEL_PATH)
    return _CACHED_MODEL


def _predict_single(values_dict):
    model = get_model()
    row = pd.DataFrame([[values_dict[f] for f in FEATURES]], columns=FEATURES)
    score = float(model.predict(row)[0])
    return round(max(0.0, min(100.0, score)), 1)


def _classify_score(score):
    if score >= 85:
        grade = "A+"
    elif score >= 75:
        grade = "A"
    elif score >= 65:
        grade = "B"
    elif score >= 55:
        grade = "C"
    elif score >= 45:
        grade = "D"
    else:
        grade = "F"

    if score >= 70:
        return grade, "Good Standing", "Low Risk", "green"
    if score >= 50:
        return grade, "Needs Attention", "Moderate Risk", "orange"
    return grade, "At Risk", "High Risk", "red"


def _build_recommendations(vals, score):
    tips = []
    if vals["attendance"] < 75:
        tips.append(
            f"Attendance is currently {vals['attendance']}%. Aim for at least 80–85% to avoid missing core exam topics."
        )
    if vals["study_hours"] < 4.0:
        tips.append(
            f"Daily study time ({vals['study_hours']} hrs) is low. Add 1.5–2 focused revision hours each day."
        )
    if vals["assignments_completed"] < 70:
        tips.append(
            f"Only {vals['assignments_completed']}% of assignments are completed. Finishing pending coursework is a fast way to boost internal grades."
        )
    if vals["sleep_hours"] < 6.5 or vals["sleep_hours"] > 8.5:
        tips.append(
            f"Sleeping {vals['sleep_hours']} hrs/night can reduce retention. Target 7–8 hours for peak exam focus."
        )
    if vals["previous_score"] < 60:
        tips.append(
            "Review fundamentals from previous exams and practice weekly past-paper questions to close concept gaps."
        )
    if not tips:
        tips.append(
            "Strong academic habits across all areas. Maintain your routine and solve timed mock tests to push into the top percentile."
        )
    return tips


def _build_what_if(vals, current_score):
    if current_score >= 95:
        return "What-If Tip: You are already near the top score ceiling—stay consistent with your current study and sleep habits."

    improved = dict(vals)
    changes = []
    if improved["study_hours"] <= 8.5:
        improved["study_hours"] = round(min(10.0, improved["study_hours"] + 1.5), 1)
        changes.append("+1.5 hrs/day study")
    if improved["attendance"] < 85:
        improved["attendance"] = min(100.0, improved["attendance"] + 10.0)
        changes.append("+10% attendance")

    if not changes:
        return "What-If Tip: Keep your high attendance and study consistency to sustain this projected result."

    new_score = _predict_single(improved)
    gain = round(new_score - current_score, 1)
    if gain > 0:
        return f"What-If Tip: Adding {' and '.join(changes)} could raise the predicted score to ~{new_score}% (+{gain} pts)."
    return "What-If Tip: Focus on consistent mock-test revision to steadily lift your final score."


def _serialize_recent(limit=10):
    records = PredictionRecord.objects.all()[:limit]
    return [
        {
            "id": r.id,
            "student_name": r.student_name,
            "study_hours": r.study_hours,
            "attendance": r.attendance,
            "previous_score": r.previous_score,
            "predicted_score": r.predicted_score,
            "grade": r.grade,
            "risk_level": r.risk_level,
            "risk_color": r.risk_color,
            "created_at": timezone.localtime(r.created_at).strftime(
                "%d %b %Y, %I:%M %p"
            ),
        }
        for r in records
    ]


def _safe_csv_cell(value):
    text = str(value)
    if text and text[0] in ("=", "+", "-", "@"):
        return f"'{text}"
    return text


def index(request):
    """Render the clean student-facing dashboard with recent prediction history."""
    recent_predictions = PredictionRecord.objects.all()[:10]
    total_predictions = PredictionRecord.objects.count()
    return render(
        request,
        "predictor/index.html",
        {
            "recent_predictions": recent_predictions,
            "total_predictions": total_predictions,
        },
    )


@require_POST
def predict(request):
    """Validate inputs, run ML model, save to SQLite, and return JSON."""
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON payload."}, status=400)

    student_name = str(payload.get("student_name", "")).strip()[:100]
    if not student_name:
        student_name = "Anonymous Student"

    bounds = {
        "study_hours": (0.0, 16.0),
        "attendance": (0.0, 100.0),
        "previous_score": (0.0, 100.0),
        "assignments_completed": (0.0, 100.0),
        "sleep_hours": (2.0, 14.0),
    }

    vals = {}
    for field, (low, high) in bounds.items():
        try:
            num = float(payload[field])
        except (KeyError, TypeError, ValueError):
            return JsonResponse(
                {"error": f"Missing or invalid number for '{field}'."}, status=400
            )
        if not (low <= num <= high):
            return JsonResponse(
                {"error": f"'{field}' must be between {low} and {high}."}, status=400
            )
        vals[field] = num

    try:
        extra = int(payload.get("extracurricular", 0))
        if extra not in (0, 1):
            raise ValueError
        vals["extracurricular"] = extra
    except (TypeError, ValueError):
        return JsonResponse(
            {"error": "'extracurricular' must be 0 or 1."}, status=400
        )

    try:
        predicted_score = _predict_single(vals)
    except FileNotFoundError as exc:
        return JsonResponse({"error": str(exc)}, status=500)

    grade, status_text, risk_level, risk_color = _classify_score(predicted_score)
    recommendations = _build_recommendations(vals, predicted_score)
    what_if = _build_what_if(vals, predicted_score)

    PredictionRecord.objects.create(
        student_name=student_name,
        study_hours=vals["study_hours"],
        attendance=vals["attendance"],
        previous_score=vals["previous_score"],
        assignments_completed=vals["assignments_completed"],
        sleep_hours=vals["sleep_hours"],
        extracurricular=bool(vals["extracurricular"]),
        predicted_score=predicted_score,
        grade=grade,
        status=status_text,
        risk_level=risk_level,
        risk_color=risk_color,
    )

    return JsonResponse(
        {
            "student_name": student_name,
            "predicted_score": predicted_score,
            "grade": grade,
            "status": status_text,
            "risk_level": risk_level,
            "risk_color": risk_color,
            "what_if": what_if,
            "recommendations": recommendations,
            "total_predictions": PredictionRecord.objects.count(),
            "recent_predictions": _serialize_recent(limit=10),
        }
    )


def export_csv(request):
    """Download all saved predictions as an Excel-ready CSV file."""
    response = HttpResponse(
        content_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="student_predictions.csv"'
        },
    )
    writer = csv.writer(response)
    writer.writerow([
        "Student Name",
        "Study Hours",
        "Attendance (%)",
        "Previous Score (%)",
        "Assignments (%)",
        "Sleep Hours",
        "Extracurricular",
        "Predicted Score (%)",
        "Grade",
        "Standing",
        "Risk Level",
        "Predicted At",
    ])
    for rec in PredictionRecord.objects.all():
        writer.writerow([
            _safe_csv_cell(rec.student_name),
            rec.study_hours,
            rec.attendance,
            rec.previous_score,
            rec.assignments_completed,
            rec.sleep_hours,
            "Yes" if rec.extracurricular else "No",
            rec.predicted_score,
            rec.grade,
            rec.status,
            rec.risk_level,
            timezone.localtime(rec.created_at).strftime("%Y-%m-%d %H:%M:%S"),
        ])
    return response