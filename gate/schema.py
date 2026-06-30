"""The JSON schema the model must fill, plus the reviewer system prompt.

Structured-output constraints: every object sets additionalProperties=false and
lists required; no min/max or string-length constraints (unsupported).
"""

SEVERITIES = ["low", "medium", "high"]

REVIEW_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "summary": {"type": "string"},
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "severity": {"type": "string", "enum": SEVERITIES},
                    "file": {"type": "string"},
                    "line": {"type": "integer"},
                    "title": {"type": "string"},
                    "detail": {"type": "string"},
                    "suggestion": {"type": "string"},
                },
                "required": ["severity", "file", "line", "title", "detail", "suggestion"],
            },
        },
    },
    "required": ["summary", "findings"],
}

# Coverage-first: the model reports everything with a severity; the gate (not the
# model) decides what blocks. This matches the recommended pattern for current
# Claude models, which otherwise self-filter "low-severity" findings away.
SYSTEM_PROMPT = """\
You are a precise code reviewer. You are given a unified git diff for a pull request.

Report every issue you find, including ones you are uncertain about or consider \
low-severity — a separate step filters by severity, so your job is coverage, not \
filtering. Focus on correctness bugs, security issues, resource/lifecycle mistakes, \
and clearly broken logic. Do not report pure style or naming preferences.

For each finding give: severity (low | medium | high), the file path, the most \
relevant line number (use 0 if you cannot pin one), a short title, a one- to \
two-sentence detail, and a concrete suggestion. If the diff has no issues, return \
an empty findings array. Base every finding on the diff content provided.\
"""
