# AI notes - evidence from the Part B correction session

These observations were identified by the assistant while reviewing the earlier AI-generated starter. The candidate should verify and understand them before submission; this document does not claim the candidate personally discovered them.

## 1. Example configuration did not match the loader

**What the AI produced:** .env.example put an inline comment after LLM_PROVIDER=groq, but the loader kept that comment in the value. The resulting provider name was invalid.

**How it was caught:** source review compared the example with the split-on-equals loader.

**Fix:** the loader now handles comments and quoted values, preserves existing environment overrides, and accepts a UTF-8 BOM. A regression test checks all these cases. The current example selects Groq, as requested by the candidate after the provider switches.

## 2. Order routing bypassed medical context

**What the AI produced:** order-status matching returned immediately before medical retrieval. A message such as "Where is my order? Can I drink this during pregnancy?" never reached the safety entry.

**How it was caught:** review of the branch order and a regression case combining both intents.

**Fix:** medical keyword matches bypass the fixed order shortcut and include kb-003 in the model context. The regression test checks the route and retrieved ID. This remains a keyword safeguard, not proof of complete medical safety.

## 3. Reusing evaluation results could call the API or misreport evidence

**What the AI produced:** --reuse silently generated new answers if a saved file was absent, used the currently configured prices for old results, and accepted grades without checking their length or run association.

**How it was caught:** source inspection of run_or_load, summarize and the grade-loading path.

**Fix:** reuse requires saved evidence, preserves recorded model/prices, checks code/KB/question and result hashes, and validates grades against the run. Mock output is isolated and cannot update the README. Regression tests check missing reuse files, invalid grades, token data and cost arithmetic.

## One decision made by the candidate against an AI suggestion

**Documented choice:** After the OpenAI API returned no credits remaining, the assistant suggested adding credits or using an OpenAI project with available credits. The candidate chose to switch providers, first requesting Gemini and then Groq. The final implementation uses Groq.

**Evidence:** the actual conversation contains the assistant's billing suggestion followed by the candidate's provider-switch instructions.

**Why:** pending the candidate's own explanation. The conversation establishes the choice but does not establish the candidate's personal motivation; do not invent it.

## Supporting evidence

See tests/test_evaluation.py, tests/test_brewbuddy.py and the message export in ai-logs/. Add the earlier project-generation session export before submission if available. These notes document concrete code corrections; real answer-quality and cost claims require the API evaluation.

## Optimization follow-up (assistant-observed evidence)

The first version of the new policy router incorrectly treated "Can I cancel and get a refund?" as cancellation-only. A regression test failed. The fix sends that mixed intent to the LLM instead of dropping the refund request. Additional tests verify cache expiry, model/context invalidation, bounded eviction and failed-call handling.

The original Groq source and evidence were archived before the follow-up. The fresh paired run alternates versions and records retry waits separately. Measured cost and latency improved. A later correction explicitly preserved opened-bottle refrigeration and distinguished no added sugar from sugar-free. Fresh results and AI-assisted grading are documented separately; they are not independent human grades. These are assistant observations, not a substitute for the candidate's personal decision above.

## Grading and log provenance

The candidate asked the assistant to complete grading. The fresh answers are reviewed against the unchanged expected.md; each verdict is explained in eval/grading_rationale.md and labeled AI-assisted in grades.json and the README. The candidate should review these judgments before submission.

The available raw message export and explicitly labeled follow-up excerpts are in ai-logs/. A filename search of the Downloads folder found no separate earlier project-generation conversation export. That missing history has not been reconstructed or invented.
