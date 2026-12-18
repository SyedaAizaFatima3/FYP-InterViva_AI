from rest_framework import serializers

from assessments.serializers import AnswerAssessmentSerializer, PerformanceReportSerializer
from .models import Interview, InterviewAnswer, InterviewQuestion


def performance_status(score):
    if score is None:
        return None
    return "Excellent" if score >= 85 else "Good" if score >= 70 else "Fair" if score >= 50 else "Needs practice"


class InterviewCreateSerializer(serializers.ModelSerializer):
    question_count = serializers.IntegerField(min_value=3, max_value=20)
    duration_minutes = serializers.IntegerField(min_value=5, max_value=90)

    class Meta:
        model = Interview
        fields = ["job_title", "company", "industry", "experience_level", "education", "skills", "job_description",
                  "interview_type", "difficulty", "question_count", "duration_minutes"]

    def validate_job_title(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("Enter the job title you are preparing for.")
        return value

    def validate_job_description(self, value):
        return value[:4000]


class InterviewListSerializer(serializers.ModelSerializer):
    interview_type_label = serializers.CharField(source="get_interview_type_display", read_only=True)
    score = serializers.SerializerMethodField()
    performance_status = serializers.SerializerMethodField()
    answered_count = serializers.SerializerMethodField()

    class Meta:
        model = Interview
        fields = ["id", "job_title", "company", "industry", "interview_type", "interview_type_label", "difficulty", "status",
                  "question_count", "duration_minutes", "elapsed_seconds", "started_at", "completed_at", "score",
                  "performance_status", "answered_count", "question_source"]

    def _report(self, obj):
        return getattr(obj, "report", None) if hasattr(obj, "report") else None

    def get_score(self, obj):
        r = self._report(obj)
        return r.overall_score if r else None

    def get_performance_status(self, obj):
        return performance_status(self.get_score(obj)) if obj.status == "completed" else ("In progress" if obj.status == "in_progress" else "Abandoned")

    def get_answered_count(self, obj):
        return sum(1 for q in obj.questions.all() if hasattr(q, "answer") and q.answer.text.strip())


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewAnswer
        fields = ["text", "time_spent_seconds", "submitted_at"]


class QuestionSerializer(serializers.ModelSerializer):
    answer = serializers.SerializerMethodField()

    class Meta:
        model = InterviewQuestion
        fields = ["id", "order", "text", "category", "difficulty", "source", "answer"]

    def get_answer(self, obj):
        ans = getattr(obj, "answer", None)
        return {"text": ans.text, "time_spent_seconds": ans.time_spent_seconds} if ans else {"text": "", "time_spent_seconds": 0}


class InterviewDetailSerializer(InterviewListSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    source_label = serializers.SerializerMethodField()

    class Meta(InterviewListSerializer.Meta):
        fields = InterviewListSerializer.Meta.fields + ["experience_level", "education", "skills", "job_description", "questions", "source_label"]

    def get_source_label(self, obj):
        return {"ai": "Questions written by an AI model for your profile",
                "mixed": "Mix of AI-written and question-bank questions"}.get(
            obj.question_source, "Question bank, personalised from your profile and settings (not AI-generated)")


class ReportQuestionSerializer(serializers.ModelSerializer):
    answer_text = serializers.SerializerMethodField()
    word_count = serializers.SerializerMethodField()
    assessment = serializers.SerializerMethodField()

    class Meta:
        model = InterviewQuestion
        fields = ["id", "order", "text", "category", "answer_text", "word_count", "assessment"]

    def _answer(self, obj):
        return getattr(obj, "answer", None)

    def get_answer_text(self, obj):
        a = self._answer(obj)
        return a.text if a else ""

    def get_word_count(self, obj):
        a = self._answer(obj)
        if a and a.text:
            return len(a.text.split())
        assessment = getattr(a, "assessment", None) if a else None
        return (assessment.signals or {}).get("word_count", 0) if assessment else 0

    def get_assessment(self, obj):
        a = self._answer(obj)
        assessment = getattr(a, "assessment", None) if a else None
        return AnswerAssessmentSerializer(assessment).data if assessment else None


class FullReportSerializer(serializers.Serializer):
    interview = InterviewListSerializer()
    report = PerformanceReportSerializer()
    questions = ReportQuestionSerializer(many=True)
    answers_retained = serializers.BooleanField()
