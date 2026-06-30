#!/usr/bin/env python3
"""AI review gate entrypoint.

  python run_gate.py        # diff base_ref...HEAD, review it, write report, set exit code

Exit codes (the CI contract):
  0  no diff, or no findings at/above GATE_FAIL_ON
  1  one or more blocking findings  -> the PR check fails and merge is blocked
  2  configuration or runtime error
"""
from __future__ import annotations

import sys

from gate.config import ConfigError, load_config
from gate.diff import get_diff
from gate.report import build_report, print_summary, write_report
from gate.review import review_diff


def main() -> int:
    try:
        config = load_config()
    except ConfigError as exc:
        print(f"config error: {exc}", file=sys.stderr)
        return 2

    try:
        diff_text, truncated = get_diff(config.base_ref, config.max_diff_chars)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if not diff_text.strip():
        report, _ = build_report({"summary": "No changes to review.", "findings": []},
                                 config.fail_on, truncated=False)
        write_report(report, config.report_path)
        print("AI review: no diff to review.")
        return 0

    try:
        result = review_diff(diff_text, config.model)
    except Exception as exc:  # noqa: BLE001 — surface any SDK/runtime error cleanly
        print(f"error: review failed: {exc}", file=sys.stderr)
        return 2

    report, should_block = build_report(result, config.fail_on, truncated)
    write_report(report, config.report_path)
    print_summary(report)
    return 1 if should_block else 0


if __name__ == "__main__":
    sys.exit(main())
