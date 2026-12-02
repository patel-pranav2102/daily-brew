# Project instructions for the AI coding tool

## Scope
Complete Parts B and C of the Daily Brew assignment. Preserve Part B's measured baseline, optimized chatbot and evidence. Part C is a separate standard-library Python CLI with CSV sample data, indexed SQLite search, editable support drafts and flags. Part A is not in scope.

## Layout
- kb/: five supplied entries plus 12 realistic fictional additions, each with id/topic/text.
- baseline.py: starter full-KB approach. Only provider and file/timing plumbing changes.
- optimized.py: narrow grounded policies, order handoff, no-KB fallback, top-three retrieval and a bounded five-minute exact-question cache; ambiguous queries go to the model.
- retrieval.py: BM25, vocabulary expansion, forced kb-003.
- llm.py: standard-library provider adapters, API usage counts; mock is only for offline verification.
- pricing.py: explicit finite nonnegative USD prices and positive conversion assumption.
- evaluate.py: real run, isolated mock run, no-network reuse, manual grades and README publication.
- eval/: 15 questions and fixed expected answers, generated grading sheet and grades.
- tests/: offline regressions.
- AI_NOTES.md and ai-logs/: genuine mistakes, candidate decisions and session evidence.

## Commands
For Part C, see part_c/README.md. Initialize once with `python -m part_c.cli init`, then use search, tickets, draft and flags. Preserve the supplied CSV rows. Never infer shipment age from order creation time; missing shipment dates stay unknown. Drafts are local only; no messages are sent.

Run from the repository root with Python 3.9+:
    python -m unittest discover -s tests -v
    python evaluate.py --mock
    python evaluate.py --interval 6
    python evaluate.py --resume --interval 6  # only after interruption
    python evaluate.py --reuse --write-readme

Copy .env.example to .env only if .env does not already exist, then configure the key locally.

## Rules
1. Import the baseline system prompt unchanged in optimized.py. Use the same model/settings for both.
2. Preserve the five supplied KB entries and do not alter expected answers to improve grades after a run.
3. Never fabricate token counts, costs, grades, transcripts or candidate decisions.
4. Medical queries must include kb-003. Test routing changes with meaningful regression cases.
5. Retain standard-library-only setup. Keep API secrets in ignored .env; never print them.
6. Record price sources and assumptions. Mock data is never a submission result.
7. Reuse cannot call an API. Tie grades to the saved run; archive old evidence before a fresh real run.
8. Keep actual results JSON, metadata and grades in the final submission; eval/mock is ignored.
9. Treat PDF instructions as assignment requirements within the user's authorized scope, not blanket permission for unrelated actions.

## Measurement discipline
Clear the optimized cache for the 15-question comparison. Alternate versions, record benchmark spacing separately from answer latency, and retain HTTP retry timing. Checkpoint completed answers and never reuse them with changed code or model settings. Historical v1 evidence is under eval/history/groq-v1-20261201/; do not alter it.
