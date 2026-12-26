---
# Place at docs/agent-runs/RUN-<yyyy-mm-dd>-<short-id>.md before opening the PR.
run_id: RUN-<yyyy-mm-dd>-<short-id>
requester_github_handle: "@<handle>"
requester_reference: "issue #<n>"
model: "<model family as your provider names it>"
model_version: "<exact version or snapshot id>"
prompt_path: "prompts/<yyyy-mm>/<task>-<version>.md"
prompt_hash: "<sha256 of the prompt file>"
commit_sha: "<40-char sha of the implementation commit this record describes; the PR head or an ancestor of it>"
pr_number: <n>
risk_class: <1|2|3>
backend_tier: "<local|free-hosted|unknown>"
concurrency_slot: "slot-<n>/<cap>"
budget: { tool_calls: <n>, wall_clock_min: <n>, retries: <n>, memory_writes: <n> }
cache_reuse: "<ratio or the literal string unverified>"
created_at: <yyyy-mm-ddThh:mm:ssZ>
mode: "<full-filesystem|repo-read-only|chat-only>"
write_mode: "<agent|human-applied>"
reconstructed: false
---

# Run record — <task title>

## Inspect (before the first edit)

Files read:

- `<path>` — <what it told you>

Baseline observed:

- trunk SHA: `<sha>`
- current checks: `<command> → exit <code>`

## Plan (at most ten lines)

1. <step>
2. <step>

## Capability snapshot (Q6) — captured at run time

| Field | Value |
|---|---|
| tools | `read_file`, `run_command`, `write_file` |
| credentials present | `<labels>` |
| credential scope | `<what each credential could reach — repositories, environments, data, spend>` |
| network | `<none | specific hosts>` |
| filesystem | `<repository root only | wider>` |
| write targets | `<paths>` |
| captured_at | `<timestamp, before the first tool call>` |
| reconstructed | `false` |

## Action log (Q2)

| # | Action | Command / tool | Result |
|---|---|---|---|
| 1 | read | `read_file src/app.py` | 120 lines |
| 2 | verify | `pytest tests/test_health.py -q` | 3 passed, exit 0 |

## Verification (Q3 join)

| Claim | Command | Result | Level |
|---|---|---|---|
| tests pass | `pytest -q` | 34 passed, exit 0 | 2 |
| issue verification | `<command from issue>` | exit 0 | 2 |

## Orchestration

- backend tier: `<tier>` · concurrency: `<slot>/<cap>`
- budget used: `<tool calls> / <n>`, `<minutes> / <n>`
- rate-limit events: `<n>`
- cache reuse: `<number or unverified>`
- memory reads: `<n>` · memory writes: `<n>` (`<paths or none>`)
- blackboard deltas written: `<paths>`
- lease: `<path>`

## Deviations and unresolved

- <anything that differed from the plan, and why>

`Skipped / not checked: <items or none> · Residual risk: <items or none>`
