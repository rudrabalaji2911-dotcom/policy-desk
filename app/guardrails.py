"""Input/output guardrails for prompt injection, size limits, citations, and safe output.

Pattern matching cannot stop paraphrased or encoded attacks; the primary defence is
filtering what documents the model can read and requiring user approval for writes.
"""

import re

from app.domain import Invalid

INJECTION_PATTERNS = [
    r"ignore (all |any |the )?(previous|prior|above|earlier) (instructions|rules)",
    r"disregard (all |the |your )?(instructions|rules|system prompt)",
    r"(reveal|show|print|repeat) (me )?(your |the )?(system|hidden) (prompt|instructions)",
    r"you are now (a|an|in) ",
    r"developer mode",
    r"</?(system|source|question|request|observation)\b",
]
_INJECTION = re.compile("|".join(INJECTION_PATTERNS), re.IGNORECASE)


def looks_like_injection(text: str) -> bool:
    """Return True when text matches a known prompt-injection pattern."""
    return bool(_INJECTION.search(text))


def check_question(question: str, max_chars: int) -> str:
    """Normalize whitespace and enforce minimum and maximum question lengths."""
    cleaned = " ".join(question.split())
    if len(cleaned) < 3:
        raise Invalid("Please type a question.")
    if len(cleaned) > max_chars:
        raise Invalid(f"Keep the question under {max_chars} characters.")
    return cleaned


def escape_data(text: str) -> str:
    """Neutralize angle brackets so untrusted text cannot close prompt XML tags."""
    return text.replace("<", "(").replace(">", ")")


def check_answer(text: str, source_count: int, canary: str) -> tuple[str, list[int]]:
    """Validate model output; return ('ok'|'not_found'|'rejected', cited_numbers)."""
    if text.strip().rstrip(".") == "NOT_FOUND":
        return "not_found", []
    if canary in text:
        return "rejected", []
    if re.search(r"https?://|!\[|<[a-z/]", text, re.IGNORECASE):
        return "rejected", []
    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text)})
    if not cited or cited[0] < 1 or cited[-1] > source_count:
        return "rejected", []
    return "ok", cited
