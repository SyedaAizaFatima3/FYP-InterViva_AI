from rest_framework import serializers
from .models import AnswerAssessment, PerformanceReport

SOURCE_LABELS = {"ai": "AI-generated feedback", "fallback": "Rule-based evaluator (not AI)"}


class AnswerAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnswerAssessment
        fields = ["relevance_score", "technical_score", "structure_score", "communication_score", "clarity_score",
                  "overall_score", "feedback", "strengths", "improvements", "missing_concepts", "improved_answer",
                  "improved_answer_type", "source"]


class PerformanceReportSerializer(serializers.ModelSerializer):
    source_label = serializers.SerializerMethodField()
    confidence_clarity_score = serializers.IntegerField(source="clarity_score", read_only=True)

    class Meta:
        model = PerformanceReport
        fields = ["overall_score", "communication_score", "technical_score", "relevance_score", "structure_score",
                  "clarity_score", "confidence_clarity_score", "answered_count", "total_questions", "summary", "strengths",
                  "weaknesses", "improvement_areas", "recommendations", "source", "source_label", "source_note",
                  "model_name", "generated_at"]

    def get_source_label(self, obj):
        return SOURCE_LABELS.get(obj.source, obj.source)
