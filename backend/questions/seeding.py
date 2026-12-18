from .models import QuestionBank
from .seed_data import QUESTIONS


def seed_questions(model=QuestionBank):
    existing = set(model.objects.values_list("text", flat=True))
    new = []
    for role, category, difficulty, text, keywords, points, industry in QUESTIONS:
        if text in existing:
            continue
        new.append(model(text=text, category=category, difficulty=difficulty, job_role=role,
                         industry=industry or "Information Technology",
                         keywords=[k.strip() for k in keywords.split(",") if k.strip()],
                         key_points=[p.strip() for p in points.split("|") if p.strip()]))
    model.objects.bulk_create(new)
    return len(new)
