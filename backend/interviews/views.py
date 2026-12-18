from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Notification
from analytics.services import refresh_progress
from assessments.services.evaluator import evaluate_interview

from .models import Interview, InterviewAnswer, InterviewQuestion
from .serializers import (FullReportSerializer, InterviewCreateSerializer, InterviewDetailSerializer,
                          InterviewListSerializer)
from .services.question_generator import generate_for_interview


def owned_interviews(request):
    """Every query is scoped to the authenticated user, so one user can never read another's records."""
    return (Interview.objects.filter(user=request.user)
            .select_related("report").prefetch_related("questions__answer__assessment"))


class InterviewListCreateView(generics.ListCreateAPIView):
    def get_serializer_class(self):
        return InterviewCreateSerializer if self.request.method == "POST" else InterviewListSerializer

    def get_queryset(self):
        qs = owned_interviews(self.request)
        p = self.request.query_params
        if p.get("status"):
            qs = qs.filter(status=p["status"])
        if p.get("interview_type"):
            qs = qs.filter(interview_type=p["interview_type"])
        if p.get("q"):
            qs = qs.filter(Q(job_title__icontains=p["q"]) | Q(company__icontains=p["q"]))
        order = {"score": "-report__overall_score", "oldest": "started_at", "newest": "-started_at"}.get(p.get("ordering"), "-started_at")
        return qs.order_by(order)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = InterviewCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = request.user.profile
        data = dict(serializer.validated_data)
        data.setdefault("education", "")
        data["education"] = data["education"] or ", ".join(x for x in [profile.education, profile.field_of_study] if x)
        data["skills"] = data.get("skills") or profile.skills
        interview = Interview.objects.create(user=request.user, **data)
        questions = generate_for_interview(interview)
        if not questions:
            raise ValidationError({"detail": "No questions are available for these settings. Try another interview type."})
        for i, q in enumerate(questions, start=1):
            InterviewQuestion.objects.create(interview=interview, order=i, text=q["text"], category=q["category"], difficulty=q["difficulty"],
                                             source=q["source"], bank_question=q.get("bank_question"), keywords=q["keywords"], key_points=q["key_points"])
        sources = {q["source"] for q in questions}
        interview.question_source = "ai" if sources == {"ai"} else "mixed" if "ai" in sources else "question_bank"
        interview.question_count = len(questions)
        interview.save(update_fields=["question_source", "question_count"])
        interview = owned_interviews(request).get(pk=interview.pk)
        return Response(InterviewDetailSerializer(interview).data, status=status.HTTP_201_CREATED)


class InterviewDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = InterviewDetailSerializer

    def get_queryset(self):
        return owned_interviews(self.request)

    def perform_destroy(self, instance):
        user = instance.user
        instance.delete()
        refresh_progress(user)


class AnswerUpsertView(APIView):
    """Save (or update) the answer for one question. Called as the user moves through the interview."""

    def post(self, request, pk):
        interview = generics.get_object_or_404(Interview.objects.filter(user=request.user), pk=pk)
        if interview.status != "in_progress":
            raise ValidationError({"detail": "This interview is already finished."})
        question = generics.get_object_or_404(InterviewQuestion.objects.filter(interview=interview), pk=request.data.get("question"))
        text = str(request.data.get("text", ""))[:8000]
        spent = max(0, int(request.data.get("time_spent_seconds") or 0))
        answer, _ = InterviewAnswer.objects.update_or_create(question=question, defaults={"text": text, "time_spent_seconds": spent})
        elapsed = request.data.get("elapsed_seconds")
        if elapsed is not None:
            interview.elapsed_seconds = max(interview.elapsed_seconds, min(int(elapsed), 6 * 3600))
            interview.save(update_fields=["elapsed_seconds"])
        answered = InterviewAnswer.objects.filter(question__interview=interview).exclude(text__exact="").count()
        return Response({"question": question.id, "saved_at": answer.submitted_at, "answered_count": answered})


class InterviewCompleteView(APIView):
    @transaction.atomic
    def post(self, request, pk):
        interview = generics.get_object_or_404(owned_interviews(request), pk=pk)
        if interview.status == "completed" and hasattr(interview, "report"):
            return Response({"id": interview.id, "status": "completed", "already_completed": True})
        elapsed = request.data.get("elapsed_seconds")
        if elapsed is not None:
            interview.elapsed_seconds = max(interview.elapsed_seconds, min(int(elapsed), 6 * 3600))
        interview.status = "completed"
        interview.completed_at = timezone.now()
        interview.save()
        interview = owned_interviews(request).get(pk=interview.pk)
        report = evaluate_interview(interview)
        profile = request.user.profile
        if not profile.save_answer_text:
            InterviewAnswer.objects.filter(question__interview=interview).update(text="")
        refresh_progress(request.user)
        Notification.objects.create(user=request.user, title="Your report is ready",
                                    body=f"{interview.job_title}: scored {report.overall_score}/100.", link=f"/report/{interview.id}")
        return Response({"id": interview.id, "status": "completed", "overall_score": report.overall_score, "source": report.source})


class InterviewReportView(APIView):
    def get(self, request, pk):
        interview = generics.get_object_or_404(owned_interviews(request), pk=pk)
        if interview.status != "completed" or not hasattr(interview, "report"):
            raise ValidationError({"detail": "This interview has no report yet. Finish the interview to generate one."})
        payload = {"interview": interview, "report": interview.report,
                   "questions": interview.questions.all(), "answers_retained": request.user.profile.save_answer_text}
        return Response(FullReportSerializer(payload, context={"request": request}).data)
