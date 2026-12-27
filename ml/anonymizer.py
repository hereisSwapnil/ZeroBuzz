"""Stable, best-effort redaction. Treat even redacted records as private."""

import re


def anonymize_text(text: str) -> str:
    """Use fixed placeholders so repeated pulls and duplicate detection agree."""
    text = re.sub(r"(?i)https?://\S+|www\.\S+", "link", text or "")
    text = re.sub(r"[\w.+-]+@[\w.-]+", "address", text)
    text = re.sub(r"(?i)[\w.]*swapnil[\w.]*", "person", text)
    text = re.sub(r"(?i)\b(dear|hi|hello|hey|mr\.|mrs\.|ms\.)\s+[a-z]+\b", r"\1 person", text)
    return re.sub(r"\d{4,}", "0000", text)
