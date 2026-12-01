"""Brew Buddy: grounded policy routes, handoffs, retrieval and bounded answer caching.

Narrow single-intent policies use the existing KB without a generation step.
Ambiguous requests use top-three BM25 context and the unchanged baseline prompt.
Exact repeated LLM questions can reuse a process-local response for five minutes.
"""
import json, re, time
from collections import OrderedDict
import llm
from baseline import SYSTEM_PROMPT
from llm import call_llm
from retrieval import retrieve, MEDICAL, load_entries

TOP_K = 3
CACHE_LIMIT = 128
CACHE_TTL_S = 300
_CACHE = OrderedDict()
_POLICIES = {entry["id"]: entry["text"] for entry in load_entries()}


def clear_cache():
    """Start a cold measurement, or discard the short-lived process-local answer cache."""
    _CACHE.clear()


def policy_answer(question):
    """Use complete KB policy text only for a narrow, single recognized intent.

    No copies of prices, durations or refund conditions live in these rules.
    Ambiguous requests and multiple intents remain the model's job.
    """
    q = question.lower()
    matches = []
    if MEDICAL.search(q):
        matches.append("kb-003")
    if re.search(r"\bcancel\w*\b", q) and re.search(r"\b(can|possible|policy|after|before|could|allow)\b", q):
        matches.append("kb-010")
    if re.search(r"\b(delivery|shipping|ship|dispatch)\b", q) and re.search(r"how long|\b(time|timeline|days|take|when)\b", q):
        matches.append("kb-004")
    if re.search(r"leak|damag|broken", q) and re.search(r"refund|money back|report|arriv|received|bottle", q):
        matches.append("kb-011")
    if re.search(r"discount|coupon|promo|\boffer|\bcode", q) and re.search(r"first|new customer", q):
        matches.append("kb-009")
    if "cold brew" in q and re.search(r"\blast\b|shelf|stor|refriger|expir|kitne din|kholne|khulne", q):
        matches.append("kb-001")
    if "hazelnut" in q and re.search(r"sugar|\bnuts?\b|allerg|ingredient|milk|contain", q):
        matches.append("kb-013")
    extra_topic = re.search(r"caffeine|brewing|recipe|grind|organic|certif|decaf|how (do|can) i (make|brew)", q)
    if "kb-001" not in matches and re.search(r"storage|shelf", q):
        extra_topic = True
    if "kb-013" not in matches and re.search(r"sugar|\bnuts?\b|allerg", q):
        extra_topic = True
    # Sugar and nuts can be two questions about the same complete ingredient entry.
    multiple_questions = q.count("?") > 1 and matches != ["kb-013"]
    if (len(matches) != 1 or extra_topic or multiple_questions or ORDER_STATUS.search(q)
            or ("kb-010" in matches and re.search(r"refund|money back", q))):
        return None
    entry_id = matches[0]
    text = _POLICIES[entry_id]
    # The supplied safety entry is an instruction; render it as a customer reply.
    if entry_id == "kb-003":
        text = "Daily Brew products are food, not medicine. Please consult your doctor about pregnancy, heart conditions or medication. I can't give medical advice."
    elif entry_id == "kb-011":
        text = APOLOGY + text + " Please contact the support team with these details for review."
    elif entry_id == "kb-004":
        # Keep factual dispatch/transit sentences, not the internal handoff instruction.
        text = text.split(" For order status,", 1)[0]
    elif entry_id == "kb-001":
        # Keep both refrigeration and opened lifetime together; add unopened conditions.
        text = text.split(" Store coffee beans", 1)[0] + " " + _POLICIES["kb-015"]
        return text, ["kb-001", "kb-015"]
    elif entry_id == "kb-013" and "sugar" in q:
        text = "The KB says no added sugar; it does not establish that the product is sugar-free. " + text
    return text, [entry_id]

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
    policy = policy_answer(question)
    if policy:
        text, ids = policy
        return _result(question, text, 0, 0, start, "policy", ids)
    other_intent = re.search(r"cancel|refund|discount|coupon|caffeine|pregnan|medic|heart|how (do|can) i|how long", question, re.I)
    if ORDER_STATUS.search(question) and not MEDICAL.search(question) and not other_intent:
        return _result(question, prefix + HANDOFF, 0, 0, start, "order_handoff", [])
    hits = retrieve(question, k=TOP_K)
    if not hits:
        return _result(question, prefix + NO_KB, 0, 0, start, "no_kb_fallback", [])
    kb = "\n".join(f"id: {e['id']}\ntopic: {e['topic']}\ntext: {e['text']}\n" for e, _ in hits)
    system = SYSTEM_PROMPT.format(kb=kb)
    ids = [e["id"] for e, _ in hits]
    # Exact question match avoids collapsing distinct order IDs, negations or languages.
    key = (llm.PROVIDER, llm.MODEL, llm.MAX_OUTPUT_TOKENS, llm.TEMPERATURE, system, question)
    cached = _CACHE.get(key)
    if cached and time.monotonic() - cached[0] < CACHE_TTL_S:
        _CACHE.move_to_end(key)
        return _result(question, cached[1], 0, 0, start, "cache", ids)
    if cached:
        del _CACHE[key]
    text, tin, tout = call_llm(system, question)
    if text and text.strip():
        _CACHE[key] = (time.monotonic(), text)
        while len(_CACHE) > CACHE_LIMIT:
            _CACHE.popitem(last=False)
    return _result(question, text, tin, tout, start, "llm", ids)


if __name__ == "__main__":
    with open("eval/questions.txt", encoding="utf-8") as source:
        questions = [q.strip() for q in source if q.strip()]
    results = [answer(q) for q in questions]
    with open("results_optimized.json", "w", encoding="utf-8") as destination:
        json.dump(results, destination, indent=2, ensure_ascii=False)
    print("done:", len(results), "questions;", sum(r["llm_called"] for r in results), "used the LLM")
