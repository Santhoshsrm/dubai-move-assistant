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


from datetime import date, datetime

_DEADLINE_FORMATS = ("%d %B %Y", "%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y")


def parse_deadline(deadline: str | None, today: date | None = None) -> date | None:
    """Parse an extracted deadline string into a date, or None if unparseable.

    Handles "10 January 2027", "2027-01-20" and day-first "20/01/2027".
    A deadline without a year ("10 January") means the next occurrence of
    that day, so a January deadline read in December rolls to next year.
    """
    if not deadline:
        return None
    text = deadline.strip()
    for fmt in _DEADLINE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    try:
        parsed = datetime.strptime(text, "%d %B").date()
    except ValueError:
        return None
    today = today or date.today()
    candidate = parsed.replace(year=today.year)
    if candidate < today:
        candidate = candidate.replace(year=today.year + 1)
    return candidate


def urgency_label(deadline: str | None, today: date | None = None) -> str:
    """Human label: overdue / due today / due in N days / no deadline."""
    parsed = parse_deadline(deadline, today=today)
    if parsed is None:
        return "no deadline"
    days = (parsed - (today or date.today())).days
    if days < 0:
        return f"overdue by {-days} day{'s' if days != -1 else ''}"
    if days == 0:
        return "due today"
    if days == 1:
        return "due tomorrow"
    return f"due in {days} days"


def sort_by_deadline(items: list[ChecklistItem], today: date | None = None) -> list[ChecklistItem]:
    """Earliest deadline first; items without a parseable deadline go last.

    The sort is stable, so items sharing a deadline keep email order.
    """
    def key(item: ChecklistItem):
        parsed = parse_deadline(item.deadline, today=today)
        return (parsed is None, parsed or date.max)

    return sorted(items, key=key)


def progress_summary(items: list[ChecklistItem]) -> str:
    """One-line progress, e.g. '2 of 5 done (40%)'. Empty list -> 'No items yet.'"""
    if not items:
        return "No items yet."
    done = sum(1 for item in items if item.done)
    percent = round(done * 100 / len(items))
    return f"{done} of {len(items)} done ({percent}%)"


def checklist_to_markdown(
    items: list[ChecklistItem],
    title: str = "Dubai Move Checklist",
    today: date | None = None,
) -> str:
    """Render the checklist as portable Markdown (GitHub/Notion/notes friendly).

    Items are sorted earliest-deadline first, ticked items use [x], and each
    line keeps its deadline urgency and required document so the exported
    file stays useful outside the app.
    """
    lines = [f"# {title}", "", f"Progress: {progress_summary(items)}", ""]
    if not items:
        lines.append("_No checklist items yet._")
        return "\n".join(lines) + "\n"
    for item in sort_by_deadline(items, today=today):
        box = "x" if item.done else " "
        extras = []
        if item.deadline:
            extras.append(f"deadline: {item.deadline} ({urgency_label(item.deadline, today=today)})")
        if item.document:
            extras.append(f"document: {item.document}")
        suffix = " — " + "; ".join(extras) if extras else ""
        lines.append(f"- [{box}] {item.task}{suffix}")
    return "\n".join(lines) + "\n"
