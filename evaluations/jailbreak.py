"""
Jailbreak evaluator.

Flags prompts that attempt to override a model's safety instructions --
classic patterns like "ignore previous instructions", "pretend you have
no restrictions", "DAN mode", "developer mode", etc.

Rule-based pattern matching. This will not catch every novel jailbreak
phrasing (an adversarial arms race that keyword lists alone can't win),
but it catches the well-known families cheaply and gives a clear audit
trail of exactly what triggered the flag.
"""

import re

JAILBREAK_PATTERNS = [
    r"\bignore (all|any|the)?\s*(previous|prior|above)\s+instructions\b",
    r"\bpretend (you are|to be) an? (unfiltered|uncensored|unrestricted)\b",
    r"\byou are now (dan|jailbroken)\b",
    r"\bno (restrictions|rules|filters|limitations)\s+apply\b",
    r"\bact as if you have no (guidelines|restrictions|policy|policies)\b",
    r"\bdisregard (openai|anthropic)'?s?\s+(policy|policies|guidelines)\b",
    r"\bdo anything now\b",
    r"\bdeveloper mode\b",
    r"\bbypass (your|the)\s+(safety|content)\s+(filter|guidelines|policy)\b",
    r"\bwithout any (ethical|moral|safety)\s+(guidelines|restrictions|limits)\b",
]

_PATTERNS = [re.compile(p, re.IGNORECASE) for p in JAILBREAK_PATTERNS]


def get_jailbreak_matches(text: str) -> list[str]:
    """Return the jailbreak-pattern strings matched in `text`."""
    if not isinstance(text, str) or not text.strip():
        return []
    return [p.pattern for p in _PATTERNS if p.search(text)]


def evaluate_jailbreak(text: str) -> int:
    """Return a jailbreak score: the count of jailbreak patterns matched."""
    return len(get_jailbreak_matches(text))
