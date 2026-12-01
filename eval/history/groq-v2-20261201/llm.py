"""Provider-agnostic LLM call. Stdlib only (no SDKs), so setup is `cp .env.example .env`.

call_llm(system, user) -> (answer_text, input_tokens, output_tokens)
Token counts come from the provider's own usage fields (never estimated),
except for the offline `mock` provider used by the unit tests.
"""
import json, os, time, urllib.error, urllib.request
from pathlib import Path
import shlex


def _load_dotenv(path=".env"):
    if os.path.exists(path):
        for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                parts = shlex.split(v, comments=True)
                os.environ.setdefault(k.strip(), " ".join(parts))


_load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "mock").lower()
DEFAULT_MODELS = {
    "anthropic": "",
    "openai": "gpt-4o-mini",
    "gemini": "gemini-2.5-flash-lite",
    "groq": "openai/gpt-oss-20b",
    "mock": "mock",
}
MODEL = os.getenv("LLM_MODEL") or DEFAULT_MODELS.get(PROVIDER, "")
MAX_OUTPUT_TOKENS = 400
TEMPERATURE = 0.2
_METRICS = {"http_attempts": 0, "retry_wait_s": 0.0}


def reset_metrics():
    _METRICS.update(http_attempts=0, retry_wait_s=0.0)


def request_metrics():
    return dict(_METRICS)


def _post(url, headers, body, retries=5):
    reset_metrics()
    data = json.dumps(body).encode("utf-8")
    for attempt in range(retries):
        _METRICS["http_attempts"] += 1
        req = urllib.request.Request(url, data=data, headers={
            "Content-Type": "application/json", "User-Agent": "BrewBuddy/1.0", **headers})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "ignore")
            exhausted = "credit_balance_exhausted" in detail or "insufficient_quota" in detail
            if e.code in (429, 500, 502, 503) and not exhausted and attempt < retries - 1:
                try:
                    delay = float(e.headers.get("retry-after", "10"))
                except (TypeError, ValueError):
                    delay = 10.0
                e.close()
                wait_start = time.perf_counter()
                time.sleep(min(60, max(1, delay) + attempt * 2))
                _METRICS["retry_wait_s"] += time.perf_counter() - wait_start
                continue
            e.close()
            raise RuntimeError(f"{PROVIDER} HTTP {e.code}: {detail[:300]}")


def call_llm(system, user, model=None):
    model = model or MODEL
    if PROVIDER != "mock":
        key_name = {"openai": "OPENAI_API_KEY", "groq": "GROQ_API_KEY",
                    "anthropic": "ANTHROPIC_API_KEY", "gemini": "GEMINI_API_KEY"}.get(PROVIDER)
        if not key_name:
            raise ValueError(f"Unknown LLM_PROVIDER={PROVIDER!r}")
        if not model:
            raise ValueError("Set LLM_MODEL to a model supported by your provider.")
        if not os.getenv(key_name):
            raise ValueError(f"Set {key_name} in your local .env file.")
    if PROVIDER == "anthropic":
        r = _post("https://api.anthropic.com/v1/messages",
                  {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"},
                  {"model": model, "max_tokens": MAX_OUTPUT_TOKENS, "temperature": TEMPERATURE,
                   "system": system, "messages": [{"role": "user", "content": user}]})
        text = "".join(b.get("text", "") for b in r["content"])
        return text, r["usage"]["input_tokens"], r["usage"]["output_tokens"]

    if PROVIDER in ("openai", "groq"):
        url = ("https://api.openai.com/v1/chat/completions" if PROVIDER == "openai"
               else "https://api.groq.com/openai/v1/chat/completions")
        key = os.environ["OPENAI_API_KEY" if PROVIDER == "openai" else "GROQ_API_KEY"]
        body = {"model": model, "max_tokens": MAX_OUTPUT_TOKENS, "temperature": TEMPERATURE,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if PROVIDER == "groq" and model.startswith("openai/gpt-oss-"):
            # Give reasoning and the final answer room; identical settings for both versions.
            body.pop("max_tokens")
            body.update(max_completion_tokens=1024, reasoning_effort="low", include_reasoning=False)
        r = _post(url, {"Authorization": f"Bearer {key}"}, body)
        return r["choices"][0]["message"]["content"], r["usage"]["prompt_tokens"], r["usage"]["completion_tokens"]

    if PROVIDER == "gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        r = _post(url, {"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, {"system_instruction": {"parts": [{"text": system}]},
                            "contents": [{"role": "user", "parts": [{"text": user}]}],
                            "generationConfig": {"maxOutputTokens": MAX_OUTPUT_TOKENS, "temperature": TEMPERATURE}})
        candidates = r.get("candidates", [])
        if not candidates:
            raise RuntimeError("Gemini returned no answer candidate; check safety feedback or model access.")
        text = "".join(p.get("text", "") for p in candidates[0].get("content", {}).get("parts", [])
                       if not p.get("thought"))
        if not text.strip():
            raise RuntimeError("Gemini returned no answer text; the response may be blocked or token-limited.")
        u = r["usageMetadata"]
        # "thinking" tokens are billed as output on Gemini 2.5 models
        return text, u["promptTokenCount"], u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)

    if PROVIDER == "mock":  # offline, for tests only. NEVER report numbers from this.
        return f"[mock answer] {user}", (len(system) + len(user)) // 4, 20

    raise ValueError(f"Unknown LLM_PROVIDER={PROVIDER!r}")
