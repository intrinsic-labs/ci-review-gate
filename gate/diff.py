"""Compute the PR diff to review. One concern: shell out to git, return text."""
from __future__ import annotations

import subprocess


def get_diff(base_ref: str, max_chars: int) -> tuple[str, bool]:
    """Return (diff_text, truncated) for `base_ref...HEAD` (changes since the
    merge-base). Truncated to max_chars to bound token usage.
    """
    result = subprocess.run(
        ["git", "diff", f"{base_ref}...HEAD", "--unified=3"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git diff failed: {result.stderr.strip()}")

    diff = result.stdout
    if len(diff) > max_chars:
        return diff[:max_chars] + "\n\n[diff truncated for review]\n", True
    return diff, False
