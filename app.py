"""Dubai Move Assistant -- starter version.

Run with:  streamlit run app.py
"""

import json
from pathlib import Path

import streamlit as st

from extractor import (
    ChecklistItem,
    checklist_to_markdown,
    extract_checklist,
    progress_summary,
    sort_by_deadline,
    urgency_label,
)
from llm_extractor import extract_checklist_llm, llm_available

SAVE_FILE = Path(__file__).with_name("checklist.json")

st.set_page_config(page_title="Dubai Move Assistant", page_icon="🧳")
st.title("🧳 Dubai Move Assistant")
st.write(
    "Paste a university or finance email below. "
    "I will pull out the actions, deadlines and documents as a checklist."
)

email_text = st.text_area("Email text", height=220, placeholder="Paste the email here...")

mode = st.radio(
    "Extraction mode",
    ["Rule-based (no API key needed)", "LLM (needs OPENAI_API_KEY)"],
    horizontal=True,
)
if mode.startswith("LLM") and not llm_available():
    st.info(
        "No OPENAI_API_KEY found in the environment, so LLM mode will "
        "automatically fall back to the rule-based extractor."
    )

if st.button("Make my checklist", type="primary"):
    if mode.startswith("LLM"):
        items = extract_checklist_llm(email_text)
    else:
        items = extract_checklist(email_text)
    st.session_state["items"] = [item.to_dict() for item in sort_by_deadline(items)]
    if not items:
        st.info("No clear actions found. Try pasting the full email, including any deadlines.")

items = st.session_state.get("items", [])

if items:
    st.subheader("Your checklist")
    for index, item in enumerate(items):
        label = item["task"]
        extras = []
        if item.get("deadline"):
            extras.append(f"deadline: {item['deadline']} ({urgency_label(item['deadline'])})")
        if item.get("document"):
            extras.append(f"document: {item['document']}")
        if extras:
            label += "  (" + ", ".join(extras) + ")"
        item["done"] = st.checkbox(label, value=item.get("done", False), key=f"item-{index}")

    checklist_items = [ChecklistItem(**item) for item in items]
    st.caption(progress_summary(checklist_items))

    if st.button("Save checklist"):
        SAVE_FILE.write_text(json.dumps(items, indent=2), encoding="utf-8")
        st.success(f"Saved {len(items)} item(s) to checklist.json")

    st.download_button(
        "Download checklist (.md)",
        data=checklist_to_markdown(checklist_items),
        file_name="dubai-move-checklist.md",
        mime="text/markdown",
    )
