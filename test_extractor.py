from extractor import extract_checklist


SAMPLE = """
Dear student,
Please upload your passport copy by 10 January 2027.
You must pay the accommodation deposit before 2027-01-20.
We look forward to welcoming you to Dubai.
Please bring your offer letter when you register.
"""


def test_extracts_actions_deadlines_and_documents():
    items = extract_checklist(SAMPLE)
    tasks = [item.task for item in items]

    assert len(items) == 3
    assert any("passport" in task for task in tasks)
    assert items[0].deadline == "10 January 2027"
    assert items[0].document == "passport"
    assert items[1].deadline == "2027-01-20"
    assert items[1].document == "accommodation"


def test_ignores_non_action_lines():
    assert extract_checklist("We look forward to welcoming you.") == []


from datetime import date

from extractor import parse_deadline, sort_by_deadline, urgency_label

TODAY = date(2026, 12, 26)


def test_parse_deadline_formats():
    assert parse_deadline("10 January 2027") == date(2027, 1, 10)
    assert parse_deadline("2027-01-20") == date(2027, 1, 20)
    assert parse_deadline("20/01/2027") == date(2027, 1, 20)
    assert parse_deadline(None) is None
    assert parse_deadline("soon") is None


def test_parse_deadline_without_year_rolls_forward():
    assert parse_deadline("10 January", today=TODAY) == date(2027, 1, 10)
    assert parse_deadline("31 December", today=TODAY) == date(2026, 12, 31)


def test_urgency_labels():
    assert urgency_label("2026-12-20", today=TODAY) == "overdue by 6 days"
    assert urgency_label("2026-12-26", today=TODAY) == "due today"
    assert urgency_label("2026-12-27", today=TODAY) == "due tomorrow"
    assert urgency_label("10 January 2027", today=TODAY) == "due in 15 days"
    assert urgency_label(None, today=TODAY) == "no deadline"


def test_sort_by_deadline_puts_earliest_first_and_no_deadline_last():
    items = extract_checklist(SAMPLE)
    ordered = sort_by_deadline(items, today=TODAY)
    assert [item.deadline for item in ordered] == [
        "10 January 2027",
        "2027-01-20",
        None,
    ]


from extractor import ChecklistItem, checklist_to_markdown, progress_summary


def test_progress_summary_counts_done_items():
    items = [ChecklistItem("A", done=True), ChecklistItem("B"), ChecklistItem("C")]
    assert progress_summary(items) == "1 of 3 done (33%)"
    assert progress_summary([]) == "No items yet."


def test_checklist_to_markdown_sorts_and_marks_done():
    items = [
        ChecklistItem("Pay deposit", deadline="2027-01-20", document="accommodation"),
        ChecklistItem("Upload passport", deadline="10 January 2027", document="passport", done=True),
        ChecklistItem("Bring offer letter", document="offer letter"),
    ]
    md = checklist_to_markdown(items, today=TODAY)
    assert md.startswith("# Dubai Move Checklist")
    assert "Progress: 1 of 3 done (33%)" in md
    # Earliest deadline first, ticked item uses [x], no-deadline item last.
    assert md.index("Upload passport") < md.index("Pay deposit") < md.index("Bring offer letter")
    assert "- [x] Upload passport" in md
    assert "document: passport" in md


def test_checklist_to_markdown_empty():
    assert "_No checklist items yet._" in checklist_to_markdown([])
