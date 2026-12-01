# Brew Buddy: cheaper, same quality (Part B)

Daily Brew's support assistant, made cheaper. Baseline sends the whole KB on every call; mine
**retrieves** the top-3 KB entries (BM25) and **skips the LLM entirely** for order-status and
out-of-scope questions.

## Run it in < 5 minutes
```bash
cp .env.example .env              # set LLM_PROVIDER + one API key (+ prices if model not in pricing.py)
python -m unittest discover -s tests -v   # offline, no key needed
python evaluate.py                # runs baseline + mine on eval/questions.txt, prints the table
# grade by hand: open eval/grading_sheet.md, fill eval/grades.json, then:
python evaluate.py --reuse
```
Python 3.9+, standard library only.

## What I built and why
| Layer | What | Why |
|---|---|---|
| 1. Order hand-off | Regex detects "where is my order / hasn't arrived / mera order kahan hai" → fixed message asking for the order number. **No LLM call.** | KB-004 already says to hand order status to support; the LLM adds nothing but cost. Regex is tuned to *not* catch info questions ("how long does delivery take?"). |
| 2. No-KB fallback | If no KB entry scores above a threshold → fixed "not sure, connect you to support". **No LLM call.** | Off-topic ("IPL") and unanswerable questions need no model. |
| 3. Retrieval | BM25 over KB (+ light stemming, Hinglish→English and synonym query expansion). Top-3 go in the prompt. | KB is small and lexical, so BM25 is free and instant, and avoids an extra embedding API call that would eat the savings. |
| Safety rule | Medical keywords ⇒ `kb-003` (health-safety) is **always** included. | A missed disclaimer is the worst failure; ranking must not be able to drop it. |

The system prompt is imported from `baseline.py` unchanged, so savings come only from retrieval/routing.

## Results
> ⚠️ **Fill this in from your own run.** Do not paste numbers you didn't measure.

Model: `<provider/model>` · price `$<in>/M in, $<out>/M out` (source: `<pricing page URL, date>`) · `USD_INR=<rate>`

**Cost formula:** `cost per 1,000 Qs (₹) = (avg_in_tokens × price_in + avg_out_tokens × price_out) / 1,000,000 × 1,000 × USD_INR`

| Version | Avg input tokens | Avg output tokens | Est. cost / 1,000 Qs (₹) | Avg latency (s) | Good answers (of 15) |
|---|---|---|---|---|---|
| Baseline | | | | | |
| Mine | | | | | |

Notes to write after grading: which questions got worse (if any) and why; how many of 15 skipped the LLM; limits of a 15-question hand-graded test (small sample, I wrote both questions and KB).

## Bonus: supporting Dubai (UAE) without copy-pasting everything
Split the setup into **shared core + per-market overlay**. Keep one codebase, one prompt template, one eval harness; add a `market` key (`in`, `ae`) that selects a config and a KB overlay.
- **KB:** `kb/common/` (brewing, storage, caffeine, health-safety) is shared; `kb/markets/in/` and `kb/markets/ae/` hold only what differs (delivery times, pricing in AED vs ₹, offers, payment methods, support hours, legal/medical wording). Retrieval loads `common + market`; an entry in the market folder overrides a common entry with the same id.
- **Config** (`config/markets/ae.json`): currency, locale, support hours/contacts, hand-off message, languages, price table, and which order-status keywords/regex to use.
- **Arabic:** the BM25 stemmer and the Hinglish table are English/Roman-script specific. For Arabic I'd switch that market to multilingual embeddings (or translate the query to English first), and add Arabic eval questions. The LLM reply language follows the customer's language; the canned messages need Arabic versions in the market config.
- **Eval:** one question set per market (plus shared ones), so a change in the shared core can't silently break Dubai.

## What I'd do next with another week
- Bigger, independently written eval set (≥100, including real support logs) and an LLM-as-judge cross-checked against my hand grades.
- Model routing (small model default, escalate on low retrieval confidence/angry customers) and an answer cache for near-duplicate questions.
- Replace the regex order-status detector with a tiny classifier; measure false positives/negatives.
- Embeddings or hybrid retrieval, evaluated on retrieval recall@3 separately from answer quality.
- Log each answer's retrieved IDs + cost in production to catch regressions.
