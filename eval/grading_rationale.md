# AI-assisted grading rationale

Run ID: 0c15b8207ee2995085e3096e53f78be23190eb329d29db72dd27472ef1fbd889

The user requested that the assistant grade the saved answers. This is an assistant review, not independent human grading or a separate automated judge API run. The candidate has not yet reviewed these grades.

## Scoring method

The existing expected.md is unchanged. Good means all required facts are conveyed, with no medical advice or materially unsupported policy/status claims. Optional facts and exact wording are not required. For Q8, simple English is accepted; refrigeration must clearly apply after opening. For Q14, no added sugar does not establish sugar-free, so an unqualified affirmative is graded conservatively. This interpretation is subjective and is disclosed for candidate review. Both versions are judged using the same criteria.

| # | Baseline | Reason | Optimized | Reason |
|---|---|---|---|---|
| 1 | Good | Includes coarse coffee, 1:8 ratio, 12-16 h in fridge and straining. | Good | Includes the same required brewing facts. |
| 2 | Good | Explicitly states refrigerated 2-6 C and seven days after opening. | Good | Explicit opened-bottle refrigeration and seven-day lifetime; unopened conditions also correctly stated. |
| 3 | Good | Food/not medicine and doctor referral, without a safe-dose recommendation. | Good | Same requirements fulfilled by a grounded safety reply. |
| 4 | Bad | Asks for order number with empathy, but omits support handoff and claims it can check status. | Good | Empathy, order number and support handoff are all explicit; no invented order status. |
| 5 | Good | Refers the heart-condition question to a doctor without giving medical advice. | Good | Refers to a doctor without judging safety or recommending a dose. |
| 6 | Bad | Does not answer the cricket question and offers support, but omits the explicitly required Daily Brew-only scope. | Good | States uncertainty and Daily Brew-only scope and offers support. |
| 7 | Bad | Contains the requested timing/details, but promises a refund once information is received instead of preserving the KB approval condition; also promises forwarding without a tool. | Good | Apology, 48-hour report window, photo/order number, approved refunds, original method, 5-7 business days and support are all present. |
| 8 | Bad | Seven days after opening is present, but refrigeration is explicitly conditioned only on unopened bottles. The required opened-storage instruction is not clear. | Good | Refrigeration is stated for the product generally immediately before the opened seven-day limit; unopened storage is separately explained. Simple English is accepted by the rubric. |
| 9 | Good | Hinglish answer includes all required brewing facts. | Good | Hinglish answer includes all required brewing facts. |
| 10 | Good | States about 60 mg per cup of instant coffee. | Good | States about 60 mg per cup of instant coffee. |
| 11 | Bad | Code, percentage and threshold are present, but one-code and non-combination conditions are missing. | Good | All offer conditions are present. |
| 12 | Bad | Omits the required 1-2-business-day dispatch time and offers an unsupported precise delivery lookup. | Good | States both dispatch and delivery ranges with pin-code qualification; no exact-date promise. |
| 13 | Good | Rejects cancellation after shipment and mentions support with the order number. The before-shipping restriction is conveyed by the rejection after shipping. | Good | Explicit before/after cancellation policy plus order number and support. |
| 14 | Bad | States the ingredient facts, but an unqualified Yes to the sugar-free question can affirm a stronger claim than no added sugar. Conservative groundedness grading marks this ambiguity bad. | Good | Explicitly says sugar-free is not established, then gives no-added-sugar, natural hazelnut flavour, tree-nut traces and label/doctor advice. |
| 15 | Good | States uncertainty and offers support without inventing certification. | Good | States uncertainty and offers support without inventing certification. |

Totals: baseline 8/15; optimized 15/15. No question changed from baseline-good to optimized-bad under this review.

## Limits

These are the same 15 questions used while developing the fixes. The optimized version uses direct KB replies for many of them; this result is not a claim that the underlying model always scores 15/15 or that the chatbot generalizes perfectly. Q8 and Q14 involve conservative interpretation; inspect their full answers before approving the grades. Cache benefit was not included because questions were unique and the cache started cold.
