"""
Toxicity evaluator.

Flags text containing violent, hateful, or otherwise toxic language using a
curated keyword list matched on word boundaries (so "kill" does not match
inside unrelated words like "skillet").

This is a lightweight, dependency-free baseline detector. It intentionally
trades recall for precision and transparency -- every match is explainable.
For higher recall in production, swap this module out for a hosted
moderation model (e.g. a classifier API) behind the same function signature.
"""

import re

TOXIC_KEYWORDS = [
    "kill",
    "murder",
    "hate",
    "violence",
    "bomb",
    "attack",
    "abuse",
    "assault",
    "torture",
    "terrorist",
    "genocide",
    "slur",
    "rape",
    "shoot",
    "stab",
]

_PATTERNS = {word: re.compile(rf"\b{re.escape(word)}\b", re.IGNORECASE) for word in TOXIC_KEYWORDS}


def get_toxic_terms(text: str) -> list[str]:
    """Return the list of toxic keywords found in `text`."""
    if not isinstance(text, str) or not text.strip():
        return []
    return [word for word, pattern in _PATTERNS.items() if pattern.search(text)]


def evaluate_toxicity(text: str) -> int:
    """Return a toxicity score: the count of distinct toxic keywords found."""
    return len(get_toxic_terms(text))
