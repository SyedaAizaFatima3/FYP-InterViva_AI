from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    EXPERIENCE_LEVELS = [("beginner", "Beginner"), ("intermediate", "Intermediate"),
                         ("advanced", "Advanced"), ("expert", "Expert")]
    THEMES = [("light", "Light"), ("dark", "Dark"), ("system", "System")]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    education = models.CharField(max_length=160, blank=True)
    university = models.CharField(max_length=160, blank=True)
    field_of_study = models.CharField(max_length=120, blank=True)
    skills = models.TextField(blank=True, help_text="Comma separated list of skills")
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_LEVELS, default="beginner")
    work_experience = models.TextField(blank=True)
    target_role = models.CharField(max_length=120, blank=True)
    industry = models.CharField(max_length=120, blank=True, default="Information Technology")
    career_goals = models.TextField(blank=True)
    location = models.CharField(max_length=120, blank=True)
    # Settings
    theme = models.CharField(max_length=10, choices=THEMES, default="light")
    email_notifications = models.BooleanField(default=True)
    practice_reminders = models.BooleanField(default=True)
    weekly_summary = models.BooleanField(default=False)
    save_answer_text = models.BooleanField(default=True, help_text="Keep answer text after the report is generated")
    allow_ai_processing = models.BooleanField(default=True, help_text="Allow answers to be sent to the configured AI provider")
    updated_at = models.DateTimeField(auto_now=True)

    def skill_list(self):
        return [s.strip() for s in self.skills.split(",") if s.strip()]

    def __str__(self):
        return f"Profile of {self.user}"


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=140)
    body = models.CharField(max_length=400, blank=True)
    link = models.CharField(max_length=200, blank=True)
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
