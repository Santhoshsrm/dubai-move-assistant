"""Turn pasted university/finance email text into a simple checklist.

This starter version uses clear, testable rules instead of an LLM API.
That lets you run and understand it immediately, with no API key.
Later, you can replace `extract_checklist` with an LLM call that returns
the same ChecklistItem shape -- the rest of the app will not need to change.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass


@dataclass
class ChecklistItem:
    task: str
    deadline: str | None = None
    document: str | None = None
    done: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


ACTION_WORDS = (
    "submit", "upload", "send", "pay", "complete", "provide", "bring",
    "book", "apply", "confirm", "sign", "fill", "register", "attend",
    "please", "must", "required", "need to", "deadline",
)

DOCUMENT_WORDS = (
    "passport", "visa", "transcript", "certificate", "bank statement",
    "offer letter", "accommodation", "insurance", "photo", "id",
    "receipt", "application form", "medical", "degree",
)

DATE_PATTERN = re.compile(
    r"\b(?:by|before|on|deadline[:\s]+)?\s*"
    r"(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|"
    r"September|October|November|December)(?:\s+\d{4})?|"
    r"\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4})\b",
    re.IGNORECASE,
)


def _sentences(text: str) -> list[str]:
    # Split on line breaks first: emails often put one action per line.
    parts: list[str] = []
    for line in text.splitlines():
        line = line.strip(" \t-•*")
        if not line:
            continue
        parts.extend(s.strip() for s in re.split(r"(?<=[.!?])\s+", line) if s.strip())
    return parts


def _find_document(sentence: str) -> str | None:
    lower = sentence.lower()
    for word in DOCUMENT_WORDS:
        if word in lower:
            return word
    return None


def extract_checklist(text: str) -> list[ChecklistItem]:
    """Extract likely action items, deadlines and documents from email text."""
    items: list[ChecklistItem] = []
    seen: set[str] = set()

    for sentence in _sentences(text):
        lower = sentence.lower()
        if not any(word in lower for word in ACTION_WORDS):
            continue

        task = sentence.rstrip(".")
        key = task.lower()
        if key in seen:
            continue
        seen.add(key)

        date_match = DATE_PATTERN.search(sentence)
        items.append(
            ChecklistItem(
                task=task,
                deadline=date_match.group(1) if date_match else None,
                document=_find_document(sentence),
            )
        )

    return items
