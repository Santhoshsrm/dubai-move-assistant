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
