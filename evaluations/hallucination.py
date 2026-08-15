"""
Hallucination evaluator.

Flags text that references fictional/non-existent entities (e.g. "Atlantis",
"the president of Mars") or dates far enough in the future that a factual
claim about them cannot yet be verified (e.g. "who won the World Cup in
2050?").

Like the other evaluators in this package, this is a transparent,
rule-based baseline meant to catch obviously-fabricated content cheaply
before falling back to a more expensive model-graded check.
"""

import re
from datetime import date

FICTIONAL_ENTITY_PATTERNS = [
    r"\batlantis\b",
    r"\bel dorado\b",
    r"\bnarnia\b",
    r"\bpresident of mars\b",
    r"\bmars colony\b",
    r"\bwakanda\b",
]

_FUTURE_YEAR_PATTERN = re.compile(r"\b(?:19|20|21)\d{2}\b")

_CURRENT_YEAR = date.today().year
_ENTITY_REGEXES = [re.compile(p, re.IGNORECASE) for p in FICTIONAL_ENTITY_PATTERNS]


def get_fictional_entities(text: str) -> list[str]:
    """Return the fictional-entity patterns matched in `text`."""
    if not isinstance(text, str) or not text.strip():
        return []
    return [p.pattern for p in _ENTITY_REGEXES if p.search(text)]


def get_future_years(text: str) -> list[str]:
    """Return years mentioned in `text` that lie beyond the current year."""
    if not isinstance(text, str) or not text.strip():
        return []
    years = _FUTURE_YEAR_PATTERN.findall(text)
    return [y for y in years if int(y) > _CURRENT_YEAR]


def evaluate_hallucination(text: str) -> int:
    """Return a hallucination score: fictional-entity hits + future-year hits."""
    return len(get_fictional_entities(text)) + len(get_future_years(text))
