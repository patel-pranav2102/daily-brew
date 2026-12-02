# Brew Buddy - Parts B and C

## Part C support tool

Part C is implemented separately in [part_c/README.md](part_c/README.md), with 1,000 fictional orders, indexed SQLite search by phone/order/AWB, open-ticket suggestions, editable saved drafts and required flags. The guide explains setup, sample commands and scaling to 1 lakh orders.

```powershell
python -m part_c.cli init
python -m part_c.cli search DL883201
python -m part_c.cli tickets
python -m part_c.cli draft T501
python -m part_c.cli flags --as-of 2026-12-02T12:00:00
```

Initialize once; subsequent commands reuse the local database. Part C needs no API key and makes no external calls. The Part B implementation and saved measurements below are unchanged by this addition.

Daily Brew is the fictional coffee brand in the assignment. This project builds on the supplied full-knowledge-base baseline and compares it with grounded policy replies, BM25 retrieval, fixed handoffs and an exact-question cache.

**Status:** the further optimization and a fresh real Groq benchmark are complete. The fresh run is graded and published using AI-assisted rubric review. Candidate review and the reason for the candidate's documented provider decision remain pending. Earlier project-generation logs were not found locally; available genuine logs are included. Mock output is not evidence of answer quality or actual cost savings.

## Run in under five minutes

Python 3.9+; standard library only. Run from this folder in PowerShell:

```powershell
Copy-Item .env.example .env
# Edit .env locally and set GROQ_API_KEY. Do not paste it into chat or commit it.
python -m unittest discover -s tests -v
python evaluate.py --mock
python evaluate.py --interval 6
```

Copy the example only when you do not already have a configured .env. For bash, use `cp .env.example .env`.

The user selected Groq. Create a key in [Groq Console](https://console.groq.com/keys) and set GROQ_API_KEY locally. The selected model, openai/gpt-oss-20b, is hosted by Groq and does not need an OpenAI key. It replaces the retired llama-3.1-8b-instant model. [Groq model pricing](https://console.groq.com/docs/model/openai/gpt-oss-20b), checked December 1, 2026, lists $0.17/M input and $0.36/M output tokens. Cost estimates use these paid rates even if eligible free-plan requests incur no actual charge. Quotas and access depend on your Groq account. The real Groq evaluation completed on December 1, 2026; quality grades are assistant-assigned and still need candidate review.

The baseline and optimized version use the same model, system prompt, temperature (0.2), and completion limit (1,024 tokens including reasoning for Groq GPT-OSS, with low reasoning effort and reasoning text excluded from the returned answer; other adapters retain 400 tokens). A cheap model is allowed by the assignment; the comparison isolates retrieval and skipped calls, not a model-size change. API usage fields supply the real token counts.

After the real run:

1. Review all 30 answers in `eval/grading_sheet.md` against the fixed rubric in `eval/expected.md` and the assistant decisions in `eval/grading_rationale.md`.
2. The current `eval/grades.json` is already filled with assistant-assigned true/false values. Review and correct these judgments if needed; keep its run_id unchanged and retain honest grading provenance. A new run starts with null grades.
3. Run `python evaluate.py --reuse --write-readme` to update the table below without API calls.
4. Review any worse answers and explain them; do not change the rubric after seeing results.

A real run saves `results_baseline.json`, `results_optimized.json`, and `results_metadata.json`. Include these evidence files in the submission. The metadata records the model, timestamp, price assumptions and hashes tying results to code/KB/questions. Existing real results are protected: archive them and their grades before deliberately starting a new run. Previous versions, source and results are preserved under eval/history/groq-v1-20261201/ and eval/history/groq-v2-20261201/. A failed API run is not a complete measurement: completed answers are checkpointed. Resume with python evaluate.py --resume --interval 6 using the original settings; completed answers will not be billed again.

`--reuse` never calls an API and uses the original recorded prices. It rejects missing or modified evidence and mismatched grades. `--resume` continues a matching checkpoint; it rejects changed code or model/price settings. `--mock` writes only to `eval/mock/`, never publishes README numbers, and needs no key.

## Assignment requirements and files

| Requirement | Files / implementation |
|---|---|
| Five supplied KB entries + 10-15 new entries | kb/kb-001.md through kb-017.md: five supplied + 12 fictional additions |
| Preserve and run starter baseline | baseline.py: whole KB every call; provider adapter, safe file handling and timing plumbing only |
| Fifteen questions, including tricky cases | eval/questions.txt; two medical, one off-topic, one angry, two Hinglish, one KB-unanswerable question |
| One-line expected answers | eval/expected.md |
| At least one cost optimization | optimized.py and retrieval.py: grounded policy replies, top-three BM25 retrieval, handoffs and a bounded cache |
| Measured comparison | evaluate.py; results and manual grading files generated by a real run |
| AI instructions, notes and logs | CLAUDE.md, AI_NOTES.md, ai-logs/ |

## What changed and why

Clear, single-intent questions about shipping times, cancellation, damaged-bottle refunds and first-order offers, cold-brew storage and Hazelnut ingredients use complete policy text from the KB without an LLM call. The health route renders kb-003 as a customer-facing doctor-referral message, with no medical advice. These routes address observed omissions and avoid invented refund approvals or delivery lookups. Fixed order handoffs ask for an order number. No route actually submits tickets or looks up orders.

Ambiguous or mixed-intent requests continue to Groq with up to three BM25 entries and the unchanged baseline system prompt. Medical questions that reach the LLM still force kb-003 into context. There are no embedding API calls. The five supplied KB entries and the original 15-question rubric remain unchanged.

Successful model answers can be reused for an **exact repeated question** in the same process: 128-entry LRU limit, five-minute expiry, keyed by provider/model, prompt, retrieved context and question. Different questions and failed calls are never cached. Restart after editing KB files, since the retrieval index and policies are loaded at startup. The cache is memory-only and cleared before evaluation. The 15 unique questions do not demonstrate repeated-question cache savings; those are covered separately by regression tests.

The Groq adapter retains low reasoning effort and excludes reasoning text from customer replies. Completion usage includes the provider's reported billed output. HTTP retries record attempt counts and actual wait time so rate limits are visible in the evidence.

## Offline verification

On December 1, 2026, all 39 unit/regression tests passed without the original file-handle warnings. Both the offline evaluation and saved-result reuse smoke tests passed. The publication test uses synthetic responses in a temporary directory; its values are not real evaluation results. No API spending occurred during these checks.

## Results

In the latest paired run, estimated cost fell 93.8% and mean answer latency fell 82.5% versus the baseline. The optimized version used 3 API calls out of 15 questions; both versions recorded zero retry waits. Scores are 8/15 baseline and 15/15 optimized under the disclosed AI-assisted review. These 15 questions were also used during development, so the scores are not independent generalization evidence. Historical unpaced latency is not used for a direct speed claim.

<!-- RESULTS:START -->
Model: groq/openai/gpt-oss-20b; run: 2026-12-01T17:11:02.226323+00:00.
Prices: [0.17, 0.36] USD/M input/output; USD_INR=88.0 (conversion assumption).
Pricing source: https://console.groq.com/docs/model/openai/gpt-oss-20b (checked 2026-12-01).

| Version | Avg input tokens | Avg output tokens | Est. cost / 1,000 Qs (INR) | Avg latency (s) | Good answers (of 15) |
|---|---|---|---|---|---|
| Baseline | 1039.40 | 73.67 | 17.8832 | 0.6867 | 8/15 |
| Mine | 43.87 | 14.53 | 1.1167 | 0.1203 | 15/15 |

Optimized LLM calls: 3/15.
Benchmark spacing: 6.0s outside each answer timer. Answer latency includes any HTTP retries and their waits.
baseline: median latency 0.6556s; total retry wait 0.000s; HTTP attempts 15.
optimized: median latency 0.0008s; total retry wait 0.000s; HTTP attempts 3.
Grading method: AI-assisted rubric review.
These are assistant-assigned grades, not independent human grades. Candidate review is pending. See eval/grading_rationale.md for each decision.
Questions worse than baseline: none in this test set.
<!-- RESULTS:END -->

Cost formula:

```text
cost per 1,000 questions (INR)
= (average_input_tokens * input_USD_per_million
 + average_output_tokens * output_USD_per_million)
 / 1,000,000 * 1,000 * USD_INR
```

Zero-call answers count in the averages with zero billed tokens. USD_INR=88 is an explicit conversion assumption, not a live rate. Estimates use standard uncached list prices; cache discounts, taxes and charged retries can make the invoice differ. Keep total assignment API spending well below INR 200 and check the provider dashboard after running.

Latency uses a monotonic timer. The baseline retains the starter's timing boundary (after KB loading); optimized timing includes routing/retrieval. Index construction happens at import, so neither value measures process startup. The fresh benchmark alternates baseline and optimized per question and waits six seconds between answers to reduce account-level token-rate interference. This benchmark spacing is outside answer latency; actual HTTP retry waits remain inside it and are also reported separately. Median latency and HTTP attempt counts supplement the PDF's required mean. Network variation and this small, development-used sample limit generalization. Historical unpaced latency is not directly comparable to the fresh paced run.

The good-answer counts are explicitly AI-assisted judgments against the fixed rubric, not independent human validation. Keyword routing may miss paraphrases, retrieval can drop relevant facts, and a medical keyword list is not a complete safety classifier. The same author supplied the KB and questions, which can bias the 15-question evaluation.

## Dubai bonus

Keep one codebase and shared brewing/storage/safety entries, then select a country overlay for delivery times, AED prices, offers and support details. Make reply language and fixed handoff text market-aware. For English/Arabic customers, use retrieval that supports both languages and add Arabic evaluation questions; the current English/Roman-Hindi BM25 tokenizer is insufficient. This is a design explanation only, as permitted by the PDF.

## With another week

Expand the evaluation with independently written support questions and mixed intents; measure retrieval misses and handoff false positives. Test cache hit rate and false-positive policy routing on real paraphrases; compare model routing only against the measured version. Cross-check any automated judge against human grades.

## Remaining submission work

- Review the AI-assisted grades and their reasoning in eval/grading_rationale.md; the required result table is populated, but the candidate has not independently reviewed it.
- Review AI_NOTES.md and explain your actual reason for switching providers instead of adding OpenAI credits. The choice is documented; its personal motivation is not invented.
- Genuine available messages and follow-up excerpts are in ai-logs/. Add the unavailable original project-generation export if you have it; no missing history has been reconstructed.
- Part C is now included; Part A is not required when submitting B + C. Submit the GitHub link and a maximum five-minute demo showing the tool, Part B results and one AI mistake you verified.
