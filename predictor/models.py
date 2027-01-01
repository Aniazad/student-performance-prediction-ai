
from django.db import models


class PredictionRecord(models.Model):
    student_name = models.CharField(max_length=100, default="Anonymous Student")
    study_hours = models.FloatField()
    attendance = models.FloatField()
    previous_score = models.FloatField()
    assignments_completed = models.FloatField()
    sleep_hours = models.FloatField()
    extracurricular = models.BooleanField(default=False)

    predicted_score = models.FloatField()
    grade = models.CharField(max_length=5)
    status = models.CharField(max_length=30)
    risk_level = models.CharField(max_length=20)
    risk_color = models.CharField(max_length=15, default="green")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Prediction Record"
        verbose_name_plural = "Prediction Records"

    def __str__(self):
        return f"{self.student_name} — {self.predicted_score}% ({self.risk_level})"