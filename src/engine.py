"""Refactoring engine — sends validated code to the LLM and parses the result.

The engine is deliberately thin: validate → prompt → call → parse.
"""

from __future__ import annotations

import os
import re
import sys

from openai import OpenAI

from .prompts import SYSTEM_PROMPT, build_user_prompt
from .sanitizer import InputValidationError, validate_and_sanitise


class ConfigError(Exception):
    """Raised when required environment variables are missing."""


def _get_client() -> tuple[OpenAI, str]:
    """Build an OpenAI-compatible client from env vars.

    Returns (client, model_name).
    """
    api_key = os.getenv("LLM_API_KEY", "").strip()
    if not api_key:
        raise ConfigError(
            "LLM_API_KEY is not set.  "
            "Copy .env.example → .env and fill in your key."
        )

    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").strip()
    model = os.getenv("LLM_MODEL", "gpt-4o-mini").strip()

    client = OpenAI(api_key=api_key, base_url=base_url)
    return client, model


_CODE_FENCE_RE = re.compile(
    r"## Refactored Code\s*```[a-zA-Z]*\n(.*?)```",
    re.DOTALL,
)


def _extract_refactored_code(response_text: str) -> str | None:
    """Pull the final code block out of the structured LLM response."""
    m = _CODE_FENCE_RE.search(response_text)
    return m.group(1).strip() if m else None


def refactor(file_path: str, *, code_only: bool = False) -> str:
    """Read *file_path*, refactor via LLM, and return the result.

    Parameters
    ----------
    file_path:
        Path to the source file to refactor.
    code_only:
        If ``True``, return only the refactored source code (no analysis /
        plan narrative).

    Returns
    -------
    str
        The full LLM response, or just the code block if *code_only* is set.

    Raises
    ------
    InputValidationError
        If the file fails safety checks.
    ConfigError
        If LLM credentials are missing.
    FileNotFoundError
        If *file_path* does not exist.
    """
    with open(file_path, "rb") as fh:
        raw = fh.read()

    clean_source = validate_and_sanitise(raw)

    client, model = _get_client()

    user_prompt = build_user_prompt(clean_source, os.path.basename(file_path))

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )

    full_text: str = response.choices[0].message.content or ""

    if code_only:
        code = _extract_refactored_code(full_text)
        if code is None:
            print(
                "Warning: could not extract code block from LLM response. "
                "Returning full response.",
                file=sys.stderr,
            )
            return full_text
        return code

    return full_text
