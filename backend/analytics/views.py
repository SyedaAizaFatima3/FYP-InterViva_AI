from django.db.models import Q
from rest_framework.response import Response
from rest_framework.views import APIView

from interviews.models import Interview
from questions.models import QuestionBank
from . import services


class DashboardView(APIView):
    def get(self, request):
        return Response(services.dashboard(request.user))


class ProgressView(APIView):
    def get(self, request):
        return Response(services.progress(request.user))


class SearchView(APIView):
    """Search the signed-in user's interviews and the shared question bank."""

    def get(self, request):
        q = (request.query_params.get("q") or "").strip()
        if len(q) < 2:
            return Response({"questions": [], "interviews": []})
        questions = QuestionBank.objects.filter(is_active=True).filter(Q(text__icontains=q) | Q(job_role__icontains=q))[:5]
        interviews = Interview.objects.filter(user=request.user).filter(Q(job_title__icontains=q) | Q(company__icontains=q)).select_related("report")[:5]
        return Response({
            "questions": [{"id": x.id, "text": x.text, "category": x.category, "job_role": x.job_role} for x in questions],
            "interviews": [{"id": i.id, "job_title": i.job_title, "interview_type": i.interview_type, "status": i.status,
                            "score": i.report.overall_score if hasattr(i, "report") else None} for i in interviews]})
