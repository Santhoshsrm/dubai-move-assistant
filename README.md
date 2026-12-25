# Dubai Move Assistant

A first AI-app prototype: paste a university or finance email, and get back a checklist of actions, deadlines and documents.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then paste the text from `sample_email.txt` into the app and click **Make my checklist**.

## Test the extraction logic

```bash
pytest
```

## How it works

- `extractor.py` contains the core logic. This starter version uses clear rules, so it runs with no API key and is easy to understand and test.
- `app.py` is the Streamlit interface: paste text in, tick items off, save the checklist to `checklist.json`.
- `test_extractor.py` checks that actions, deadlines and documents are pulled out correctly.

## Next step: make it a real AI feature

Replace the rules in `extract_checklist` with an LLM API call that returns the same `ChecklistItem` shape (task, deadline, document). Because the app only depends on that shape, the interface will not need to change. That is the key product lesson here: design the data shape first, then swap in the model.

Good follow-on improvements:

1. Handle messy real emails and missing deadlines gracefully.
2. Add a confidence flag when a deadline is unclear instead of guessing.
3. Let the user edit an extracted item before saving.
