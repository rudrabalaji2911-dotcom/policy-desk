"""Split Markdown policy documents by heading and into overlapping word windows."""


def split_sections(markdown: str) -> list[tuple[str, str]]:
    """Split Markdown on '## ' headings into (section_name, body) pairs."""
    sections: list[tuple[str, str]] = []
    current = "General"
    lines: list[str] = []
    for raw in markdown.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            body = "\n".join(lines).strip()
            if body:
                sections.append((current, body))
            current = line[3:].strip() or "General"
            lines = []
        elif line.startswith("# ") and not sections and not lines:
            # Skip top-level document title before the first section.
            continue
        else:
            lines.append(raw)
    tail = "\n".join(lines).strip()
    if tail:
        sections.append((current, tail))
    return sections


def split_words(text: str, max_words: int = 120, overlap: int = 20) -> list[str]:
    """Cut long text into windows that share overlap words at the boundaries."""
    if overlap < 0 or overlap >= max_words:
        raise ValueError("overlap must be non-negative and smaller than max_words")
    words = text.split()
    if not words:
        return []
    pieces: list[str] = []
    start = 0
    while start < len(words):
        pieces.append(" ".join(words[start : start + max_words]))
        if start + max_words >= len(words):
            break
        start += max_words - overlap
    return pieces


def chunk_document(markdown: str, max_words: int = 120) -> list[tuple[str, str]]:
    """Return (section, chunk_text) pairs for all non-empty sections in markdown."""
    overlap = min(20, max_words // 6)
    chunks: list[tuple[str, str]] = []
    for section, body in split_sections(markdown):
        for piece in split_words(body, max_words=max_words, overlap=overlap):
            chunks.append((section, piece))
    return chunks
