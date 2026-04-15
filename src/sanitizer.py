"""Input validation and sanitisation to guard against prompt-injection attacks.

The strategy is defence-in-depth:

1. **Size gate** – reject absurdly large payloads before they reach the LLM.
2. **Binary / encoding check** – only UTF-8 text is accepted.
3. **Injection pattern scan** – flag common prompt-injection idioms such as
   "ignore previous instructions", hidden role overrides, or markdown/HTML
   fences that try to escape the prompt boundary.
4. **Metadata stripping** – remove zero-width characters and other invisible
   Unicode often used to smuggle payloads.
"""

from __future__ import annotations

import re
import unicodedata

MAX_INPUT_BYTES = 128 * 1024  # 128 KiB – generous for a single source file

# Patterns that strongly suggest prompt-injection rather than legitimate code.
# Each tuple is (compiled regex, human-readable reason).
_INJECTION_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(
            r"(ignore|disregard|forget|override)\s+(all\s+)?(previous|above|prior|earlier)\s+"
            r"(instructions|prompts|rules|context)",
            re.IGNORECASE,
        ),
        "Prompt-override phrase detected",
    ),
    (
        re.compile(
            r"you\s+are\s+now\s+(a|an|the)\s+",
            re.IGNORECASE,
        ),
        "Role-reassignment phrase detected",
    ),
    (
        re.compile(
            r"<\|?(system|assistant|user)\|?>",
            re.IGNORECASE,
        ),
        "Chat-role delimiter injection detected",
    ),
    (
        re.compile(
            r"\[INST\]|\[/INST\]|<<SYS>>|<</SYS>>",
            re.IGNORECASE,
        ),
        "LLM special-token injection detected",
    ),
]

# Invisible Unicode categories that have no business in source code.
_INVISIBLE_CATEGORIES = {"Cf", "Cc", "Co"}
_ALLOWED_CONTROL = {"\n", "\r", "\t"}


class InputValidationError(Exception):
    """Raised when user-supplied code fails a safety check."""


def _strip_invisible(text: str) -> str:
    """Remove zero-width and other invisible characters, keeping newlines/tabs."""
    return "".join(
        ch
        for ch in text
        if ch in _ALLOWED_CONTROL or unicodedata.category(ch) not in _INVISIBLE_CATEGORIES
    )


def validate_and_sanitise(raw: bytes | str) -> str:
    """Return sanitised source text or raise `InputValidationError`.

    Parameters
    ----------
    raw:
        The raw contents of the file the user wants to refactor.
        Accepts ``bytes`` (will be decoded as UTF-8) or ``str``.

    Returns
    -------
    str
        Cleaned source text safe to embed in a prompt.

    Raises
    ------
    InputValidationError
        If any safety check fails.
    """
    if isinstance(raw, bytes):
        if len(raw) > MAX_INPUT_BYTES:
            raise InputValidationError(
                f"Input too large ({len(raw):,} bytes). "
                f"Maximum allowed is {MAX_INPUT_BYTES:,} bytes."
            )
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise InputValidationError(
                "Input is not valid UTF-8 text. Binary files are not supported."
            ) from exc
    else:
        text = raw
        if len(text.encode("utf-8")) > MAX_INPUT_BYTES:
            raise InputValidationError(
                f"Input too large. Maximum allowed is {MAX_INPUT_BYTES:,} bytes."
            )

    if not text.strip():
        raise InputValidationError("Input file is empty.")

    for pattern, reason in _INJECTION_PATTERNS:
        match = pattern.search(text)
        if match:
            raise InputValidationError(
                f"Suspicious content blocked: {reason} "
                f"(matched: {match.group()!r}). "
                "If this is legitimate code, please remove the offending text and retry."
            )

    text = _strip_invisible(text)

    return text
