"""Adapted from Mads Lorentzen and ai-job-search contributors, tools/rank_state.py.
MIT license and pinned upstream source in guide/THIRD_PARTY.md.
"""
from fractions import Fraction
import unicodedata

def norm(text) -> str:
    """Ignore case and separators without discarding non-Latin identity."""
    text = unicodedata.normalize("NFC", str(text or "").casefold())
    # Combining marks can distinguish names even after NFC (e.g. Indic vowels).
    return "".join(
        char for char in text
        # "+" and "#" carry identity: "C++", "C#" and "C" are different jobs.
        if char.isalnum() or char in "+#" or unicodedata.category(char).startswith("M")
    )


def overall_score(scores: dict, weights: dict) -> int:
    if not isinstance(scores, dict):
        raise ValueError("scores must be an object")
    total = Fraction(0)
    for dim, weight in weights.items():
        value = scores.get(dim)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"missing or non-numeric score '{dim}'")
        if not 0 <= value <= 100:
            raise ValueError(f"score '{dim}' must be finite and between 0 and 100")
        # Scores and documented percentage weights are decimal quantities.
        # Binary float summation can turn 59.5 into 59.49999999999999 and drop
        # an otherwise valid result into the lower verdict band.
        total += Fraction(str(value)) * Fraction(str(weight)) / 100
    return int(total + Fraction(1, 2))
