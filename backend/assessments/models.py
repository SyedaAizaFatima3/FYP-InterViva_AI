from django.db import models


class AnswerAssessment(models.Model):
    SOURCES = [("ai", "AI generated"), ("fallback", "Rule-based evaluator")]
    answer = models.OneToOneField("interviews.InterviewAnswer", on_delete=models.CASCADE, related_name="assessment")
    relevance_score = models.PositiveSmallIntegerField(default=0)
    technical_score = models.PositiveSmallIntegerField(default=0)
    structure_score = models.PositiveSmallIntegerField(default=0)
    communication_score = models.PositiveSmallIntegerField(default=0)
    clarity_score = models.PositiveSmallIntegerField(default=0)
    overall_score = models.PositiveSmallIntegerField(default=0)
    feedback = models.TextField(blank=True)
    strengths = models.JSONField(default=list, blank=True)
    improvements = models.JSONField(default=list, blank=True)
    missing_concepts = models.JSONField(default=list, blank=True)
    improved_answer = models.TextField(blank=True)
    improved_answer_type = models.CharField(max_length=20, default="outline")  # model_answer | outline
    source = models.CharField(max_length=10, choices=SOURCES, default="fallback")
    signals = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class PerformanceReport(models.Model):
    SOURCES = AnswerAssessment.SOURCES
    interview = models.OneToOneField("interviews.Interview", on_delete=models.CASCADE, related_name="report")
    overall_score = models.PositiveSmallIntegerField(default=0)
    communication_score = models.PositiveSmallIntegerField(default=0)
    technical_score = models.PositiveSmallIntegerField(default=0)
    relevance_score = models.PositiveSmallIntegerField(default=0)
    structure_score = models.PositiveSmallIntegerField(default=0)
    clarity_score = models.PositiveSmallIntegerField(default=0)
    answered_count = models.PositiveSmallIntegerField(default=0)
    total_questions = models.PositiveSmallIntegerField(default=0)
    summary = models.TextField(blank=True)
    strengths = models.JSONField(default=list, blank=True)
    weaknesses = models.JSONField(default=list, blank=True)
    improvement_areas = models.JSONField(default=list, blank=True)
    recommendations = models.JSONField(default=list, blank=True)
    source = models.CharField(max_length=10, choices=SOURCES, default="fallback")
    source_note = models.CharField(max_length=300, blank=True)
    model_name = models.CharField(max_length=80, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)
