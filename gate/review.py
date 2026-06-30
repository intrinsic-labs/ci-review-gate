"""Call Claude to review the diff and return validated findings.

Uses the official Anthropic SDK with structured outputs (output_config.format),
so the response is constrained to REVIEW_SCHEMA — no brittle prose parsing.
"""
from __future__ import annotations

import json
from typing import Any

from anthropic import Anthropic

from .schema import REVIEW_SCHEMA, SYSTEM_PROMPT


def review_diff(diff_text: str, model: str) -> dict[str, Any]:
    client = Anthropic()  # reads ANTHROPIC_API_KEY from the environment

    response = client.messages.create(
        model=model,
        max_tokens=16000,
        thinking={"type": "adaptive"},  # better bug-finding; supported on Opus 4.8
        system=SYSTEM_PROMPT,
        output_config={"format": {"type": "json_schema", "schema": REVIEW_SCHEMA}},
        messages=[{"role": "user", "content": f"Review this diff:\n\n{diff_text}"}],
    )

    if response.stop_reason == "refusal":
        raise RuntimeError("Model refused to review this diff.")

    return json.loads(_final_text(response))


def _final_text(response: Any) -> str:
    """Return the last text block — the schema-constrained JSON payload.
    (Adaptive thinking emits a thinking block before the text block.)"""
    text = None
    for block in response.content:
        if getattr(block, "type", None) == "text":
            text = block.text
    if text is None:
        raise RuntimeError("No text block in model response.")
    return text
