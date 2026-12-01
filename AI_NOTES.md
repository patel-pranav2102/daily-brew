# AI_NOTES.md

> ⚠️ TEMPLATE: fill this in with **real** things from your own sessions. Reviewers will ask about each one in the live round,
> so only write what actually happened and that you can explain. Delete this box when done.

## 3 places the AI got something wrong or sub-optimal

### 1. <short title>
- **What the AI did:**
- **How I caught it** (test, reading the diff, an eval question, token numbers that looked off...):
- **Fix:**

### 2. <short title>
- **What the AI did:**
- **How I caught it:**
- **Fix:**

### 3. <short title>
- **What the AI did:**
- **How I caught it:**
- **Fix:**

## 1 decision I made against the AI's suggestion
- **AI suggested:**
- **I chose:**
- **Why:**

---
### Prompts to jog your memory (candidates to look for in your logs)
- Retrieval missing Hinglish or synonym questions (e.g. "kitne din chalega" scoring zero).
- Order-status regex matching info questions ("how long does delivery take?") or missing "hasn't arrived".
- Token counts estimated instead of read from the API's `usage` field.
- Price per million tokens hallucinated or out of date.
- Changing the system prompt in the optimized version (makes the comparison unfair).
- Medical question not getting the safety entry when retrieval score was low.
