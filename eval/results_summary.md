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
