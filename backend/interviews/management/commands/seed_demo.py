"""Create a demo account with sample interviews, using the real API (so scores come from the real evaluator)."""
import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from rest_framework.test import APIClient

from interviews.models import Interview

User = get_user_model()
EMAIL, PASSWORD = "demo@interviva.local", "Demo-Pass-2026!"

GOOD = ("In my final year project our team of four had to deliver a web app in ten weeks. My task was the backend. First I split the work into "
        "weekly goals, then I organized daily check-ins because unclear ownership had slowed us down. For example I documented the API and tested "
        "every endpoint. As a result we delivered two days early, response time dropped by 40%, and I learned to measure before optimising.")
MID = ("I worked on a project with my team. I was responsible for the database and the API. We used Django and tested it. "
       "The project went well and we finished on time.")
WEAK = "um i think maybe it is basically something like that i guess, not sure"
PLAN = [  # (type, difficulty, quality sequence, days ago)
    ("hr", "beginner", [MID, WEAK, MID, GOOD], 28),
    ("technical", "beginner", [WEAK, MID, MID, MID, GOOD], 21),
    ("behavioral", "intermediate", [MID, GOOD, MID, GOOD, MID], 14),
    ("technical", "intermediate", [GOOD, MID, GOOD, MID, GOOD], 7),
    ("communication", "intermediate", [GOOD, GOOD, MID, GOOD], 2),
]


class Command(BaseCommand):
    help = f"Create demo user {EMAIL} with sample interviews (sample data, rule-based scores)."

    def handle(self, *args, **options):
        if User.objects.filter(email=EMAIL).exists():
            self.stdout.write("Demo user already exists. Nothing to do.")
            return
        user = User.objects.create_user(username=EMAIL, email=EMAIL, password=PASSWORD, first_name="Demo", last_name="Student")
        p = user.profile
        p.education, p.university, p.field_of_study = "BS Software Engineering", "University of Lahore", "Software Engineering"
        p.skills, p.target_role, p.experience_level = "Python, Django, React, SQL", "Backend Developer", "beginner"
        p.career_goals = "Junior backend developer role."
        p.save()
        client = APIClient()
        client.force_authenticate(user)
        random.seed(7)
        for itype, diff, answers, days in PLAN:
            r = client.post("/api/interviews/", {"job_title": "Backend Developer", "industry": "Information Technology", "experience_level": "beginner",
                                                 "interview_type": itype, "difficulty": diff, "question_count": len(answers), "duration_minutes": 15}, format="json")
            iv = r.json()
            for q, text in zip(iv["questions"], answers):
                client.post(f"/api/interviews/{iv['id']}/answers/", {"question": q["id"], "text": text, "time_spent_seconds": 60}, format="json")
            client.post(f"/api/interviews/{iv['id']}/complete/", {"elapsed_seconds": 240 + 60 * len(answers)}, format="json")
            when = timezone.now() - timedelta(days=days)
            Interview.objects.filter(pk=iv["id"]).update(started_at=when - timedelta(minutes=12), completed_at=when)
        from analytics.services import refresh_progress
        refresh_progress(user)
        self.stdout.write(self.style.SUCCESS(f"Demo user created: {EMAIL} / {PASSWORD}"))
