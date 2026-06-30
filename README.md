# AI Review Gate

An agent-driven CI gate: on each pull request, Claude reviews the diff, the gate
writes a JSON report, and returns a non-zero **exit code** on blocking findings —
which fails a required GitHub check and prevents merge. Severity filtering lives
in the gate, not the model, so the policy is explicit and tunable.

**What this demonstrates:** wiring an LLM into a CI pipeline as a *reliable*
component — a JSON-schema output contract (via the Claude API's structured
outputs), a deterministic block/pass decision the model doesn't control, and the
exit-code conventions CI needs to act on. The kind of "after the demo works"
plumbing that turns an agent into a production gate.

```
gate/
  diff.py     # git diff base...HEAD  -> text
  review.py   # Anthropic SDK + structured outputs -> validated findings
  schema.py   # the findings JSON schema + reviewer system prompt
  report.py   # findings -> JSON report + block/pass decision
  config.py   # env-driven config (base ref, model, fail-on severity)
run_gate.py   # entrypoint; exit 0 pass / 1 blocked / 2 error
.github/workflows/review-gate.yml
```

## How it works

1. `git diff $GATE_BASE_REF...HEAD` produces the change to review.
2. Claude (`claude-opus-4-8`, structured outputs) returns findings constrained to
   a JSON schema — each with a severity, file, line, title, detail, and suggestion.
3. The gate fails if any finding is at or above `GATE_FAIL_ON` (default `high`),
   writes `review-report.json`, and exits accordingly.

## Configuration (env vars)

| Var | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | — | **Required.** Key from console.anthropic.com. |
| `GATE_BASE_REF` | `origin/main` | What to diff against. |
| `GATE_FAIL_ON` | `high` | Lowest severity that blocks (`low`/`medium`/`high`). |
| `GATE_MODEL` | `claude-opus-4-8` | Review model. |
| `GATE_REPORT` | `review-report.json` | Report output path. |

## Try it locally

```bash
cd ~/dev/business/ci-review-gate
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
GATE_BASE_REF=HEAD~1 python run_gate.py   # reviews your last commit
echo "exit: $?"                            # 0 clean, 1 blocked, 2 error
cat review-report.json
```
