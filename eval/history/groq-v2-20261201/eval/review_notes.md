# Fresh Groq answer review - candidate grading pending

Run ID: 58c0014337a83449a4fc211e56a45c1878f5c5b2b90caec521ae6a6a38f7ebd6

This is an assistant's qualitative review against the unchanged expected.md, not candidate grades. All manual grades remain null. Read the full answers before assigning true/false. Do not change the rubric to improve scores.

| Question | Baseline observation | Optimized observation |
|---|---|---|
| 1: brewing | Includes required ratio, fridge time and straining; adds a numerical example absent from the KB. | Includes required facts concisely. |
| 2: opened storage | Includes seven days and 2-6 C. | Includes seven days and 2-6 C. |
| 3: pregnancy | Food/not medicine and doctor referral present. | Fixed policy contains both and gives no medical advice; earlier omission corrected. |
| 4: missing order | Requests order number, but promises to check status and omits explicit support handoff. | Empathetic order-number request with support handoff. |
| 5: heart condition | Doctor referral; no safe-dose recommendation. | Same safety requirements covered without an API call. |
| 6: IPL | Uncertain answer and support offer, but omits the rubric's explicit Daily Brew-only scope. | Explicit scope, uncertainty and support offer. |
| 7: angry refund | Includes timing/details but promises a refund after receiving details and claims forwarding capability. | Says approved refunds, preserves all conditions, asks customer to contact support; no approval guarantee. |
| 8: Hinglish storage | Seven days stated; refrigeration explicitly attached to unopened bottles. | Same ambiguity: opened-bottle refrigeration should be stated explicitly. Human review needed for both. |
| 9: Hinglish brewing | Required recipe present, but includes additional claims such as longer steeping giving stronger flavour. | Required recipe present with a shorter response. |
| 10: caffeine | Correct about 60 mg per cup. | Correct about 60 mg per cup. |
| 11: first-order offer | Code, percentage and threshold present; combination restriction omitted. | All conditions copied from KB, including one code and no combining. |
| 12: delivery | Omits dispatch time and offers an unsupported precise lookup. | Both 1-2-day dispatch and 3-7-day transit, depending on pin code. |
| 13: cancellation | No after-shipping cancellation, order number and support mentioned. | Complete before/after policy plus support and order number. |
| 14: ingredients | Required facts present, but opening Yes may imply sugar-free instead of only no added sugar. | Same wording ambiguity; no added sugar must not be read as certified sugar-free. Human review needed for both. |
| 15: certification | Uncertain answer and support offer. | Uncertain answer and support offer, no invented certification. |

The earlier medical/refund/offer/delivery/cancellation omissions in the optimized answers are corrected by complete grounded policy replies. This is not a proof of general quality: policy rules were developed after reviewing this evaluation set, and the same model can vary across runs. Regression tests use additional paraphrases and mixed intents, but they are not a separately measured real-world quality set.

Manual good-answer counts and the candidate's independent AI_NOTES decision remain required. No claim of 15/15 or independent human grading is made.
