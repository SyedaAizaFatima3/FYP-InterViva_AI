from unittest import mock

from django.core import mail
from django.test import override_settings
from rest_framework.test import APITestCase

PASSWORD = "Str0ng-Pass!word"
STRONG = ("Situation: during my final year project our API was slow. My task was to fix it. I profiled the queries first, then added a "
          "database index and caching, because the slow joins were the bottleneck. As a result response time dropped by 60% and I learned "
          "to measure before optimising. For example I used the Django debug toolbar to find N+1 queries.")


class Base(APITestCase):
    def register(self, email="aiza@example.com", name="Aiza Fatima"):
        r = self.client.post("/api/auth/register/", {"full_name": name, "email": email, "password": PASSWORD}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        return r.data

    def auth(self, data):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + data["access"])

    def start_interview(self, **extra):
        payload = {"job_title": "Backend Developer", "industry": "Information Technology", "experience_level": "beginner",
                   "interview_type": "technical", "difficulty": "beginner", "question_count": 5, "duration_minutes": 15, **extra}
        r = self.client.post("/api/interviews/", payload, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        return r.data


class AuthTests(Base):
    def test_register_login_me_refresh_logout(self):
        data = self.register()
        self.assertIn("access", data)
        self.assertEqual(data["user"]["full_name"], "Aiza Fatima")
        r = self.client.post("/api/auth/login/", {"email": "AIZA@example.com", "password": PASSWORD}, format="json")
        self.assertEqual(r.status_code, 200)
        self.auth(r.data)
        me = self.client.get("/api/auth/me/")
        self.assertEqual(me.data["email"], "aiza@example.com")
        r2 = self.client.post("/api/auth/token/refresh/", {"refresh": r.data["refresh"]}, format="json")
        self.assertEqual(r2.status_code, 200)
        r3 = self.client.post("/api/auth/logout/", {"refresh": r2.data["refresh"]}, format="json")
        self.assertEqual(r3.status_code, 204)
        r4 = self.client.post("/api/auth/token/refresh/", {"refresh": r2.data["refresh"]}, format="json")
        self.assertEqual(r4.status_code, 401)  # blacklisted

    def test_validation_and_wrong_credentials(self):
        r = self.client.post("/api/auth/register/", {"full_name": "A", "email": "bad", "password": "123"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("errors", r.data)
        self.register()
        dup = self.client.post("/api/auth/register/", {"full_name": "Other Person", "email": "aiza@example.com", "password": PASSWORD}, format="json")
        self.assertEqual(dup.status_code, 400)
        bad = self.client.post("/api/auth/login/", {"email": "aiza@example.com", "password": "wrong"}, format="json")
        self.assertEqual(bad.status_code, 401)

    def test_protected_routes_require_token(self):
        for url in ["/api/auth/me/", "/api/interviews/", "/api/analytics/dashboard/", "/api/analytics/progress/"]:
            self.assertEqual(self.client.get(url).status_code, 401, url)

    def test_question_bank_is_public(self):
        self.assertEqual(self.client.get("/api/questions/").status_code, 200)
        self.assertEqual(self.client.get("/api/questions/filters/").status_code, 200)

    def test_profile_update_and_password_change(self):
        self.auth(self.register())
        r = self.client.patch("/api/auth/me/", {"full_name": "Syeda Aiza", "profile": {"skills": "Python, Django", "target_role": "Backend Developer", "theme": "dark"}}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.data["profile"]["skills_list"], ["Python", "Django"])
        self.assertEqual(r.data["full_name"], "Syeda Aiza")
        bad = self.client.post("/api/auth/change-password/", {"current_password": "nope", "new_password": "An0ther-Good-Pass"}, format="json")
        self.assertEqual(bad.status_code, 400)
        ok = self.client.post("/api/auth/change-password/", {"current_password": PASSWORD, "new_password": "An0ther-Good-Pass"}, format="json")
        self.assertEqual(ok.status_code, 200)
        self.client.credentials()
        login = self.client.post("/api/auth/login/", {"email": "aiza@example.com", "password": "An0ther-Good-Pass"}, format="json")
        self.assertEqual(login.status_code, 200)

    def test_password_reset_flow(self):
        self.register()
        r = self.client.post("/api/auth/password-reset/", {"email": "aiza@example.com"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        body = mail.outbox[0].body
        link = [w for w in body.split() if "reset-password" in w][0]
        uid, token = link.split("uid=")[1].split("&token=")
        unknown = self.client.post("/api/auth/password-reset/", {"email": "nobody@example.com"}, format="json")
        self.assertEqual(unknown.data["detail"], r.data["detail"])  # no account enumeration
        bad = self.client.post("/api/auth/password-reset/confirm/", {"uid": uid, "token": "bad", "password": "N3w-Secure-Pass!"}, format="json")
        self.assertEqual(bad.status_code, 400)
        ok = self.client.post("/api/auth/password-reset/confirm/", {"uid": uid, "token": token, "password": "N3w-Secure-Pass!"}, format="json")
        self.assertEqual(ok.status_code, 200, ok.content)
        self.assertEqual(self.client.post("/api/auth/login/", {"email": "aiza@example.com", "password": "N3w-Secure-Pass!"}, format="json").status_code, 200)


class InterviewFlowTests(Base):
    def test_full_flow_and_report(self):
        self.auth(self.register())
        iv = self.start_interview(skills="Django, React")
        self.assertEqual(len(iv["questions"]), 5)
        self.assertEqual(len({q["text"] for q in iv["questions"]}), 5)
        self.assertEqual(iv["source_label"].startswith("Question bank"), True)
        # answer first question strongly, second weakly, leave the rest unanswered
        q1, q2 = iv["questions"][0], iv["questions"][1]
        r = self.client.post(f"/api/interviews/{iv['id']}/answers/", {"question": q1["id"], "text": STRONG, "time_spent_seconds": 50}, format="json")
        self.assertEqual(r.status_code, 200)
        self.client.post(f"/api/interviews/{iv['id']}/answers/", {"question": q2["id"], "text": "dont know"}, format="json")
        # resume: saved answers persist in the backend
        detail = self.client.get(f"/api/interviews/{iv['id']}/")
        self.assertEqual(detail.data["questions"][0]["answer"]["text"], STRONG)
        self.assertEqual(self.client.get(f"/api/interviews/{iv['id']}/report/").status_code, 400)
        done = self.client.post(f"/api/interviews/{iv['id']}/complete/", {"elapsed_seconds": 420}, format="json")
        self.assertEqual(done.status_code, 200, done.content)
        self.assertEqual(done.data["source"], "fallback")
        rep = self.client.get(f"/api/interviews/{iv['id']}/report/").data
        self.assertEqual(rep["report"]["source"], "fallback")
        self.assertIn("not AI", rep["report"]["source_label"])
        self.assertEqual(rep["report"]["answered_count"], 2)
        self.assertEqual(len(rep["questions"]), 5)
        scores = [q["assessment"]["overall_score"] for q in rep["questions"]]
        self.assertGreater(scores[0], scores[1])
        self.assertEqual(scores[2:], [0, 0, 0])
        self.assertTrue(0 <= rep["report"]["overall_score"] <= 100)
        # finishing twice is idempotent
        again = self.client.post(f"/api/interviews/{iv['id']}/complete/", {}, format="json")
        self.assertTrue(again.data.get("already_completed"))
        # cannot change answers after completion
        late = self.client.post(f"/api/interviews/{iv['id']}/answers/", {"question": q1["id"], "text": "x"}, format="json")
        self.assertEqual(late.status_code, 400)
        # history + analytics
        hist = self.client.get("/api/interviews/").data["results"]
        self.assertEqual(hist[0]["score"], rep["report"]["overall_score"])
        dash = self.client.get("/api/analytics/dashboard/").data
        self.assertEqual(dash["totals"]["interviews_completed"], 1)
        self.assertEqual(len(dash["skills"]), 5)
        prog = self.client.get("/api/analytics/progress/").data
        self.assertEqual(prog["completion"]["completed"], 1)
        # delete removes data and progress
        self.assertEqual(self.client.delete(f"/api/interviews/{iv['id']}/").status_code, 204)
        self.assertEqual(self.client.get("/api/analytics/dashboard/").data["totals"]["interviews_completed"], 0)

    def test_users_cannot_access_each_others_records(self):
        a = self.register("a@example.com", "User A")
        b = self.register("b@example.com", "User B")
        self.auth(a)
        iv = self.start_interview()
        qid = iv["questions"][0]["id"]
        self.auth(b)
        self.assertEqual(self.client.get(f"/api/interviews/{iv['id']}/").status_code, 404)
        self.assertEqual(self.client.get(f"/api/interviews/{iv['id']}/report/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/interviews/{iv['id']}/").status_code, 404)
        self.assertEqual(self.client.post(f"/api/interviews/{iv['id']}/answers/", {"question": qid, "text": "hi"}, format="json").status_code, 404)
        self.assertEqual(self.client.post(f"/api/interviews/{iv['id']}/complete/", {}, format="json").status_code, 404)
        self.assertEqual(self.client.get("/api/interviews/").data["count"], 0)

    def test_every_interview_type_generates_requested_count(self):
        self.auth(self.register())
        for t in ["technical", "hr", "behavioral", "coding", "general", "communication"]:
            for role in ["Backend Developer", "Data Analyst", "Marketing Manager"]:
                iv = self.start_interview(interview_type=t, job_title=role, question_count=10)
                self.assertEqual(len(iv["questions"]), 10, (t, role))
                self.assertEqual(len({q["text"] for q in iv["questions"]}), 10, (t, role))

    def test_validation_errors(self):
        self.auth(self.register())
        r = self.client.post("/api/interviews/", {"job_title": "", "interview_type": "nonsense", "difficulty": "beginner", "question_count": 99, "duration_minutes": 1}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("errors", r.data)

    def test_question_bank_search_and_filters(self):
        self.auth(self.register())
        r = self.client.get("/api/questions/", {"category": "behavioral", "difficulty": "beginner"})
        self.assertGreater(r.data["count"], 0)
        self.assertTrue(all(q["category"] == "behavioral" for q in r.data["results"]))
        r = self.client.get("/api/questions/", {"q": "REST API"})
        self.assertGreater(r.data["count"], 0)
        r = self.client.get("/api/questions/", {"job_role": "Data Analyst"})
        self.assertTrue(all(q["job_role"] in ("Data Analyst", "General") for q in r.data["results"]))
        f = self.client.get("/api/questions/filters/").data
        self.assertIn("Data Analyst", f["job_roles"])
        s = self.client.get("/api/analytics/search/", {"q": "django"}).data
        self.assertIn("questions", s)


class AITests(Base):
    AI_RESPONSE = {"summary": "Good work.", "strengths": ["Clear"], "weaknesses": ["Short"],
                   "recommendations": [{"title": "Add detail", "detail": "More examples", "practice_category": "technical"}],
                   "questions": [{"index": 0, "relevance": 80, "technical": 70, "structure": 75, "communication": 85, "clarity": 78,
                                  "feedback": "Solid.", "strengths": ["Specific"], "improvements": ["Add metrics"],
                                  "missing_concepts": ["indexing"], "improved_answer": "I profiled the queries and added an index."}]}

    @override_settings(AI_API_KEY="test-key")
    def test_ai_path_is_labelled_ai(self):
        self.auth(self.register())
        with mock.patch("interviews.services.question_generator.chat_json", side_effect=__import__("assessments.services.ai_client", fromlist=["x"]).AIUnavailable("down")):
            iv = self.start_interview(question_count=3)
        self.assertEqual(iv["question_source"], "question_bank")  # AI question generation failed -> bank
        self.client.post(f"/api/interviews/{iv['id']}/answers/", {"question": iv["questions"][0]["id"], "text": STRONG}, format="json")
        with mock.patch("assessments.services.evaluator.chat_json", return_value=self.AI_RESPONSE):
            self.client.post(f"/api/interviews/{iv['id']}/complete/", {}, format="json")
        rep = self.client.get(f"/api/interviews/{iv['id']}/report/").data
        self.assertEqual(rep["report"]["source"], "ai")
        self.assertEqual(rep["report"]["source_label"], "AI-generated feedback")
        self.assertEqual(rep["questions"][0]["assessment"]["improved_answer_type"], "model_answer")
        self.assertEqual(rep["questions"][0]["assessment"]["relevance_score"], 80)

    @override_settings(AI_API_KEY="test-key")
    def test_ai_failure_falls_back_and_says_so(self):
        from assessments.services.ai_client import AIUnavailable
        self.auth(self.register())
        with mock.patch("interviews.services.question_generator.chat_json", side_effect=AIUnavailable("down")):
            iv = self.start_interview(question_count=3)
        self.client.post(f"/api/interviews/{iv['id']}/answers/", {"question": iv["questions"][0]["id"], "text": STRONG}, format="json")
        with mock.patch("assessments.services.evaluator.chat_json", side_effect=AIUnavailable("down")):
            self.client.post(f"/api/interviews/{iv['id']}/complete/", {}, format="json")
        rep = self.client.get(f"/api/interviews/{iv['id']}/report/").data["report"]
        self.assertEqual(rep["source"], "fallback")
        self.assertIn("rule-based", rep["source_note"])

    @override_settings(AI_API_KEY="test-key")
    def test_malformed_ai_output_falls_back(self):
        self.auth(self.register())
        from assessments.services.ai_client import AIUnavailable
        with mock.patch("interviews.services.question_generator.chat_json", side_effect=AIUnavailable("x")):
            iv = self.start_interview(question_count=3)
        self.client.post(f"/api/interviews/{iv['id']}/answers/", {"question": iv["questions"][0]["id"], "text": STRONG}, format="json")
        with mock.patch("assessments.services.evaluator.chat_json", return_value={"questions": [{"index": 0}]}):
            self.client.post(f"/api/interviews/{iv['id']}/complete/", {}, format="json")
        self.assertEqual(self.client.get(f"/api/interviews/{iv['id']}/report/").data["report"]["source"], "fallback")

    @override_settings(AI_API_KEY="test-key")
    def test_ai_disabled_in_privacy_settings(self):
        self.auth(self.register())
        self.client.patch("/api/auth/me/", {"profile": {"allow_ai_processing": False}}, format="json")
        iv = self.start_interview(question_count=3)
        self.client.post(f"/api/interviews/{iv['id']}/answers/", {"question": iv["questions"][0]["id"], "text": STRONG}, format="json")
        with mock.patch("assessments.services.evaluator.chat_json") as m:
            self.client.post(f"/api/interviews/{iv['id']}/complete/", {}, format="json")
            m.assert_not_called()
        self.assertIn("privacy", self.client.get(f"/api/interviews/{iv['id']}/report/").data["report"]["source_note"])


class AvatarTests(Base):
    def _png(self):
        import io
        from PIL import Image
        buf = io.BytesIO()
        Image.new("RGB", (8, 8), "#116466").save(buf, "PNG")
        buf.seek(0)
        buf.name = "me.png"
        buf.content_type = "image/png"
        return buf

    def test_avatar_upload_and_rejects_non_images(self):
        import tempfile
        from django.core.files.uploadedfile import SimpleUploadedFile
        with override_settings(MEDIA_ROOT=tempfile.mkdtemp()):
            self.auth(self.register())
            r = self.client.patch("/api/auth/me/", {"profile.avatar": SimpleUploadedFile("me.png", self._png().read(), content_type="image/png")}, format="multipart")
            self.assertEqual(r.status_code, 200, r.content)
            self.assertTrue(r.data["profile"]["avatar_url"].endswith(".png") or "avatars/" in r.data["profile"]["avatar_url"])
            bad = self.client.patch("/api/auth/me/", {"profile.avatar": SimpleUploadedFile("x.txt", b"hello", content_type="text/plain")}, format="multipart")
            self.assertEqual(bad.status_code, 400)

    def test_delete_account_requires_password(self):
        self.auth(self.register())
        self.assertEqual(self.client.delete("/api/auth/me/", {"password": "wrong"}, format="json").status_code, 400)
        self.assertEqual(self.client.delete("/api/auth/me/", {"password": PASSWORD}, format="json").status_code, 204)
