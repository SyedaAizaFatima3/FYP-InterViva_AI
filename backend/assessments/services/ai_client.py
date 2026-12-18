"""Server-side client for any OpenAI-compatible Chat Completions API. Keys never leave the backend."""
import json
import re

import requests
from django.conf import settings


class AIUnavailable(Exception):
    """Raised when the AI provider is not configured or a request fails."""


def ai_configured():
    return bool(settings.AI_API_KEY)


def chat_json(system_prompt, user_prompt, max_tokens=2500, temperature=0.3):
    if not ai_configured():
        raise AIUnavailable("AI provider is not configured.")
    payload = {"model": settings.AI_MODEL, "temperature": temperature, "max_tokens": max_tokens,
               "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
               "response_format": {"type": "json_object"}}
    headers = {"Authorization": f"Bearer {settings.AI_API_KEY}", "Content-Type": "application/json"}
    url = f"{settings.AI_BASE_URL}/chat/completions"
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=settings.AI_TIMEOUT_SECONDS)
        if resp.status_code == 400 and "response_format" in resp.text:  # provider without JSON mode
            payload.pop("response_format")
            resp = requests.post(url, headers=headers, json=payload, timeout=settings.AI_TIMEOUT_SECONDS)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
    except (requests.RequestException, KeyError, IndexError, ValueError) as exc:
        raise AIUnavailable(f"AI request failed ({type(exc).__name__}).") from exc
    return parse_json(content)


def parse_json(content):
    content = (content or "").strip()
    content = re.sub(r"^```(?:json)?\s*|\s*```$", "", content, flags=re.IGNORECASE)
    try:
        return json.loads(content)
    except ValueError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except ValueError:
                pass
    raise AIUnavailable("AI response was not valid JSON.")
