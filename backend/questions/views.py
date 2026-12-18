from django.db.models import Q
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import QuestionBank
from .serializers import QuestionBankSerializer


class QuestionListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = QuestionBankSerializer

    def get_queryset(self):
        p = self.request.query_params
        qs = QuestionBank.objects.filter(is_active=True)
        if p.get("category"):
            qs = qs.filter(category=p["category"])
        if p.get("difficulty"):
            qs = qs.filter(difficulty=p["difficulty"])
        if p.get("job_role"):
            qs = qs.filter(Q(job_role__iexact=p["job_role"]) | Q(job_role="General"))
        if p.get("industry"):
            qs = qs.filter(industry__iexact=p["industry"])
        if p.get("q"):
            term = p["q"].strip()
            qs = qs.filter(Q(text__icontains=term) | Q(job_role__icontains=term) | Q(industry__icontains=term))
        return qs


class QuestionDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = QuestionBankSerializer
    queryset = QuestionBank.objects.filter(is_active=True)


class QuestionFiltersView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        qs = QuestionBank.objects.filter(is_active=True)
        return Response({
            "categories": [{"value": v, "label": l} for v, l in QuestionBank.CATEGORIES],
            "difficulties": [{"value": v, "label": l} for v, l in QuestionBank.DIFFICULTIES],
            "job_roles": sorted(set(qs.values_list("job_role", flat=True)) - {"General"}),
            "industries": sorted(set(qs.values_list("industry", flat=True))),
            "total": qs.count(),
        })
