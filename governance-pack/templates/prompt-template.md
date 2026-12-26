# Prompt <task>-<version>

<!-- Place at prompts/<yyyy-mm>/<task>-<version>.md. Immutable once used: create a new version instead of editing. -->

- **Prompt id:** `<task>-<version>`
- **Created:** `<yyyy-mm-dd>`
- **Task type:** `<implementation | review | triage | documentation>`
- **Supersedes:** `<none | id>`
- **Prefix version:** `docs/prefix/SYSTEM_CHARTER.md` @ `<hash>`, `TOOL_SCHEMA.json` @ `<hash>`

## Role (tail of the prompt)

You are the `<builder|explorer|verifier>` for this task only.

## Task (tail of the prompt)

<Paste the issue body: requester, criteria, non-goals, file boundary, verification command, risk class.>

## Method

1. Inspect the named files and state the baseline.
2. Write the plan (max 10 lines) before editing.
3. Make the smallest complete change.
4. Run the verification command and the project tests; quote exit codes.
5. Produce the run record and one State Delta.

## Output shape

`READY | UNVERIFIED | BLOCKED | HOTFIX`, blank line, then changed / evidence / provenance / orchestration / not checked, then `Skipped / not checked: … · Residual risk: …`.

## Prohibited

Push to main · approve or merge · widen scope · secrets · durable memory writes without evidence · claiming a check that was not run.
