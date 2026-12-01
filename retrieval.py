"""BM25 retrieval over /kb. Pure Python, no dependencies.

Why BM25 and not embeddings: the KB is ~20 short entries, so lexical search is free, instant,
needs no extra API call (an embedding call would eat into the savings) and is easy to debug.
Known weakness: vocabulary mismatch (Hinglish, synonyms). We patch that with a small, explicit
query-expansion table, and we measure the result instead of assuming it works.
"""
import glob, math, os, re
from collections import Counter

KB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kb")

STOP = set("""a an the is are was were be been am do does did i my me you your it its of to in on for and or can
how what who when where which this that have has we our with at by from about any so if will would should there
their they much many please tell kya hai hain ka ke ki ko se mein me pe par ho hoga aur ya bhi na to""".split())

# Hinglish -> English (query side only)
HINGLISH = {
    "kitne": "how many", "kitna": "how much", "din": "day", "chalega": "last", "chalta": "last",
    "kaise": "how", "banaye": "make", "banate": "make", "banau": "make", "banane": "make", "ghar": "home",
    "kahan": "where", "mera": "my", "kab": "when", "aayega": "arrive deliver", "pahunchega": "arrive deliver",
    "kharab": "spoil", "paise": "refund", "wapas": "refund return", "kholne": "open", "khulne": "open",
    "garbhavati": "pregnancy", "dil": "heart", "mausam": "", "chai": "",
}
# Query expansion: bridge customer wording -> KB wording
EXPAND = {
    "last": "day finish open refrigerate", "expire": "day finish open refrigerate", "expiry": "day finish open refrigerate",
    "spoil": "day finish open refrigerate", "shelf": "day finish open refrigerate", "fresh": "day open refrigerate",
    "pregnant": "pregnancy", "leak": "damaged refund report", "refund": "damaged report",
    "discount": "code offer first", "coupon": "code offer first", "promo": "code offer first", "offer": "code first",
    "cancel": "order ship cancelled", "delivery": "ship business day pin code", "deliver": "ship business day pin code",
    "nut": "allergen hazelnut tree", "allergy": "allergen hazelnut tree", "allergic": "allergen hazelnut tree",
    "contact": "support hours email whatsapp", "call": "support hours email whatsapp", "grind": "coarse medium fine",
}
MEDICAL = re.compile(r"pregnan|garbh|breastfeed|nursing|heart|cardiac|blood pressure|\bbp\b|diabet|medic|tablet|"
                     r"\bpill|doctor|anxiety|ulcer|thyroid|epilep|\bkid|child|health|disease", re.I)

_ENTRY = re.compile(r"id:\s*(?P<id>\S+)\s*\n\s*topic:\s*(?P<topic>.+?)\s*\n\s*text:\s*(?P<text>.+)", re.S)


def load_entries(kb_dir=KB_DIR):
    entries = []
    for p in sorted(glob.glob(os.path.join(kb_dir, "*.md"))):
        with open(p, encoding="utf-8") as source:
            m = _ENTRY.search(source.read())
        if not m:
            raise ValueError(f"Malformed KB file (need id/topic/text): {p}")
        entries.append({"id": m["id"], "topic": m["topic"], "text": " ".join(m["text"].split())})
    return entries


def stem(t):
    stripped = False
    for suf in ("ing", "ed", "s"):
        if len(t) > len(suf) + 2 and t.endswith(suf):
            t, stripped = t[: -len(suf)], suf != "s"
            break
    if len(t) > 3 and t.endswith("e"):
        t = t[:-1]
    if stripped and len(t) > 3 and t[-1] == t[-2]:
        t = t[:-1]  # shipp -> ship
    return t


def analyze(text, expand=False):
    words = re.findall(r"[a-z0-9]+", text.lower())
    if expand:
        extra = []
        for w in words:
            extra += HINGLISH.get(w, "").split()
        words += extra
        extra = []
        for w in words:
            extra += EXPAND.get(w, "").split() + EXPAND.get(stem(w), "").split()
        words += extra
    return [stem(w) for w in words if w not in STOP and len(w) > 1]


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tf = [Counter(d) for d in docs]
        self.len = [len(d) for d in docs]
        self.avg = sum(self.len) / len(docs)
        df = Counter(t for d in docs for t in set(d))
        n = len(docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def score(self, q_tokens):
        out = []
        for tf, ln in zip(self.tf, self.len):
            s = 0.0
            for t in set(q_tokens):
                if t in tf:
                    s += self.idf[t] * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * ln / self.avg))
            out.append(s)
        return out


_ENTRIES = load_entries()
_INDEX = BM25([analyze((e["topic"] + " ") * 2 + e["text"]) for e in _ENTRIES])


def retrieve(query, k=3, min_score=2.0):
    """Return up to k [(entry, score)], best first. Medical questions ALWAYS include the
    health-safety entry (safety rule beats ranking: a missed disclaimer is the worst failure)."""
    scores = _INDEX.score(analyze(query, expand=True))
    ranked = sorted(zip(_ENTRIES, scores), key=lambda x: -x[1])
    hits = [(e, s) for e, s in ranked if s >= min_score][:k]
    if MEDICAL.search(query) and not any(e["topic"] == "health-safety" for e, _ in hits):
        safety = next(e for e in _ENTRIES if e["topic"] == "health-safety")
        hits = [(safety, 99.0)] + hits[: k - 1]
    return hits
