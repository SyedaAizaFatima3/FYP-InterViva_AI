from django.contrib import admin
from .models import QuestionBank


@admin.register(QuestionBank)
class QuestionBankAdmin(admin.ModelAdmin):
    list_display = ("text", "job_role", "category", "difficulty", "industry", "is_active")
    list_filter = ("category", "difficulty", "job_role", "industry", "is_active")
    search_fields = ("text",)
