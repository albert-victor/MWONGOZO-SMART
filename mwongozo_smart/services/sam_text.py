"""Plain-text cleanup for SAM assistant replies."""

from __future__ import annotations

import re

_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002700-\U000027BF"
    "\U0001F600-\U0001F64F"
    "\U00002600-\U000026FF"
    "]+",
    flags=re.UNICODE,
)


def sanitize_sam_reply(text: str) -> str:
    """Remove markdown emphasis, code fences, and emojis for elegant plain replies."""
    out = str(text or "").strip()
    out = re.sub(r"\*\*([^*]+)\*\*", r"\1", out)
    out = re.sub(r"\*([^*]+)\*", r"\1", out)
    out = re.sub(r"`([^`]+)`", r"\1", out)
    out = re.sub(r"^#+\s*", "", out, flags=re.MULTILINE)
    out = _EMOJI_RE.sub("", out)
    out = re.sub(r"[ \t]+\n", "\n", out)
    out = re.sub(r"\n{3,}", "\n\n", out)
    out = re.sub(r"\b(?:GET|POST|PUT|DELETE|PATCH)\s+/[^\s]+", "", out, flags=re.IGNORECASE)
    out = re.sub(r"`[^`]*`", "", out)
    out = re.sub(r"\s{2,}", " ", out)
    return out.strip()
