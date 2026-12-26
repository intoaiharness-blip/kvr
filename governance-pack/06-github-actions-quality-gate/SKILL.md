---
name: 06-github-actions-quality-gate
description: "Actions gate: fixed check order, pinned actions, least privilege, fail-closed provenance, and CI fast enough to obey."
license: MIT
version: "1.7.1"
triggers:
  - adding or changing a workflow
  - CI is slow, flaky, or ignored
  - a run record or prompt hash needs automated checking
inputs:
  - the repository layout from skill 02
  - the project's real install/test commands
outputs:
  - .github/workflows/ci.yml with named, stable job names
  - machine checks for run records, prompt hashes, delta schema and lease conflicts
requires:
  - 02-repository-setup-for-agents
  - 05-pull-requests-as-collaboration
free_tier: partial
min_evidence_level: 3
---

# GitHub Actions as the Quality Gate

## 1. Purpose

This skill makes one thing true: **the same command sequence decides every change, and it fails closed.** CI is the only party in this project with no incentive to exaggerate. It executes the checks, records the exit codes, and — because this pack makes evidence itself checkable — also verifies that the change carries a run record, a real prompt hash, and valid orchestration state.

## 2. When to use

Use it when creating CI, when a check is skipped "just this once", when CI takes longer than a coffee break, or when provenance needs enforcement rather than convention.

**Do not use this skill to** build a release pipeline (skill 16), or to enforce merge blocking (skill 07 — the workflow cannot block itself; protection does).

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| A1 | What is the canonical check order? | checkout → locked install → config validate → format/lint/type → unit → build → security/deps → provenance → publish evidence | Owner | job names in `ci.yml` match this list |
| A2 | What is the runtime budget? | under 10 minutes per PR; under 5 for the fast path | Owner | median duration from `gh run list --json durationMs` |
| A3 | What is the token permission? | `contents: read` at workflow level; nothing else unless a job proves it needs it | Owner | `permissions:` block present at top level |
| A4 | How are third-party actions referenced? | full 40-character commit SHA + a comment naming the tag | Owner | `grep -n "uses:" .github/workflows/*.yml` shows SHAs |
| A5 | Which checks are required? | exactly the ones that would block a bad merge; a check nobody would block on is deleted | Owner | ruleset required list = workflow job list |

## 4. Procedure

1. **Copy `templates/ci-quality-gate.yml` to `.github/workflows/ci.yml` and replace the placeholder commands with the project's real ones.**
   *Plain language:* you are installing the machine that checks every change. Success looks like a green run on your own PR, with named jobs you recognise.
   *Check:* `gh workflow list` shows the workflow; a test PR produces one run with the expected job names.

2. **Pin every third-party action to a full SHA.** Resolve the tag yourself rather than trusting a comment:
   *Plain language:* this freezes the exact code that runs in your pipeline; "v4" can change under you, a SHA cannot.
   *Check:* `gh api repos/actions/checkout/git/ref/tags/v4 --jq .object.sha` returns a 40-character SHA that matches the `uses:` line.

3. **Add the fast path and the full path as separate jobs.** The fast job (lint + unit) runs on every push; the full job (build + security + provenance) runs on PRs to `main`. Path filters may skip *optional* jobs only — never a required one.
   *Check:* open a docs-only PR and confirm the required job still reports (it may finish fast, it may not be skipped silently).

4. **Add the provenance job.** It runs `governance-pack/scripts/provenance_gate.py` against the PR: the run record describes a commit inside this change, the prompt file exists at the claimed hash, the capability snapshot has a credential scope, and (class 2/3) the record's `pr_number` matches.
   *Plain language:* this is the check that makes the honesty rules mechanical instead of aspirational. Success is a red run when you deliberately break one field.
   *Check:* break a prompt hash on purpose → the job fails → restore → the job passes.

5. **Add the orchestration job (free-tier friendly).** Validate `docs/blackboard/deltas/*.yaml` against the schema, detect duplicate lease dedupe keys, and reject a delta with no `verification_command`.
   *Check:* a delta without `verification_result` turns the job red.

6. **Land every rule with a test that failed first.** A new check, validator rule, or gate change is code: write the negative control, run it, watch it fail for the reason you expect, then write the rule and watch it pass. A rule with no failing-test prologue is a suggestion, and the pack's own `--expect-fail` self-test is the pattern. The pack enforces the floor: every module in `scripts/` must be imported by the test suite, so an untested validator cannot ship.
   *Plain language:* you are proving the check can reject something before you trust it to accept everything.
   *Check:* `python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py'` fails before the rule and passes after it; the diff shows the test landing in the same change as the rule.

7. **Publish evidence as an artifact and a summary.** Write the check results into the job summary (`$GITHUB_STEP_SUMMARY`) and upload a small JSON of commands + exit codes. Do not rely on logs alone; they expire and are prunable.
   *Check:* the run summary contains the command list; the artifact downloads and contains the same list.

8. **Measure the runtime and set the budget.** If the full path exceeds the budget, split by necessity: cache dependencies, parallelise independent jobs, move slow security scans to a nightly run, and keep one blocking fast path.
   *Check:* `gh run list --workflow ci.yml --json displayTitle,conclusion,startedAt,updatedAt` shows a median under the budget.

9. **Make required check names stable.** Rename a job and every open PR loses its green light. If a rename is unavoidable, update the ruleset in the same PR and record it as class 3.
   *Check:* ruleset required-check names match `gh workflow view ci.yml --json jobs`.

## 5. GitHub mechanics

Canonical job sequence and what each step proves:

| Step | Command shape | Proves |
|---|---|---|
| checkout | `actions/checkout@<sha>` with `fetch-depth: 0` | the exact commit under test |
| locked install | `npm ci` / `pip install -r requirements.txt --require-hashes` / `uv sync --frozen` | dependencies match the lockfile |
| config validate | `python -m json.tool`, schema validators | config files are parseable |
| format/lint/type | project tools, `--check` mode only | style and type contracts |
| unit tests | `pytest -q` / project equivalent | deterministic behaviour (level 3 evidence) |
| build | `npm run build` / `python -m build` | the artifact can be produced from source |
| security | `gitleaks detect`, `osv-scanner scan source -r .` | no secrets, no known vulnerable dependency |
| provenance | `python3 governance-pack/scripts/provenance_gate.py …` | Q1–Q6 resolve for this class |
| orchestration | schema + lease + delta checks | the collaboration state is valid |
| publish | `$GITHUB_STEP_SUMMARY`, upload small JSON artifact | evidence survives the run |

Workflow hardening rules:

- top-level `permissions: contents: read`; add write scopes only to the single job that needs them, with a comment saying why;
- never interpolate event data directly in `run:` — pass it through `env:` and quote it (`"$PR_TITLE"`);
- never pipe a download to a shell; download to `"$RUNNER_TEMP"`, verify a published checksum, then execute;
- cap matrix size (for example 2 operating systems × 1 language version on a private Free repository) because included compute usage is a hard monthly budget;
- add `concurrency: {group: ci-${{ github.ref }}, cancel-in-progress: true}` so a push cancels the previous run instead of queueing paid work.

## 6. Verification

*Plain language:* the first command proves your workflow is pinned and read-only; the second proves the provenance check can actually fail.

```bash
python3 governance-pack/scripts/validate_pack.py --root governance-pack
python3 governance-pack/scripts/provenance_gate.py --root . --pr 0 --commit-sha deadbeef --expect-fail
```

Minimum evidence level: **3**. First failed condition: a required job that is skipped by a path filter, an unpinned `uses:`, or a provenance job that passes with a deliberately broken record.

Named human who accepts residual risk: the **Owner**.

## 7. Free-tier and sandbox fallback

- **Free, public repository:** standard runners are free and unmetered; run the full path on every PR.
- **Free, private repository:** usage draws on the $12/month included compute. Keep the fast path blocking, move heavy scans to a weekly schedule, cap the matrix, and cancel superseded runs.
- **No Actions available at all:** the human runs the same command list locally and pastes the output into the PR Evidence block. The claim is level 2, and the PR must say so.
- **No network in the agent sandbox:** the agent writes the workflow and the human pushes it; the agent reads results only if the human pastes them.
- **Actions logs unavailable or expired:** the committed evidence artifact and the run record are the record; logs are supporting evidence only.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Ritual CI | everyone merges with a red X ignored | delete any check nobody blocks on; keep the list short and required |
| Unpinned action | `uses: some/action@v3` | validator + review reject non-SHA `uses:` |
| Permission creep | `permissions: write-all` appears | workflow-level read-only default; a write scope needs a comment and a review (class 3) |
| Skipped required job | path filter hides the blocking job | required checks are never path-filtered; verified in the ruleset |
| Slow gate | 40-minute runs, people merge without waiting | runtime budget; split and measure |
| Silent scan failure | a step ends in a failure-swallowing fallback, or carries `continue-on-error` | banned on blocking steps; `validate_pack.py` scans the shipped workflow template (and, when installed, `.github/workflows/`) for both patterns and for unpinned actions |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | verified | provenance job checks the run record's requester fields are non-empty |
| Q2 Agent action log | verified | provenance job requires `action_log` with at least one command |
| Q3 Model and prompt version | **yes** | prompt hash verification against `prompts/` |
| Q4 Merge approval | no (skill 07) | — |
| Q5 Release provenance | partly | evidence artifact per run |
| Q6 Capability snapshot | verified | provenance job requires `credential_scope` in the snapshot |

## 8b. Memory and orchestration contributions

Reads: deltas, leases, run records. Writes: per-run evidence artifacts and the job summary (session-only, expiry = artifact retention). Durable writes happen only through the committed run record, never through CI logs.

## 9. Handoff

Hand to skill 07: named, stable, green checks. Protection is what turns those checks into a merge gate.
