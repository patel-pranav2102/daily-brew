# CLAUDE.md: project instructions for the AI coding tool

## What this is
"Brew Buddy": customer-support assistant for a made-up D2C coffee brand, **Daily Brew**.
Take-home assignment, Part B: make the assistant cheaper without making answers worse, and prove it with numbers.

## Layout
- `kb/`            one knowledge-base entry per file: `id:`, `topic:`, `text:` (kb-001..005 are given; 006+ are ours)
- `baseline.py`    the GIVEN naive version (whole KB in every prompt). Do not rewrite it; only plumbing changes allowed.
- `optimized.py`   our version: order-status hand-off (no LLM) -> no-KB fallback (no LLM) -> BM25 top-3 -> LLM
- `retrieval.py`   BM25 + light stemmer + Hinglish/synonym query expansion + forced health-safety entry
- `llm.py`         provider adapter, stdlib `urllib` only. Returns `(text, input_tokens, output_tokens)` from provider usage fields
- `pricing.py`     cost formula + price table (prices must be verified or overridden via env)
- `evaluate.py`    runs both versions, prints the README table, writes `eval/grading_sheet.md`
- `eval/`          `questions.txt` (15), `expected.md` (what a good answer contains), `grades.json` (hand-graded)
- `tests/`         offline unit tests using the `mock` provider

## Commands
    cp .env.example .env            # add one API key
    python -m unittest discover -s tests -v
    python baseline.py && python optimized.py
    python evaluate.py [--reuse]

## Rules (important)
1. **Fair comparison:** `optimized.py` must import `SYSTEM_PROMPT` from `baseline.py` unchanged. Savings must come from retrieval/routing only, never from a shorter or different prompt.
2. **Never fabricate numbers.** Token counts come from the API's usage fields. Never put `mock` provider numbers in the README. Never invent prices; verify or use env overrides.
3. **Safety beats ranking:** medical questions (pregnancy, heart, medication...) must always include `kb-003` and must never receive medical advice.
4. **No new dependencies** unless there's a strong reason. Keep it stdlib-only so it runs in <5 min.
5. **No secrets in the repo.** Keys live in `.env` (gitignored); `.env.example` only has blank placeholders.
6. Don't edit `eval/expected.md` or `eval/grades.json` to make results look better after seeing outputs. Grades are by hand.
7. Any change to retrieval: add/adjust a test in `tests/` first, then re-run the full suite.
8. KB facts are made up; keep new entries consistent with existing ones (prices ₹, 2-6°C, etc.).
