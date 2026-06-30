"""Turn findings into a JSON report and a block/pass decision.

The gate — not the model — decides what blocks: any finding at or above the
configured `fail_on` severity fails the check.
"""
from __future__ import annotations

import json
from typing import Any

_RANK = {"low": 1, "medium": 2, "high": 3}


def build_report(result: dict[str, Any], fail_on: str, truncated: bool) -> tuple[dict[str, Any], bool]:
    findings = result.get("findings", [])
    threshold = _RANK[fail_on]
    blocking = [f for f in findings if _RANK.get(f.get("severity"), 0) >= threshold]

    report = {
        "summary": result.get("summary", ""),
        "fail_on": fail_on,
        "diff_truncated": truncated,
        "total_findings": len(findings),
        "blocking_findings": len(blocking),
        "findings": findings,
    }
    return report, len(blocking) > 0


def write_report(report: dict[str, Any], path: str) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)


def print_summary(report: dict[str, Any]) -> None:
    print(f"\nAI review: {report['total_findings']} finding(s), "
          f"{report['blocking_findings']} at/above '{report['fail_on']}'.")
    if report["summary"]:
        print(f"  {report['summary']}")
    for f in report["findings"]:
        print(f"  [{f['severity']:^6}] {f['file']}:{f['line']} — {f['title']}")
