"""Secret masking and redaction helpers."""

from __future__ import annotations

import re


def mask_secret(value: str, visible_chars: int = 4) -> str:
    """Mask a secret, keeping only the first few characters for recognition."""
    if not value:
        return ""
    if len(value) <= visible_chars:
        return "*" * len(value)
    return value[:visible_chars] + "*" * (len(value) - visible_chars)


def redact(text: str, secrets: list[str]) -> str:
    """Replace any occurrence of a secret with '[REDACTED]'."""
    result = text
    for secret in secrets:
        if secret:
            result = result.replace(secret, "[REDACTED]")
    return result


PATTERN_PAT = re.compile(r"(?i)(pat|token|api[_-]?key)\s*[=:]\s*[\w\-\.]{6,}")


def scrub_credentials(text: str) -> str:
    """Remove common secret-looking key/value patterns from arbitrary text."""
    return PATTERN_PAT.sub(r"\1=[REDACTED]", text)
