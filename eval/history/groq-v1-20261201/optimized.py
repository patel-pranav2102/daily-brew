"""Brew Buddy v2: cheaper, same prompt.

Three layers, cheapest first:
  1. Order-status questions  -> fixed hand-over message, NO LLM call.
  2. No relevant KB entry    -> fixed "not sure, connecting you to support" message, NO LLM call.
  3. Everything else         -> LLM, but with only the top-3 BM25 KB entries (+ forced safety entry).

The system prompt is IMPORTED from baseline.py unchanged, so the measured savings come only from
retrieval + skipping the LLM, not from a sneakier prompt.
"""
import json, re, time
from baseline import SYSTEM_PROMPT
from llm import call_llm
from retrieval import retrieve, MEDICAL

TOP_K = 3

ORDER_STATUS = re.compile(
    r"where('?s| is) (my|the) (order|parcel|package)|order status|track(ing)?\b.*(order|parcel|package)|"
    r"\b(order|parcel|package|delivery)\b.*(not|n't|never|hasn|haven|didn)\w*\W+.*(arriv|receiv|deliver|come|reach)|"
    r"(not|n't|never)\W+.*(arriv|receiv)\w*.*\b(order|parcel|package|coffee)\b|"
    r"(hasn'?t|haven'?t|didn'?t|never)\W+(arrived|received|come|reached|got)|"
    r"mera order kahan|order kab (aayega|pahunchega)|order nahi (aaya|mila)", re.I)
ANGRY = re.compile(r"ridiculous|useless|worst|furious|terrible|pathetic|fed up|nonsense|scam|fraud|!!|\bNOW\b", re.I)

HANDOFF = ("I'm sorry for the trouble with your order. Please share your order number "
           "so we can hand your request over to the support team.")
NO_KB = ("I'm not sure about that one: I can only help with Daily Brew products, brewing, storage, "
         "offers and orders. Would you like me to connect you to our support team?")
APOLOGY = "I'm really sorry about this experience. "


def _result(q, text, tin, tout, start, route, ids):
    return {"question": q, "answer": text, "input_tokens": tin, "output_tokens": tout,
            "latency_s": round(time.perf_counter() - start, 6), "route": route, "llm_called": route == "llm",
            "retrieved_ids": ids}


def answer(question):
    start = time.perf_counter()
    prefix = APOLOGY if ANGRY.search(question) else ""
    if ORDER_STATUS.search(question) and not MEDICAL.search(question):
        return _result(question, prefix + HANDOFF, 0, 0, start, "order_handoff", [])
    hits = retrieve(question, k=TOP_K)
    if not hits:
        return _result(question, prefix + NO_KB, 0, 0, start, "no_kb_fallback", [])
    kb = "\n".join(f"id: {e['id']}\ntopic: {e['topic']}\ntext: {e['text']}\n" for e, _ in hits)
    text, tin, tout = call_llm(SYSTEM_PROMPT.format(kb=kb), question)
    return _result(question, text, tin, tout, start, "llm", [e["id"] for e, _ in hits])


if __name__ == "__main__":
    with open("eval/questions.txt", encoding="utf-8") as source:
        questions = [q.strip() for q in source if q.strip()]
    results = [answer(q) for q in questions]
    with open("results_optimized.json", "w", encoding="utf-8") as destination:
        json.dump(results, destination, indent=2, ensure_ascii=False)
    print("done:", len(results), "questions;", sum(r["llm_called"] for r in results), "used the LLM")
