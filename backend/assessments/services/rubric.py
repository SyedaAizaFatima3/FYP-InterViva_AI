"""Explainable, deterministic answer rubric (the fallback evaluator).

This is NOT an AI model. It scores *the text of the answer* with transparent rules so every number can
be traced to a signal (keyword coverage, structure markers, sentence length, filler words, ...).
Identical input always gives identical output. Limits: it cannot verify factual correctness, and
"confidence & clarity" is inferred from wording only (no audio or video is analysed).
"""
import math
import re

DIMENSIONS = ["relevance", "technical", "structure", "communication", "clarity"]

# Weighted contribution of each dimension to the overall answer score, by interview category.
WEIGHTS = {
    "technical":     {"relevance": .30, "technical": .30, "structure": .15, "communication": .15, "clarity": .10},
    "coding":        {"relevance": .30, "technical": .30, "structure": .15, "communication": .15, "clarity": .10},
    "behavioral":    {"relevance": .25, "technical": .10, "structure": .30, "communication": .20, "clarity": .15},
    "hr":            {"relevance": .30, "technical": .10, "structure": .20, "communication": .25, "clarity": .15},
    "general":       {"relevance": .30, "technical": .20, "structure": .20, "communication": .20, "clarity": .10},
    "communication": {"relevance": .25, "technical": .05, "structure": .20, "communication": .35, "clarity": .15},
}

TARGET_WORDS = {"behavioral": (90, 280), "hr": (60, 220), "communication": (60, 220),
                "technical": (60, 240), "coding": (50, 260), "general": (60, 240)}

STOPWORDS = set("""a an the and or but if then than that this those these of to in on at for from by with about as is are was were be been
being do does did how what why when where which who whom you your yours i me my we our they them their it its can could would should
will shall may might must tell describe explain give example please between into over under not no yes so such""".split())

FILLERS = ["um", "uh", "like", "you know", "basically", "actually", "literally", "sort of", "kind of", "i mean", "stuff", "things like that"]
HEDGES = ["i think maybe", "maybe", "i guess", "not sure", "i don't know", "i dont know", "probably", "perhaps", "might be",
          "i suppose", "sort of", "kind of", "i hope", "i'm not certain", "i am not sure", "a little bit"]
SLANG = ["gonna", "wanna", "gotta", "dunno", "lol", "ya ", "yeah", "kinda", "sorta", "cuz", "bro", "dude", "stuff"]
ACTION_VERBS = ["led", "built", "created", "designed", "implemented", "developed", "improved", "reduced", "increased", "managed",
                "organized", "resolved", "analyzed", "delivered", "launched", "optimized", "tested", "fixed", "wrote", "coordinated",
                "decided", "learned", "introduced", "automated", "mentored", "collaborated", "planned", "debugged"]
CONNECTORS = ["first", "firstly", "second", "secondly", "third", "then", "next", "after that", "finally", "because", "therefore",
              "however", "for example", "for instance", "as a result", "in addition", "also", "so that", "which means", "in summary",
              "overall", "in conclusion", "although", "while", "whereas", "on the other hand"]
CLOSERS = ["in summary", "overall", "in conclusion", "as a result", "therefore", "the outcome", "the result", "in the end", "to sum up", "i learned"]
EXAMPLE_MARKERS = ["for example", "for instance", "such as", "e.g.", "one time", "in my project", "in a project", "at my", "when i", "i once"]
STAR = {
    "situation": ["situation", "context", "when i was", "while working", "during", "at my", "in my project", "last year", "last semester", "we were"],
    "task": ["task", "my role", "i was responsible", "my goal", "needed to", "had to", "was asked", "objective", "responsible for"],
    "action": ["i decided", "i created", "i built", "i implemented", "i started", "i organized", "i talked", "i analyzed", "i led",
               "i proposed", "i worked", "i wrote", "i set up", "i developed", "i spoke", "i reached out", "i took", "so i "],
    "result": ["as a result", "the result", "the outcome", "resulted in", "we achieved", "it improved", "reduced", "increased",
               "delivered", "successfully", "learned", "which led to", "ended up"],
}


def _clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def _stem(word):
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)]
    return word


def _tokens(text):
    return re.findall(r"[a-z0-9][a-z0-9+#.'/-]*", text.lower())


def _contains(text_lower, stems, phrase):
    phrase = phrase.lower().strip()
    if " " in phrase or len(phrase) <= 3:
        return phrase in text_lower
    return _stem(phrase) in stems or phrase in text_lower


def _count_phrases(text_lower, phrases):
    return sum(len(re.findall(r"(?<![a-z])" + re.escape(p.strip()) + r"(?![a-z])", text_lower)) for p in phrases)


def analyze(text, question_text="", keywords=None, category="technical"):
    """Return all measurable signals for one answer."""
    text = (text or "").strip()
    keywords = keywords or []
    words = _tokens(text)
    n = len(words)
    lower = text.lower()
    stems = {_stem(w) for w in words}
    sentences = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    sentence_count = len(sentences)
    avg_sentence = n / sentence_count if sentence_count else 0

    star_terms = {"situation", "task", "action", "result"}
    topic_keywords = [k for k in keywords if k.lower() not in star_terms]
    matched = [k for k in topic_keywords if _contains(lower, stems, k)]
    missing = [k for k in topic_keywords if k not in matched]
    coverage = len(matched) / len(topic_keywords) if topic_keywords else None

    q_terms = {_stem(w) for w in _tokens(question_text) if w not in STOPWORDS and len(w) > 3}
    q_overlap = len(q_terms & stems) / len(q_terms) if q_terms else 0.0
    first_sentence = _stem_set(sentences[0]) if sentences else set()
    direct = bool(q_terms & first_sentence) or any(_contains(sentences[0].lower(), first_sentence, k) for k in matched) if sentences else False

    star_found = {k: any(p in lower for p in v) for k, v in STAR.items()}
    fillers = _count_phrases(lower, [f for f in FILLERS if f not in ("like",)]) + len(re.findall(r"\blike\b(?=\s*,)", lower))
    hedges = _count_phrases(lower, HEDGES)
    slang = sum(1 for s in SLANG if s in lower)
    action_verbs = sum(1 for v in ACTION_VERBS if v in stems or v in words)
    first_person = len(re.findall(r"\bi\b", lower))
    numbers = len(re.findall(r"\b\d+(?:[.,]\d+)?%?", text))
    connectors = len({c for c in CONNECTORS if re.search(r"(?<![a-z])" + re.escape(c) + r"(?![a-z])", lower)})
    closer = any(c in lower for c in CLOSERS)
    example = any(m in lower for m in EXAMPLE_MARKERS)
    capital_ok = sum(1 for s in sentences if s.strip()[:1].isupper())
    ends_ok = bool(text) and text[-1] in ".!?)\"'"
    repeats = len(re.findall(r"\b(\w+)\s+\1\b", lower))
    return {
        "word_count": n, "sentence_count": sentence_count, "avg_sentence_length": round(avg_sentence, 1),
        "keyword_coverage": None if coverage is None else round(coverage, 2),
        "matched_keywords": matched, "missing_keywords": missing, "question_overlap": round(q_overlap, 2),
        "direct_opening": direct, "star": star_found, "filler_count": fillers, "hedge_count": hedges, "slang_count": slang,
        "action_verbs": action_verbs, "first_person": first_person, "numbers": numbers, "connectors": connectors,
        "has_closer": closer, "has_example": example,
        "lexical_diversity": round(len(set(words)) / n, 2) if n else 0,
        "capitalised_sentences": capital_ok, "ends_with_punctuation": ends_ok, "repeated_words": repeats,
    }


def _stem_set(sentence):
    return {_stem(w) for w in _tokens(sentence)}


def _length_score(n, category):
    lo, hi = TARGET_WORDS.get(category, (60, 240))
    if n <= 0:
        return 0.0
    if n < lo:
        return _clamp(n / lo) ** 1.2
    if n <= hi:
        return 1.0
    return _clamp(1 - (n - hi) / (hi * 2) * 0.5, 0.6, 1.0)


def _sentence_length_score(avg):
    if avg == 0:
        return 0.0
    if 12 <= avg <= 24:
        return 1.0
    if avg < 12:
        return _clamp(avg / 12, 0.35, 1.0)
    return _clamp(1 - (avg - 24) / 30, 0.35, 1.0)


def score_answer(text, question_text="", keywords=None, category="technical"):
    """Score one answer. Returns dict with the five dimension scores, overall, and the signals used."""
    sig = analyze(text, question_text, keywords, category)
    n = sig["word_count"]
    if n == 0:
        return {**{d: 0 for d in DIMENSIONS}, "overall": 0, "signals": sig, "answered": False}

    cov = sig["keyword_coverage"]
    cov_scaled = None if cov is None else _clamp(cov / 0.55)  # covering ~55% of expected concepts earns full marks
    if category == "behavioral":  # a story is relevant when it actually has the STAR parts
        star_ratio = sum(sig["star"].values()) / 4
        cov_scaled = star_ratio if cov_scaled is None else 0.5 * cov_scaled + 0.5 * star_ratio
    length = _length_score(n, category)
    q_overlap_scaled = _clamp(sig["question_overlap"] / 0.6)
    specifics = _clamp((sig["numbers"] + sig["action_verbs"] + (2 if sig["has_example"] else 0)) / 4)

    # Relevance: does the answer address what was asked?
    if cov_scaled is None:
        relevance = 0.6 * q_overlap_scaled + 0.25 * length + 0.15 * (1 if sig["direct_opening"] else 0.4)
    else:
        relevance = 0.55 * cov_scaled + 0.2 * q_overlap_scaled + 0.15 * length + 0.10 * (1 if sig["direct_opening"] else 0.4)

    # Technical knowledge (domain concepts) / evidence and specificity for non-technical categories.
    if category in ("technical", "coding", "general") and cov_scaled is not None:
        technical = 0.65 * cov_scaled + 0.20 * specifics + 0.15 * _clamp(n / 70)
    elif category in ("technical", "coding", "general"):
        technical = 0.5 * specifics + 0.3 * q_overlap_scaled + 0.2 * _clamp(n / 70)
    else:
        technical = 0.5 * specifics + 0.3 * (1 if sig["has_example"] else 0.2) + 0.2 * (cov_scaled if cov_scaled is not None else q_overlap_scaled)

    # Structure: length adequacy, logical connectors, organisation (STAR for behavioural), closing statement.
    connector_score = _clamp(sig["connectors"] / 3)
    if category == "behavioral":
        organisation = sum(sig["star"].values()) / 4
    else:
        organisation = _clamp(sig["sentence_count"] / 4)
    structure = 0.30 * length + 0.30 * connector_score + 0.25 * organisation + 0.15 * (1 if sig["has_closer"] else 0.4)

    # Communication: sentence length, vocabulary variety, filler words, mechanics, professional tone.
    filler_rate = sig["filler_count"] / max(n, 1) * 100
    filler_score = 1 - _clamp(filler_rate / 5)
    mech = (0.5 * (sig["capitalised_sentences"] / max(sig["sentence_count"], 1)) + 0.3 * (1 if sig["ends_with_punctuation"] else 0)
            + 0.2 * (1 - _clamp(sig["repeated_words"] / 3)))
    diversity = _clamp(sig["lexical_diversity"] / 0.65) if n >= 25 else 0.7
    tone = 1 - _clamp(sig["slang_count"] / 3)
    communication = (0.30 * _sentence_length_score(sig["avg_sentence_length"]) + 0.25 * diversity + 0.20 * filler_score
                     + 0.15 * mech + 0.10 * tone)

    # Confidence & clarity (wording-based indicator): hedging vs ownership, directness, readability.
    hedge_rate = sig["hedge_count"] / max(n, 1) * 100
    assertive = 0.6 * (1 - _clamp(hedge_rate / 4)) + 0.4 * _clamp((sig["action_verbs"] + min(sig["first_person"], 3)) / 4)
    clarity = 0.5 * assertive + 0.3 * (1 if sig["direct_opening"] else 0.5) + 0.2 * _sentence_length_score(sig["avg_sentence_length"])

    scores = {"relevance": relevance, "technical": technical, "structure": structure,
              "communication": communication, "clarity": clarity}
    thin = _clamp(n / 15)  # answers under ~15 words cannot demonstrate much
    scores = {k: int(round(100 * _clamp(v) * thin)) for k, v in scores.items()}
    return {**scores, "overall": overall_from(scores, category), "signals": sig, "answered": True}


def overall_from(scores, category):
    weights = WEIGHTS.get(category, WEIGHTS["general"])
    return int(round(sum(scores[d] * w for d, w in weights.items())))


# ----------------------------------------------------------------- feedback text
DIM_LABELS = {"relevance": "Relevance", "technical": "Technical knowledge", "structure": "Answer structure",
              "communication": "Communication", "clarity": "Confidence & clarity"}


def build_feedback(result, category, question_keywords, key_points):
    """Human readable feedback derived only from measured signals."""
    sig = result["signals"]
    if not result["answered"]:
        return {"feedback": "No answer was submitted for this question, so it scored 0. Even a short structured attempt earns feedback.",
                "strengths": [], "improvements": ["Answer every question, even if briefly.", "Start with a one-sentence direct answer."],
                "missing_concepts": [k for k in (question_keywords or []) if k.lower() not in {"situation", "task", "action", "result"}][:5]}
    strengths, improvements = [], []
    n = sig["word_count"]
    lo, hi = TARGET_WORDS.get(category, (60, 240))
    if n < lo:
        improvements.append(f"Your answer is short ({n} words). Aim for roughly {lo}-{hi} words with at least one example.")
    elif n > hi * 1.4:
        improvements.append(f"Your answer is long ({n} words). Tighten it to the key points ({lo}-{hi} words).")
    else:
        strengths.append("Your answer length suits an interview response.")
    cov = sig["keyword_coverage"]
    if cov is not None:
        if cov >= 0.5:
            strengths.append("You covered a good share of the key concepts: " + ", ".join(sig["matched_keywords"][:4]) + ".")
        elif sig["missing_keywords"]:
            improvements.append("Mention more of the core concepts, such as: " + ", ".join(sig["missing_keywords"][:4]) + ".")
    if category == "behavioral":
        missing = [k for k, v in sig["star"].items() if not v]
        if not missing:
            strengths.append("You followed the STAR pattern (situation, task, action, result).")
        else:
            improvements.append("Use STAR: add the " + " and ".join(missing) + " part of your story.")
    if sig["connectors"] >= 3:
        strengths.append("You used linking words that make your reasoning easy to follow.")
    elif result["structure"] < 60:
        improvements.append("organize the answer in steps using words like first, then, because and finally.")
    if not sig["has_example"] and sig["numbers"] == 0:
        improvements.append("Add a specific example or a number (size, time saved, users) to make the answer credible.")
    else:
        strengths.append("You supported your answer with specifics.")
    if sig["filler_count"] >= 3:
        improvements.append(f"Reduce filler words ({sig['filler_count']} found, e.g. 'basically', 'kind of').")
    if sig["hedge_count"] >= 2:
        improvements.append("Replace hedging phrases ('maybe', 'I guess') with direct statements to sound more confident.")
    elif sig["action_verbs"] >= 2:
        strengths.append("You used action verbs that show ownership of your work.")
    if sig["avg_sentence_length"] > 30:
        improvements.append("Break long sentences into shorter ones (aim for 12-24 words).")
    if not sig["direct_opening"]:
        improvements.append("Open with a direct one-sentence answer to the question, then explain.")
    if sig["slang_count"]:
        improvements.append("Use more professional wording and avoid casual slang.")
    best = max(DIMENSIONS, key=lambda d: result[d])
    worst = min(DIMENSIONS, key=lambda d: result[d])
    feedback = (f"Overall {result['overall']}/100. Strongest area: {DIM_LABELS[best]} ({result[best]}). "
                f"Biggest opportunity: {DIM_LABELS[worst]} ({result[worst]}).")
    return {"feedback": feedback, "strengths": strengths[:4], "improvements": improvements[:5],
            "missing_concepts": sig["missing_keywords"][:5]}


def build_outline(category, key_points, missing_concepts):
    """Improved-answer *outline* (explicitly not a model answer) for the rule-based evaluator."""
    if key_points:
        steps = list(key_points)
    elif category == "behavioral":
        steps = ["Situation: set the scene in one or two sentences", "Task: what you were responsible for",
                 "Action: the specific steps YOU took", "Result: a measurable outcome and what you learned"]
    elif category in ("technical", "coding"):
        steps = ["Give a one-sentence definition or direct answer", "Explain how it works with a short example",
                 "State a trade-off, limitation or when you would use it", "Close with a one-line summary"]
    else:
        steps = ["Answer directly in one sentence", "Support it with a specific example from your experience",
                 "Link it to the role you are applying for"]
    text = "Suggested answer outline:\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))
    if missing_concepts:
        text += "\nWork in these concepts naturally: " + ", ".join(missing_concepts) + "."
    return text
