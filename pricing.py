"""Cost model.  cost_per_question_USD = (in_tokens * price_in + out_tokens * price_out) / 1_000_000
                cost_per_1000_INR    = cost_per_question_USD * 1000 * USD_INR

Prices are USD per 1M tokens. The table below is a convenience only: PRICES CHANGE, so verify
against your provider's pricing page, or override via env vars (recommended):
    PRICE_IN_USD_PER_M, PRICE_OUT_USD_PER_M, USD_INR
"""
import os
from llm import PROVIDER, MODEL

PRICES = {  # (input, output) USD / 1M tokens: VERIFY before quoting in the README
    ("openai", "gpt-4o-mini"): (0.15, 0.60),
    ("gemini", "gemini-2.0-flash"): (0.10, 0.40),
    ("groq", "llama-3.1-8b-instant"): (0.05, 0.08),
    ("mock", "mock"): (1.00, 2.00),  # illustrative only
}


def usd_inr():
    return float(os.getenv("USD_INR", "88"))  # update to today's rate


def get_prices():
    if os.getenv("PRICE_IN_USD_PER_M") and os.getenv("PRICE_OUT_USD_PER_M"):
        return float(os.environ["PRICE_IN_USD_PER_M"]), float(os.environ["PRICE_OUT_USD_PER_M"])
    if (PROVIDER, MODEL) in PRICES:
        return PRICES[(PROVIDER, MODEL)]
    raise SystemExit(f"No price known for {PROVIDER}/{MODEL}. Set PRICE_IN_USD_PER_M and "
                     f"PRICE_OUT_USD_PER_M in .env (look them up on the provider's pricing page).")
