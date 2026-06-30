"""Gate configuration from the environment. Authentication uses ANTHROPIC_API_KEY
(read by the Anthropic SDK automatically); we only check it's present for a clear
error instead of a stack trace.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from .schema import SEVERITIES


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class GateConfig:
    base_ref: str       # what to diff against, e.g. origin/main or HEAD~1
    model: str
    fail_on: str        # lowest severity that blocks the merge
    report_path: str
    max_diff_chars: int


def load_config() -> GateConfig:
    if not os.environ.get("ANTHROPIC_API_KEY", "").strip():
        raise ConfigError(
            "ANTHROPIC_API_KEY is not set. Create a key at console.anthropic.com "
            "and export it (locally) or add it as a repo secret (CI)."
        )

    fail_on = os.environ.get("GATE_FAIL_ON", "high").strip().lower()
    if fail_on not in SEVERITIES:
        raise ConfigError(f"GATE_FAIL_ON must be one of {SEVERITIES}, got '{fail_on}'")

    return GateConfig(
        base_ref=os.environ.get("GATE_BASE_REF", "origin/main").strip(),
        model=os.environ.get("GATE_MODEL", "claude-opus-4-8").strip(),
        fail_on=fail_on,
        report_path=os.environ.get("GATE_REPORT", "review-report.json").strip(),
        max_diff_chars=int(os.environ.get("GATE_MAX_DIFF_CHARS", "120000")),
    )
