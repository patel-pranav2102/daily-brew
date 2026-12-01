"""Provider-agnostic LLM call. Stdlib only (no SDKs), so setup is `cp .env.example .env`.

call_llm(system, user) -> (answer_text, input_tokens, output_tokens)
Token counts come from the provider's own usage fields (never estimated),
except for the offline `mock` provider used by the unit tests.
"""
import json, os, time, urllib.error, urllib.request


def _load_dotenv(path=".env"):
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "mock").lower()
DEFAULT_MODELS = {
    "anthropic": "claude-haiku-5-5",
    "openai": "gpt-4o-mini",
    "gemini": "gemini-2.0-flash",
    "groq": "llama-3.1-8b-instant",
    "mock": "mock",
}
MODEL = os.getenv("LLM_MODEL") or DEFAULT_MODELS.get(PROVIDER, "")
MAX_OUTPUT_TOKENS = 400
TEMPERATURE = 0.2


def _post(url, headers, body, retries=3):
    data = json.dumps(body).encode("utf-8")
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **headers})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"{PROVIDER} HTTP {e.code}: {e.read().decode('utf-8', 'ignore')[:300]}")


def call_llm(system, user, model=None):
    model = model or MODEL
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
        r = _post(url, {"Authorization": f"Bearer {key}"},
                  {"model": model, "max_tokens": MAX_OUTPUT_TOKENS, "temperature": TEMPERATURE,
                   "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
        return r["choices"][0]["message"]["content"], r["usage"]["prompt_tokens"], r["usage"]["completion_tokens"]

    if PROVIDER == "gemini":
        url = (f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
               f"?key={os.environ['GEMINI_API_KEY']}")
        r = _post(url, {}, {"system_instruction": {"parts": [{"text": system}]},
                            "contents": [{"role": "user", "parts": [{"text": user}]}],
                            "generationConfig": {"maxOutputTokens": MAX_OUTPUT_TOKENS, "temperature": TEMPERATURE}})
        text = "".join(p.get("text", "") for p in r["candidates"][0]["content"].get("parts", []))
        u = r["usageMetadata"]
        # "thinking" tokens are billed as output on Gemini 2.5 models
        return text, u["promptTokenCount"], u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)

    if PROVIDER == "mock":  # offline, for tests only. NEVER report numbers from this.
        return f"[mock answer] {user}", (len(system) + len(user)) // 4, 20

    raise ValueError(f"Unknown LLM_PROVIDER={PROVIDER!r}")
