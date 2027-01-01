
import csv
import json
from django.conf import settings
from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone
from .models import PredictionRecord

METRICS_PATH = settings.BASE_DIR / "model" / "model_metrics.json"


def load_ml_diagnostics():
    """Load ML model metrics strictly for the Admin dashboard."""
    if not METRICS_PATH.exists():
        return None
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _safe_csv_cell(value):
    """Prevent spreadsheet formula injection on user-supplied text."""
    text = str(value)
    if text and text[0] in ("=", "+", "-", "@"):
        return f"'{text}"
    return text


@admin.action(description="Export selected predictions to CSV")
def export_selected_to_csv(modeladmin, request, queryset):
    response = HttpResponse(
        content_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="selected_student_predictions.csv"'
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
    for rec in queryset:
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


@admin.register(PredictionRecord)
class PredictionRecordAdmin(admin.ModelAdmin):
    list_display = (
        "student_name",
        "predicted_score",
        "grade",
        "risk_level",
        "study_hours",
        "attendance",
        "previous_score",
        "created_at",
    )
    list_filter = ("risk_level", "grade", "extracurricular", "created_at")
    search_fields = ("student_name", "grade", "risk_level")
    readonly_fields = ("created_at",)
    actions = [export_selected_to_csv]


admin.site.site_header = "Student Performance Predictor — Admin"
admin.site.site_title = "Performance Predictor Admin"
admin.site.index_title = "System & ML Model Diagnostics"
admin.site.index_template = "predictor/admin_index.html"

if not getattr(admin.site.index, "_ml_wrapped", False):
    _original_index = admin.site.index

    def _ml_admin_index(request, extra_context=None):
        extra_context = extra_context or {}
        extra_context["ml_diagnostics"] = load_ml_diagnostics()
        return _original_index(request, extra_context=extra_context)

    _ml_admin_index._ml_wrapped = True
    admin.site.index = _ml_admin_index