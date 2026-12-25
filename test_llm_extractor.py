import os

from llm_extractor import _parse_items, extract_checklist_llm, llm_available
from test_extractor import SAMPLE


def test_falls_back_to_rules_without_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert llm_available() is False
    items = extract_checklist_llm(SAMPLE)
    assert len(items) == 3
    assert items[0].document == "passport"


def test_parse_items_plain_json():
    raw = '[{"task": "Upload passport copy", "deadline": "10 January 2027", "document": "passport"}]'
    items = _parse_items(raw)
    assert items[0].task == "Upload passport copy"
    assert items[0].deadline == "10 January 2027"
    assert items[0].done is False


def test_parse_items_code_fenced_and_nulls():
    raw = '```json\n[{"task": "Pay deposit", "deadline": null, "document": null}]\n```'
    items = _parse_items(raw)
    assert items[0].task == "Pay deposit"
    assert items[0].deadline is None
