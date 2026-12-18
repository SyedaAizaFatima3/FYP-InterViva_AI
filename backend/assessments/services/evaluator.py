"""Orchestrates answer evaluation: AI provider when available, rule-based rubric otherwise."""
import logging
import statistics

from django.conf import settings
from django.db import transaction

from ..models import AnswerAssessment, PerformanceReport
from . import rubric
from .ai_client import AIUnavailable, ai_configured, chat_json

logger = logging.getLogger(__name__)
DIMS = rubric.DIMENSIONS

SYSTEM_PROMPT = """You are an experienced interview coach evaluating a candidate's written interview answers.
Score each answer from 0 to 100 on five dimensions using this rubric:
- relevance: does the answer address the question asked?
- technical: accuracy and depth of domain knowledge (for non-technical questions: specificity and evidence)
- structure: logical order, use of examples, STAR for behavioural questions, clear conclusion
- communication: grammar, concision, professional tone, vocabulary
- clarity: confident, direct wording (judge from text only; you cannot hear or see the candidate)
Be fair, specific and constructive. Do not invent facts about the candidate. Respond with JSON only, no markdown, using exactly:
{"summary": str, "strengths": [str], "weaknesses": [str],
 "recommendations": [{"title": str, "detail": str, "practice_category": "technical|coding|hr|behavioral|general|communication"}],
 "questions": [{"index": int, "relevance": int, "technical": int, "structure": int, "communication": int, "clarity": int,
   "feedback": str, "strengths": [str], "improvements": [str], "missing_concepts": [str], "improved_answer": str}]}
"improved_answer" must be a better version of the candidate's own answer, written in first person, using only details the candidate gave or generic professional phrasing."""


def _as_int(value):
    return int(max(0, min(100, round(float(value)))))


def _as_list(value, limit=6):
    return [str(v)[:300] for v in value][:limit] if isinstance(value, list) else []


def evaluate_interview(interview):
    """Create AnswerAssessment rows and the PerformanceReport for a completed interview."""
    questions = list(interview.questions.select_related("answer").order_by("order"))
    profile = getattr(interview.user, "profile", None)
    ai_allowed = ai_configured() and (profile is None or profile.allow_ai_processing)
    per_question, summary_block, source, note, model_name = None, None, "fallback", "", ""
    if ai_allowed:
        try:
            per_question, summary_block = _evaluate_with_ai(interview, questions)
            source, model_name = "ai", settings.AI_MODEL
        except (AIUnavailable, KeyError, TypeError, ValueError) as exc:
            logger.warning("AI evaluation failed, using fallback: %s", exc)
            note = "The AI provider could not be reached or returned an unusable response, so the rule-based evaluator was used."
    elif ai_configured():
        note = "AI processing is turned off in your privacy settings, so the rule-based evaluator was used."
    else:
        note = "No AI provider is configured on this server, so the rule-based evaluator was used."
    if per_question is None:
        per_question = _evaluate_with_rubric(questions)

    with transaction.atomic():
        rows = []
        for q, data in zip(questions, per_question):
            ans = getattr(q, "answer", None)
            if ans is None:
                from interviews.models import InterviewAnswer
                ans = InterviewAnswer.objects.create(question=q, text="")
            AnswerAssessment.objects.update_or_create(answer=ans, defaults={
                "relevance_score": data["relevance"], "technical_score": data["technical"],
                "structure_score": data["structure"], "communication_score": data["communication"],
                "clarity_score": data["clarity"], "overall_score": data["overall"], "feedback": data["feedback"],
                "strengths": data["strengths"], "improvements": data["improvements"],
                "missing_concepts": data["missing_concepts"], "improved_answer": data["improved_answer"],
                "improved_answer_type": data["improved_answer_type"], "source": source,
                "signals": {**(data.get("signals") or {}), "word_count": len((ans.text or "").split())}})
            rows.append(data)
        report = _build_report(interview, questions, rows, summary_block, source, note, model_name)
    return report


# ------------------------------------------------------------------ rule based
def _evaluate_with_rubric(questions):
    out = []
    for q in questions:
        text = getattr(getattr(q, "answer", None), "text", "") or ""
        result = rubric.score_answer(text, q.text, q.keywords, q.category)
        fb = rubric.build_feedback(result, q.category, q.keywords, q.key_points)
        out.append({**{d: result[d] for d in DIMS}, "overall": result["overall"], **fb,
                    "improved_answer": rubric.build_outline(q.category, q.key_points, fb["missing_concepts"]),
                    "improved_answer_type": "outline", "signals": result["signals"]})
    return out


# ------------------------------------------------------------------ AI
def _evaluate_with_ai(interview, questions):
    answered = [(i, q) for i, q in enumerate(questions) if (getattr(getattr(q, "answer", None), "text", "") or "").strip()]
    result = {i: None for i in range(len(questions))}
    summary_block = {}
    if answered:
        lines = [f"Role: {interview.job_title}. Level: {interview.experience_level}. Interview type: {interview.interview_type}. "
                 f"Difficulty: {interview.difficulty}.", ""]
        for i, q in answered:
            lines += [f"[{i}] Question ({q.category}): {q.text}", f"[{i}] Candidate answer: {q.answer.text[:3000]}", ""]
        data = chat_json(SYSTEM_PROMPT, "\n".join(lines))
        for item in data["questions"]:
            idx = int(item["index"])
            if idx not in result:
                continue
            q = questions[idx]
            scores = {d: _as_int(item[d]) for d in DIMS}
            result[idx] = {**scores, "overall": rubric.overall_from(scores, q.category),
                           "feedback": str(item.get("feedback", ""))[:900], "strengths": _as_list(item.get("strengths")),
                           "improvements": _as_list(item.get("improvements")), "missing_concepts": _as_list(item.get("missing_concepts"), 5),
                           "improved_answer": str(item.get("improved_answer", ""))[:2500], "improved_answer_type": "model_answer", "signals": {}}
        if any(result[i] is None for i, _ in answered):
            raise ValueError("AI response did not cover every answered question.")
        summary_block = {"summary": str(data.get("summary", ""))[:1200], "strengths": _as_list(data.get("strengths")),
                         "weaknesses": _as_list(data.get("weaknesses")), "recommendations": _clean_recs(data.get("recommendations"))}
    out = []
    for i, q in enumerate(questions):
        if result[i] is None:  # unanswered question: handled by the rubric (scores 0)
            blank = rubric.score_answer("", q.text, q.keywords, q.category)
            fb = rubric.build_feedback(blank, q.category, q.keywords, q.key_points)
            result[i] = {**{d: 0 for d in DIMS}, "overall": 0, **fb, "improved_answer": rubric.build_outline(q.category, q.key_points, []),
                         "improved_answer_type": "outline", "signals": {}}
        out.append(result[i])
    return out, summary_block


VALID_CATEGORIES = {"technical", "coding", "hr", "behavioral", "general", "communication"}


def _clean_recs(recs):
    cleaned = []
    for r in (recs or [])[:5]:
        if isinstance(r, dict) and r.get("title"):
            cat = r.get("practice_category")
            cleaned.append({"title": str(r["title"])[:120], "detail": str(r.get("detail", ""))[:400],
                            "practice_category": cat if cat in VALID_CATEGORIES else "general"})
    return cleaned


# ------------------------------------------------------------------ report
RECOMMENDATION_LIBRARY = {
    "relevance": ("Answer the question directly", "Open with a one-sentence direct answer, then support it. Re-read the question before you finish.", "general"),
    "technical": ("Strengthen core concepts", "Review the concepts listed under each question and practice explaining them with a short example.", "technical"),
    "structure": ("practice a repeatable answer structure", "Use STAR for stories (Situation, Task, Action, Result) and definition, example, trade-off for technical questions.", "behavioral"),
    "communication": ("Polish your delivery", "Use shorter sentences (12-24 words), cut filler words and keep a professional tone.", "communication"),
    "clarity": ("Sound more confident", "Replace hedging ('I guess', 'maybe') with direct statements and say what YOU did using action verbs.", "hr"),
}


def _build_report(interview, questions, rows, summary_block, source, note, model_name):
    total = len(questions)
    answered = sum(1 for q in questions if (getattr(getattr(q, "answer", None), "text", "") or "").strip())
    avg = {d: int(round(statistics.fmean([r[d] for r in rows]))) if rows else 0 for d in DIMS}
    overall = int(round(statistics.fmean([r["overall"] for r in rows]))) if rows else 0
    ranked = sorted(DIMS, key=lambda d: avg[d])
    strengths = [f"{rubric.DIM_LABELS[d]} is a strength ({avg[d]}/100)." for d in reversed(ranked) if avg[d] >= 70][:3]
    weaknesses = [f"{rubric.DIM_LABELS[d]} needs work ({avg[d]}/100)." for d in ranked if avg[d] < 60][:3]
    if answered < total:
        weaknesses.append(f"{total - answered} of {total} questions were left unanswered, which lowers every score.")
    if not strengths:
        strengths = ["You completed the session, which is how progress starts."] if answered else []
    areas = [rubric.DIM_LABELS[d] for d in ranked[:2] if avg[d] < 75]
    recs = []
    for d in ranked[:3]:
        if avg[d] < 75:
            title, detail, cat = RECOMMENDATION_LIBRARY[d]
            recs.append({"title": title, "detail": detail, "practice_category": cat})
    concepts = []
    for r in rows:
        concepts += r.get("missing_concepts", [])
    if concepts:
        top = list(dict.fromkeys(concepts))[:6]
        recs.append({"title": "Review these concepts", "detail": "They were expected but missing in your answers: " + ", ".join(top) + ".",
                     "practice_category": interview.interview_type})
    if not recs:
        recs.append({"title": "Raise the difficulty", "detail": "Your scores are strong. Try the next difficulty level or a different interview type.",
                     "practice_category": interview.interview_type})
    summary = f"You answered {answered} of {total} questions for the {interview.job_title} interview and scored {overall}/100 overall."
    if source == "ai" and summary_block:
        summary = summary_block.get("summary") or summary
        strengths = summary_block.get("strengths") or strengths
        weaknesses = summary_block.get("weaknesses") or weaknesses
        recs = summary_block.get("recommendations") or recs
    report, _ = PerformanceReport.objects.update_or_create(interview=interview, defaults={
        "overall_score": overall, "communication_score": avg["communication"], "technical_score": avg["technical"],
        "relevance_score": avg["relevance"], "structure_score": avg["structure"], "clarity_score": avg["clarity"],
        "answered_count": answered, "total_questions": total, "summary": summary, "strengths": strengths,
        "weaknesses": weaknesses, "improvement_areas": areas, "recommendations": recs, "source": source,
        "source_note": note, "model_name": model_name})
    return report
