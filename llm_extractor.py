"""LLM version of the checklist extractor.

Calls any OpenAI-compatible chat-completions API and returns the exact
same ``ChecklistItem`` shape as the rule-based ``extractor.py``, so the
Streamlit app does not care which engine produced the checklist.

Configuration (environment variables only -- never hardcode a key):

    OPENAI_API_KEY   API key for the provider (required for LLM mode)
    OPENAI_BASE_URL  Base URL, default "https://api.openai.com/v1"
                     (point this at any OpenAI-compatible endpoint)
    OPENAI_MODEL     Model name, default "gpt-4o-mini"

If no API key is set, or the request fails for any reason, this falls
back gracefully to the rule-based extractor instead of crashing.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from extractor import ChecklistItem, extract_checklist

SYSTEM_PROMPT = """You extract action checklists from university or finance emails.

Return ONLY a JSON array. Each element must be an object with exactly
these keys:
  "task":     short imperative description of what the reader must do
  "deadline": the deadline exactly as written in the email, or null
  "document": the document mentioned (e.g. "passport"), or null

Rules:
- Include only real actions for the reader; ignore greetings and filler.
- Never invent a deadline or document that is not in the email.
- If there are no actions, return []."""


def llm_available() -> bool:
    """True when an API key is configured in the environment."""
    return bool(os.environ.get("OPENAI_API_KEY"))


def _parse_items(raw: str) -> list[ChecklistItem]:
    """Parse the model's JSON reply into ChecklistItem objects.

    Tolerates markdown code fences around the JSON. Raises ValueError
    if the reply is not a JSON array of task objects.
    """
    text = raw.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
        text = text.strip()
    data = json.loads(text)
    if not isinstance(data, list):
        raise ValueError("LLM reply was not a JSON array")
    items: list[ChecklistItem] = []
    for entry in data:
        if not isinstance(entry, dict) or not entry.get("task"):
            continue
        items.append(
            ChecklistItem(
                task=str(entry["task"]).strip(),
                deadline=entry.get("deadline") or None,
                document=entry.get("document") or None,
            )
        )
    return items


def extract_checklist_llm(text: str, timeout: float = 30.0) -> list[ChecklistItem]:
    """Extract a checklist with an LLM, falling back to rules on failure.

    Falls back to :func:`extractor.extract_checklist` when no API key
    is set, the network request fails, or the reply cannot be parsed.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key or not text.strip():
        return extract_checklist(text)

    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            "temperature": 0,
        }
    ).encode("utf-8")

    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = json.loads(response.read().decode("utf-8"))
        content = body["choices"][0]["message"]["content"]
        return _parse_items(content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError,
            TypeError, ValueError, json.JSONDecodeError):
        # Any failure -> rule-based fallback, never crash the app.
        return extract_checklist(text)
