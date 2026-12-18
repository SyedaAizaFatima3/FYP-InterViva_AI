from django.db import models


class QuestionBank(models.Model):
    CATEGORIES = [("technical", "Technical"), ("coding", "Coding"), ("hr", "HR"), ("behavioral", "Behavioral"),
                  ("general", "General"), ("communication", "Communication Skills")]
    DIFFICULTIES = [("beginner", "Beginner"), ("intermediate", "Intermediate"), ("advanced", "Advanced")]

    text = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORIES, db_index=True)
    difficulty = models.CharField(max_length=15, choices=DIFFICULTIES, db_index=True)
    job_role = models.CharField(max_length=80, db_index=True, help_text='Use "General" for any role')
    industry = models.CharField(max_length=80, default="Information Technology", db_index=True)
    keywords = models.JSONField(default=list, help_text="Concepts a strong answer is expected to mention")
    key_points = models.JSONField(default=list, help_text="Outline of what a strong answer covers")
    tags = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["job_role", "category", "difficulty", "id"]
        indexes = [models.Index(fields=["job_role", "category", "difficulty"], name="questions_q_job_rol_idx")]

    def __str__(self):
        return self.text[:70]
