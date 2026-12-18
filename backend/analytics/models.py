from django.conf import settings
from django.db import models


class UserProgress(models.Model):
    SKILLS = [("communication", "Communication"), ("technical", "Technical knowledge"),
              ("relevance", "Relevance"), ("structure", "Answer structure"), ("clarity", "Confidence & clarity")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="progress")
    skill = models.CharField(max_length=20, choices=SKILLS)
    latest_score = models.PositiveSmallIntegerField(default=0)
    previous_score = models.PositiveSmallIntegerField(null=True, blank=True)
    average_score = models.FloatField(default=0)
    best_score = models.PositiveSmallIntegerField(default=0)
    sessions = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("user", "skill")]
