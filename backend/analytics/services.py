"""Progress analytics computed from the user's own completed interview reports."""
import math
from collections import defaultdict
from datetime import timedelta

from django.utils import timezone

from assessments.models import PerformanceReport
from .models import UserProgress

SKILL_FIELDS = {"communication": "communication_score", "technical": "technical_score", "relevance": "relevance_score",
                "structure": "structure_score", "clarity": "clarity_score"}
SKILL_LABELS = dict(UserProgress.SKILLS)
SKILL_TIPS = {
    "communication": "Use shorter sentences, cut filler words and keep a professional tone.",
    "technical": "Review the core concepts shown in your reports and explain them with an example.",
    "relevance": "Answer the question directly in your first sentence before adding detail.",
    "structure": "practice STAR for stories and definition-example-trade-off for technical answers.",
    "clarity": "Replace hedging with direct statements and describe what YOU did.",
}
SKILL_PRACTICE = {"communication": "communication", "technical": "technical", "relevance": "general", "structure": "behavioral", "clarity": "hr"}


def completed_reports(user):
    return list(PerformanceReport.objects.filter(interview__user=user, interview__status="completed")
                .select_related("interview").order_by("interview__completed_at", "id"))


def refresh_progress(user):
    """Recompute UserProgress rows from all completed reports (keeps data right after deletions too)."""
    reports = completed_reports(user)
    if not reports:
        UserProgress.objects.filter(user=user).delete()
        return
    for skill, field in SKILL_FIELDS.items():
        values = [getattr(r, field) for r in reports]
        UserProgress.objects.update_or_create(user=user, skill=skill, defaults={
            "latest_score": values[-1], "previous_score": values[-2] if len(values) > 1 else None,
            "average_score": round(sum(values) / len(values), 1), "best_score": max(values), "sessions": len(values)})


def _improvement(reports):
    n = len(reports)
    if n < 2:
        return {"points": None, "percent": None}
    k = min(3, n // 2)
    earlier = sum(r.overall_score for r in reports[:k]) / k
    recent = sum(r.overall_score for r in reports[-k:]) / k
    points = round(recent - earlier, 1)
    return {"points": points, "percent": round(points / earlier * 100, 1) if earlier else None}


def skills_overview(user):
    return [{"skill": p.skill, "label": SKILL_LABELS[p.skill], "latest": p.latest_score, "previous": p.previous_score,
             "average": round(p.average_score), "best": p.best_score, "change": None if p.previous_score is None else p.latest_score - p.previous_score}
            for p in UserProgress.objects.filter(user=user)]


def recommended_sessions(user, skills):
    profile = user.profile
    if not skills:
        role = profile.target_role or "your target role"
        return [{"title": "Warm up with an HR interview", "reason": f"A short HR session is the quickest way to get a first baseline for {role}.",
                 "interview_type": "hr", "difficulty": "beginner"},
                {"title": "Try a technical round", "reason": "Technical questions show which concepts to review first.",
                 "interview_type": "technical", "difficulty": "beginner"},
                {"title": "practice behavioral stories", "reason": "Behavioral questions are asked in nearly every interview.",
                 "interview_type": "behavioral", "difficulty": "beginner"}]
    recs = []
    for s in sorted(skills, key=lambda x: x["average"])[:3]:
        diff = "beginner" if s["average"] < 50 else "intermediate" if s["average"] < 75 else "advanced"
        recs.append({"title": f"Improve {s['label'].lower()}", "reason": f"Your average is {s['average']}/100. {SKILL_TIPS[s['skill']]}",
                     "interview_type": SKILL_PRACTICE[s["skill"]], "difficulty": diff})
    return recs


def dashboard(user):
    reports = completed_reports(user)
    skills = skills_overview(user)
    from interviews.models import Interview
    in_progress = Interview.objects.filter(user=user, status="in_progress").order_by("-started_at").first()
    total_seconds = sum(r.interview.elapsed_seconds for r in reports)
    recent = [{"id": r.interview_id, "job_title": r.interview.job_title, "interview_type": r.interview.interview_type,
               "completed_at": r.interview.completed_at, "score": r.overall_score, "source": r.source} for r in reversed(reports[-5:])]
    weak = [{"skill": s["skill"], "label": s["label"], "score": s["average"], "tip": SKILL_TIPS[s["skill"]]}
            for s in sorted(skills, key=lambda x: x["average"]) if s["average"] < 70][:3]
    return {
        "totals": {"interviews_completed": len(reports), "average_score": round(sum(r.overall_score for r in reports) / len(reports)) if reports else None,
                   "best_score": max((r.overall_score for r in reports), default=None),
                   "practice_hours": round(total_seconds / 3600, 1), "practice_minutes": round(total_seconds / 60),
                   "improvement": _improvement(reports)},
        "recent": recent,
        "trend": [{"label": r.interview.completed_at.strftime("%d %b"), "score": r.overall_score} for r in reports[-10:]],
        "skills": skills, "weaknesses": weak, "recommended": recommended_sessions(user, skills),
        "in_progress": {"id": in_progress.id, "job_title": in_progress.job_title, "interview_type": in_progress.interview_type} if in_progress else None,
        "latest_recommendations": reports[-1].recommendations[:3] if reports else [],
    }


def _bucket(reports, key_fn, label_fn, keys):
    groups = defaultdict(list)
    for r in reports:
        groups[key_fn(r.interview.completed_at)].append(r.overall_score)
    return [{"label": label_fn(k), "sessions": len(groups[k]), "average": round(sum(groups[k]) / len(groups[k])) if groups[k] else None} for k in keys]


def progress(user):
    from interviews.models import Interview
    reports = completed_reports(user)
    now = timezone.now()
    week_start = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    week_keys = [(week_start - timedelta(weeks=i)).date() for i in range(7, -1, -1)]
    wk = lambda d: (d - timedelta(days=d.weekday())).date()
    months = []
    y, m = now.year, now.month
    for _ in range(6):
        months.append((y, m))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    months.reverse()
    status_counts = {s: Interview.objects.filter(user=user, status=s).count() for s in ("completed", "in_progress", "abandoned")}
    total = sum(status_counts.values())
    by_type = defaultdict(list)
    for r in reports:
        by_type[r.interview.get_interview_type_display()].append(r.overall_score)
    skills = skills_overview(user)
    first = reports[0] if reports else None
    improvement_by_skill = []
    for s in skills:
        start = getattr(first, SKILL_FIELDS[s["skill"]]) if first else None
        improvement_by_skill.append({**s, "first": start, "gain": None if start is None else s["latest"] - start})
    ranked = sorted(skills, key=lambda x: x["average"])
    return {
        "trend": [{"id": r.interview_id, "label": r.interview.completed_at.strftime("%d %b"), "score": r.overall_score, "title": r.interview.job_title,
                   "communication": r.communication_score, "technical": r.technical_score, "structure": r.structure_score} for r in reports],
        "average_trend": [{"label": r.interview.completed_at.strftime("%d %b"),
                           "average": round(sum(x.overall_score for x in reports[: i + 1]) / (i + 1))} for i, r in enumerate(reports)],
        "weekly": _bucket(reports, wk, lambda d: d.strftime("%d %b"), week_keys),
        "monthly": _bucket(reports, lambda d: (d.year, d.month), lambda k: f"{['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][k[1]-1]} {k[0]}", months),
        "completion": {**status_counts, "total": total, "completion_rate": round(status_counts["completed"] / total * 100) if total else 0,
                       "answer_rate": round(sum(r.answered_count for r in reports) / max(sum(r.total_questions for r in reports), 1) * 100) if reports else 0},
        "by_type": [{"label": k, "average": round(sum(v) / len(v)), "sessions": len(v)} for k, v in by_type.items()],
        "skills": improvement_by_skill,
        "strongest": list(reversed(ranked[-3:])) if skills else [], "weakest": ranked[:3] if skills else [],
        "improvement": _improvement(reports),
    }
