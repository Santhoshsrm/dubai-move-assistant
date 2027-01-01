# Dubai Move Assistant

Paste a university or finance email, and get back a checklist of actions, deadlines and documents — powered by rules, or by an LLM.

Built by [Santhosh S](https://github.com/Santhoshsrm) · [LinkedIn](https://www.linkedin.com/in/santhosh-s-b23a40298)

## What it does

Students moving abroad get long emails full of actions ("upload your passport copy by...", "pay the deposit before..."). This app turns that wall of text into a tickable checklist with deadlines and required documents, which you can save to `checklist.json`.

## Features

- **Two extraction engines, one data shape**
  - *Rule-based mode* — clear, testable rules; runs instantly with no API key.
  - *LLM mode* — calls any OpenAI-compatible chat API and returns the exact same `ChecklistItem` shape (task, deadline, document).
- **Graceful fallback** — if no API key is set or the LLM request fails, the app automatically falls back to rule-based extraction instead of crashing.
- **No hardcoded secrets** — the API key is read only from the `OPENAI_API_KEY` environment variable.
- **Deadline urgency** — the checklist is sorted earliest-deadline first and
  each item is labelled *overdue*, *due today/tomorrow* or *due in N days*.
  Deadlines without a year roll forward to their next occurrence.
- Tick items off and save your checklist.
- **Markdown export** — download the checklist as a portable `.md` file
  (earliest deadline first, `[x]` for done items, urgency + document kept
  on each line) for GitHub, Notion or your notes app, with a one-line
  progress summary (`2 of 5 done (40%)`).

## Architecture

```
app.py             Streamlit UI: paste email, choose mode, tick & save
extractor.py       Rule-based engine -> list[ChecklistItem]
llm_extractor.py   LLM engine (OpenAI-compatible) -> list[ChecklistItem],
                   with automatic fallback to extractor.py
test_extractor.py / test_llm_extractor.py   Tests for both engines
sample_email.txt   Example email to try
```

The key design lesson: **design the data shape first, then swap in the model.** Both engines return `ChecklistItem(task, deadline, document, done)`, so the interface never changes when the engine does.

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then paste the text from `sample_email.txt` and click **Make my checklist**.

### Enabling LLM mode (optional)

```bash
export OPENAI_API_KEY="your-key-here"        # required for LLM mode
export OPENAI_MODEL="gpt-4o-mini"            # optional, this is the default
export OPENAI_BASE_URL="https://api.openai.com/v1"  # optional; any OpenAI-compatible endpoint
streamlit run app.py
```

Choose **LLM** in the Extraction mode switch. Without a key, LLM mode falls back to rules and tells you so.

## Example

Input (`sample_email.txt`):

```text
Please upload your passport copy by 10 January 2027.
You must pay the accommodation deposit before 2027-01-20.
Please bring your offer letter when you register.
```

Output checklist:

- ☐ Upload your passport copy *(deadline: 10 January 2027, document: passport)*
- ☐ Pay the accommodation deposit *(deadline: 2027-01-20, document: accommodation)*
- ☐ Bring your offer letter when you register *(document: offer letter)*

## Tests

```bash
pytest
```

Tests cover rule-based extraction, deadline parsing/urgency/sorting, LLM JSON parsing (including code-fenced replies), and the no-API-key fallback.

## Tech stack

Python · Streamlit · OpenAI-compatible LLM APIs (via standard-library `urllib`, no extra SDK needed)

## Author

Santhosh S — B.Tech Artificial Intelligence, SRM '25, building AI apps and products.
GitHub: https://github.com/Santhoshsrm · LinkedIn: https://www.linkedin.com/in/santhosh-s-b23a40298
