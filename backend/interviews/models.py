from django.conf import settings
from django.db import models


class Interview(models.Model):
    TYPES = [("technical", "Technical Interview"), ("hr", "HR Interview"), ("behavioral", "Behavioral Interview"),
             ("coding", "Coding Interview"), ("general", "General Interview"),
             ("communication", "Communication Skills Interview")]
    LEVELS = [("beginner", "Beginner"), ("intermediate", "Intermediate"), ("advanced", "Advanced")]
    STATUSES = [("in_progress", "In progress"), ("completed", "Completed"), ("abandoned", "Abandoned")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="interviews")
    job_title = models.CharField(max_length=120)
    company = models.CharField(max_length=120, blank=True)
    industry = models.CharField(max_length=120, default="Information Technology")
    experience_level = models.CharField(max_length=20, choices=LEVELS, default="beginner")
    education = models.CharField(max_length=160, blank=True)
    skills = models.TextField(blank=True)
    job_description = models.TextField(blank=True)
    interview_type = models.CharField(max_length=20, choices=TYPES, db_index=True)
    difficulty = models.CharField(max_length=20, choices=LEVELS, default="beginner")
    question_count = models.PositiveSmallIntegerField(default=5)
    duration_minutes = models.PositiveSmallIntegerField(default=15)
    status = models.CharField(max_length=15, choices=STATUSES, default="in_progress", db_index=True)
    question_source = models.CharField(max_length=20, default="question_bank")
    elapsed_seconds = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.job_title} ({self.interview_type}) - {self.user}"


class InterviewQuestion(models.Model):
    interview = models.ForeignKey(Interview, on_delete=models.CASCADE, related_name="questions")
    order = models.PositiveSmallIntegerField()
    text = models.TextField()
    category = models.CharField(max_length=20)
    difficulty = models.CharField(max_length=20, default="beginner")
    source = models.CharField(max_length=20, default="question_bank")  # question_bank | template | ai
    bank_question = models.ForeignKey("questions.QuestionBank", null=True, blank=True, on_delete=models.SET_NULL)
    keywords = models.JSONField(default=list, blank=True)
    key_points = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["order"]
        unique_together = [("interview", "order")]

    def __str__(self):
        return f"Q{self.order}: {self.text[:50]}"


class InterviewAnswer(models.Model):
    question = models.OneToOneField(InterviewQuestion, on_delete=models.CASCADE, related_name="answer")
    text = models.TextField(blank=True)
    time_spent_seconds = models.PositiveIntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Answer to Q{self.question.order}"
