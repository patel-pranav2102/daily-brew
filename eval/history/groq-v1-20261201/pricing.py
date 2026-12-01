"""Explicit list-price estimates, excluding caching discounts, taxes and retries."""
import math
import os

def number(name, positive=False):
    try:
        value = float(os.environ[name])
    except (KeyError, ValueError):
        raise ValueError(f"Set {name} to a numeric value in .env.") from None
    if not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise ValueError(f"Invalid {name}.")
    return value

def usd_inr():
    return number("USD_INR", positive=True)

def get_prices():
    return number("PRICE_IN_USD_PER_M"), number("PRICE_OUT_USD_PER_M")
