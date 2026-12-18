"""Mask structured personal identifiers before storage or model calls.

Only structured patterns (email, PAN, 12-digit ID, Indian phone) are masked;
free-form names and street addresses still pass through.
"""

import re

PATTERNS = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]*\w")),
    ("PAN", re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")),
    ("ID_NUMBER", re.compile(r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b")),
    ("PHONE", re.compile(r"(?<!\d)(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)")),
]


def mask_pii(text: str) -> tuple[str, dict[str, int]]:
    """Replace matched PII patterns with labels and return (masked_text, counts)."""
    found: dict[str, int] = {}
    for label, pattern in PATTERNS:
        text, count = pattern.subn(f"[{label}]", text)
        if count:
            found[label] = count
    return text, found
