"""Personalised question generation: AI when configured, otherwise a profile-aware bank selector."""
import logging
import random
import re

from django.db.models import Q

from assessments.services.ai_client import AIUnavailable, ai_configured, chat_json
from questions.models import QuestionBank

logger = logging.getLogger(__name__)
LEVEL_INDEX = {"beginner": 0, "intermediate": 1, "advanced": 2}
RELATED = {"technical": ["coding", "general"], "coding": ["technical", "general"], "hr": ["behavioral", "general"],
           "behavioral": ["hr", "general"], "general": ["hr", "behavioral", "technical"], "communication": ["behavioral", "hr", "general"]}
TECH_VOCAB = ["react", "django", "python", "javascript", "typescript", "node", "sql", "postgresql", "mysql", "mongodb", "docker", "kubernetes",
              "aws", "azure", "git", "rest", "graphql", "html", "css", "java", "c++", "c#", "flask", "fastapi", "redux", "tailwind",
              "pandas", "numpy", "tableau", "power bi", "excel", "machine learning", "testing", "ci/cd", "agile", "scrum"]


ROLE_ALIASES = {
    "Frontend Developer": ["frontend", "front-end", "front end", "react", "vue", "angular", "ui developer", "web developer", "javascript"],
    "Backend Developer": ["backend", "back-end", "back end", "django", "node", "api", "python developer", "java developer", "server"],
    "Full-Stack Developer": ["full-stack", "full stack", "fullstack", "mern", "mean"],
    "Data Analyst": ["data analyst", "data analysis", "business analyst", "bi analyst", "analytics", "data scientist", "data engineer"],
    "Software Engineer": ["software", "engineer", "programmer", "developer", "sde", "devops", "qa"],
}


def canonical_roles(title):
    low = (title or "").lower()
    return [role for role, aliases in ROLE_ALIASES.items() if role.lower() in low or any(a in low for a in aliases)]


def _profile_skills(interview):
    skills = [s.strip() for s in re.split(r"[,;\n]", interview.skills or "") if s.strip()]
    return skills[:8]


def _job_description_terms(text):
    low = (text or "").lower()
    return [t for t in TECH_VOCAB if re.search(r"(?<![a-z])" + re.escape(t) + r"(?![a-z])", low)][:4]


def _template_questions(interview):
    """Questions built from the candidate's own profile, so each session feels personal."""
    role, items = interview.job_title, []
    cat = interview.interview_type
    skills = _profile_skills(interview)
    jd_terms = _job_description_terms(interview.job_description)
    if cat in ("technical", "coding", "general") and skills:
        s = skills[0]
        items.append((f"You list {s} among your skills. Describe a project where you used it and one trade-off or difficulty you faced.",
                      [s.lower(), "project", "trade-off", "challenge", "solution", "result"],
                      ["Name the project and your role", "Explain how you used the skill", "Describe one trade-off and the outcome"]))
    if cat in ("technical", "coding", "general") and jd_terms:
        t = jd_terms[0]
        items.append((f"The job description for this {role} role mentions {t}. How have you used it, or how would you get productive with it quickly?",
                      [t, "experience", "learn", "project", "practice", "documentation"],
                      ["Be honest about your experience level", "Give an example or a learning plan", "Link it to the role"]))
    if cat == "behavioral" and skills:
        items.append((f"Tell me about a time you used {skills[0]} to solve a real problem for a team, class or client.",
                      ["situation", "task", "action", "result", skills[0].lower()],
                      ["Situation and task", f"What you did with {skills[0]}", "Measurable result"]))
    if cat in ("hr", "general", "communication"):
        company = f" at {interview.company}" if interview.company else ""
        items.append((f"Why are you interested in the {role} role{company}, and how does it fit your career goals?",
                      ["motivation", "skills", "growth", "company", "goals", "contribute"],
                      ["Why this role", "Skills you bring", "How it fits your goals"]))
    if interview.education and cat in ("hr", "general", "behavioral"):
        items.append((f"How has your background in {interview.education} prepared you for a {role} position?",
                      ["education", "projects", "skills", "learned", "apply", "experience"],
                      ["Relevant coursework or projects", "Skills you gained", "How you will apply them"]))
    return items


def _pick_from_bank(interview, count, exclude_ids):
    cat, role, level = interview.interview_type, interview.job_title.lower(), LEVEL_INDEX.get(interview.difficulty, 0)
    aliases = {r.lower() for r in canonical_roles(interview.job_title)}
    skills = [s.lower() for s in _profile_skills(interview)]
    jd_terms = _job_description_terms(interview.job_description)

    def score(q, same_category):
        s = 0.0
        qrole = q.job_role.lower()
        if qrole == role:
            s += 4
        elif qrole == "general":
            s += 2
        elif qrole in aliases:
            s += 3.5
        s += max(0, 3 - 1.5 * abs(LEVEL_INDEX.get(q.difficulty, 0) - level))
        if q.industry.lower() == interview.industry.lower():
            s += 1.5
        blob = (q.text + " " + " ".join(q.keywords)).lower()
        s += sum(1 for sk in skills if sk in blob) * 1.5 + sum(1 for t in jd_terms if t in blob)
        if not same_category:
            s -= 3
        return s + random.random()  # shuffle ties so repeated sessions differ

    chosen = []
    for categories, same in (([cat], True), (RELATED.get(cat, []), False)):
        pool = QuestionBank.objects.filter(is_active=True, category__in=categories).exclude(id__in=exclude_ids)
        # Do not offer unrelated roles' technical questions when the category is role specific.
        pool = pool.filter(Q(job_role__iexact=interview.job_title) | Q(job_role="General") | Q(job_role__in=canonical_roles(interview.job_title)))
        ranked = sorted(pool, key=lambda q: score(q, same), reverse=True)
        for q in ranked:
            if len(chosen) >= count:
                break
            chosen.append(q)
            exclude_ids.add(q.id)
        if len(chosen) >= count:
            break
    if len(chosen) < count:  # last resort: any role in the same category
        rest = QuestionBank.objects.filter(is_active=True, category=cat).exclude(id__in=exclude_ids)
        for q in sorted(rest, key=lambda q: score(q, True), reverse=True)[: count - len(chosen)]:
            chosen.append(q)
    return chosen


def generate_for_interview(interview):
    """Return a list of question dicts (length == interview.question_count)."""
    n = interview.question_count
    ai_items = _generate_with_ai(interview) if _ai_allowed(interview) else []
    questions = list(ai_items)[:n]
    used_bank_ids = set()
    if len(questions) < n:
        # Up to ~30% of the non-AI part is built from the user's own profile; the rest from the bank.
        templates = _template_questions(interview)[: max(1, (n - len(questions)) * 3 // 10)] if len(questions) < n else []
        picked = _pick_from_bank(interview, n - len(questions) - len(templates), used_bank_ids)
        for q in picked:
            questions.append({"text": q.text, "category": q.category, "difficulty": q.difficulty, "source": "question_bank",
                              "bank_question": q, "keywords": q.keywords, "key_points": q.key_points})
        for text, kws, points in templates:
            questions.insert(random.randint(0, len(questions)), {"text": text, "category": interview.interview_type, "difficulty": interview.difficulty,
                                                                  "source": "template", "bank_question": None, "keywords": kws, "key_points": points})
        if len(questions) < n:  # still short (tiny bank): top up with any remaining bank questions
            more = _pick_from_bank(interview, n - len(questions), used_bank_ids | {q["bank_question"].id for q in questions if q.get("bank_question")})
            for q in more:
                questions.append({"text": q.text, "category": q.category, "difficulty": q.difficulty, "source": "question_bank",
                                  "bank_question": q, "keywords": q.keywords, "key_points": q.key_points})
    # Order from easier to harder within the session, keeping AI/template items stable.
    return questions[:n]


def _ai_allowed(interview):
    profile = getattr(interview.user, "profile", None)
    return ai_configured() and (profile is None or profile.allow_ai_processing)


AI_SYSTEM = """You write realistic job-interview questions. Respond with JSON only: {"questions":[{"text": str,
"category": "technical|coding|hr|behavioral|general|communication", "keywords": [str], "key_points": [str]}]}.
"keywords" are 4-7 concepts a strong answer should mention. "key_points" are 3 short bullet points describing a strong answer.
Questions must be answerable in writing in 1-3 minutes, specific to the role, and must not repeat each other."""


def _generate_with_ai(interview):
    prompt = (f"Write {interview.question_count} {interview.get_interview_type_display()} questions at {interview.difficulty} difficulty for a "
              f"{interview.job_title} candidate ({interview.experience_level} level) in the {interview.industry} industry"
              f"{' applying to ' + interview.company if interview.company else ''}. "
              f"Education: {interview.education or 'not given'}. Skills: {interview.skills or 'not given'}. "
              f"Job description: {(interview.job_description or 'not given')[:1500]}. Personalise at least half the questions to the candidate's skills and the job description.")
    try:
        data = chat_json(AI_SYSTEM, prompt, max_tokens=1800, temperature=0.7)
        items = []
        for q in data["questions"][: interview.question_count]:
            text = str(q["text"]).strip()
            if len(text) < 10:
                continue
            cat = q.get("category") if q.get("category") in {"technical", "coding", "hr", "behavioral", "general", "communication"} else interview.interview_type
            items.append({"text": text[:600], "category": cat, "difficulty": interview.difficulty, "source": "ai", "bank_question": None,
                          "keywords": [str(k)[:40] for k in q.get("keywords", [])][:8], "key_points": [str(k)[:160] for k in q.get("key_points", [])][:4]})
        return items
    except (AIUnavailable, KeyError, TypeError, ValueError) as exc:
        logger.warning("AI question generation failed, using question bank: %s", exc)
        return []
