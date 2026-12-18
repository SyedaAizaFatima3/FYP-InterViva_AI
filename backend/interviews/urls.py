from django.urls import path
from . import views

urlpatterns = [
    path("", views.InterviewListCreateView.as_view()),
    path("<int:pk>/", views.InterviewDetailView.as_view()),
    path("<int:pk>/answers/", views.AnswerUpsertView.as_view()),
    path("<int:pk>/complete/", views.InterviewCompleteView.as_view()),
    path("<int:pk>/report/", views.InterviewReportView.as_view()),
]
