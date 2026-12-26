---
name: 09-github-agentic-workflows
description: "Agentic workflows: scoped tools, safe outputs, cost caps, a human owner, a stop condition, and a run record each."
license: MIT
version: "1.7.1"
triggers:
  - automating triage, labelling, docs upkeep, or dependency updates with an agent
  - an agent-triggered workflow can open PRs or comment
  - evaluating whether agentic automation is allowed at all
inputs:
  - the repository layout and CI from skills 02/06
  - a named human owner for the automation
outputs:
  - a workflow with scoped permissions, safe outputs, and a stop condition
  - a run record per run that changes anything
requires:
  - 06-github-actions-quality-gate
  - 08-ai-coding-agents-in-the-loop
free_tier: partial
min_evidence_level: 3
---

# GitHub Agentic Workflows

## 1. Purpose

This skill makes one thing true: **automation that can act also leaves a record and has a brake.** Agentic workflows — natural-language or scripted workflows executed by GitHub Actions with a scoped tool set and constrained outputs — are excellent at repetitive judgement-light work and dangerous at authorisation. This skill draws the line: what may be automated, what may never be, and what evidence every automated action must leave.

## 2. When to use

Use it before enabling any workflow that (a) is driven by a model, or (b) can write to issues, PRs, or branches. Use it when an existing automation has no owner or no cost cap.

**Do not use this skill for** release authorisation, security-risk acceptance, production data changes, or credential handling — those are human decisions and stay human.

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| W1 | Who owns this automation? | one named human, written in the workflow file header | Owner | `# owner: @handle` in the workflow file |
| W2 | What may it write? | comments, labels, and draft PRs only, through declared safe outputs | Owner | `permissions:` + explicit `safe-outputs` allowlist |
| W3 | What is the cost cap? | max runs per day, max tokens/steps, timeout | Owner | `concurrency`, `timeout-minutes`, run-count check |
| W4 | What is the stop condition? | a declared condition that disables the workflow (for example 3 failed runs, or a cost ceiling) | Owner | the condition is written in the workflow header and enforced by a guard step |
| W5 | What must it leave behind? | a run record in `docs/agent-runs/` (or a PR that contains one) | Owner | record present for every action that changed the repository |

## 4. Procedure

1. **Verify the feature's current availability and syntax before building on it.** Agentic-workflow tooling is preview-stage and changes: check the official documentation for the exact frontmatter keys, the safe-output mechanism, and the current plan requirements, and record the URL and date in the workflow header.
   *Plain language:* this feature moves fast; you are checking today's manual instead of trusting a blog post. Success is a dated URL in the file.
   *Check:* the header contains `# verified: <url> (<yyyy-mm-dd>)`.

2. **Write the header first: owner, purpose, allowed outputs, stop condition.** If you cannot name the human owner, the workflow does not ship.
   *Check:* all four lines exist; the owner is a real handle.

3. **Scope the permissions to the smallest set that works.** Start from `contents: read` plus the single write scope the output requires (for example `issues: write` for labelling). No `write-all`.
   *Check:* `grep -n "permissions:" -A4 .github/workflows/<file>.yml` shows an explicit map.

4. **Declare safe outputs instead of free-form writes.** The model proposes; the workflow applies only the declared kinds (comment, label, draft PR, issue) with validated content. Nothing the model says is executed as a command.
   *Plain language:* the agent may suggest, but only a fixed, narrow set of actions can actually happen. Success is an allowlist you can read in ten seconds.
   *Check:* the allowlist appears in the workflow and matches the header's "allowed outputs".

5. **Cap cost and add the guard step.** `timeout-minutes`, a per-day run cap, and a guard that disables the job when the cap or the failure threshold is hit.
   *Check:* trigger the guard in a test branch and confirm the job stops instead of retrying forever.

6. **Make it leave a record.** For read-only automation (labelling, triage), a run summary is enough. For anything that changes a repository, the workflow must open a PR that contains a run record — or write one — with `model`, `prompt_path`, `prompt_hash`, `capability_snapshot`, `action_log`.
   *Check:* `python3 governance-pack/scripts/provenance_gate.py` passes for the PR the automation opened.

7. **Test on a fork or a throwaway branch with the smallest possible trigger.** Confirm it cannot act on `main` and cannot comment on unrelated issues.
   *Check:* the test run's log shows the intended action only.

8. **Schedule the review.** Monthly: read the last runs, check cost, confirm the owner still exists, and disable anything unused. An unowned automation is a security finding.
   *Check:* `docs/evidence/INDEX.md` has an entry per month.

## 5. GitHub mechanics

Header convention (put this at the top of the workflow file):

```yaml
# agentic-workflow: true
# owner: @<handle>
# purpose: <one sentence, e.g. triage new issues and apply type: labels>
# allowed-outputs: [comment, label]
# cost-cap: <runs/day>, <timeout-minutes>, <max steps>
# stop-condition: disable after 3 consecutive failures or when the daily cap is hit
# verified: <official docs url> (<yyyy-mm-dd>)
```

Guard step shape (language-agnostic):

```yaml
- name: guard
  env:
    RUNS_TODAY: ${{ steps.count.outputs.runs_today }}
    CAP: "20"
  run: |
    if [ "$RUNS_TODAY" -ge "$CAP" ]; then echo "cap reached; stopping"; exit 78; fi
```

Boundaries:

- **Allowed:** triage and labelling, duplicate detection, doc link checks, changelog drafting, dependency-update PRs, stale-issue hygiene, summarising an issue into a task template.
- **Not allowed:** approving or merging PRs, editing `.github/workflows/`, editing `GOVERNANCE.md`/`AGENTS.md`, creating releases, rotating secrets, accepting risk, changing branch protection, writing durable memory.
- **Never:** giving an automation a token that can push to `main`, or letting it read secrets it does not need.

## 6. Verification

*Plain language:* these commands prove the automation is scoped, owned, capped, and leaves a record.

```bash
grep -n "owner:\|stop-condition:\|verified:" .github/workflows/*.yml
grep -n "permissions:" -A4 .github/workflows/*.yml
python3 governance-pack/scripts/provenance_gate.py --root . --pr <automation-pr>
```

Minimum evidence level: **3**. First failed condition: a workflow that can write without a named owner or a stop condition.

Named human who accepts residual risk: the **Owner** named in the header.

## 7. Free-tier and sandbox fallback

- **Feature unavailable on your plan or preview-gated:** do not fake it. Use a normal Actions workflow that runs deterministic steps, or a human-driven agent session (skill 08), and record the decision in an ADR.
- **Free private repository:** every automated run consumes included compute usage. Cap runs, prefer scheduled weekly over per-event triggers, and cancel superseded runs.
- **No model access inside Actions:** keep the automation deterministic (label rules, link checks) and do the judgement work in a human-supervised session.
- **Chat-only provider:** the agent writes the workflow YAML as a fenced block; the human commits and enables it. The agent never claims it ran.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Unauthorised action | automation comments where it should not | remove the permission first, then adjust instructions; the check is the permission diff |
| Cost runaway | hundreds of runs overnight | daily run cap + concurrency cancellation + a guard step |
| Orphan automation | nobody knows who owns the bot | header requires an owner; monthly review disables unowned workflows |
| Silent failure | automation stops working and nobody notices | failure counter feeds the stop condition and the weekly review |
| Prompt injection via issue text | a comment tells the bot to merge something | safe outputs only, no free-form tool execution, issue content treated as data |
| Automation approves | a bot review counts as human approval | GitHub review rules require a human; the workflow may not request its own approval |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | partly | the issue/comment that triggered the run is recorded in the run record |
| Q2 Agent action log | **yes** | workflow summary + PR body action log |
| Q3 Model and prompt version | **yes** | workflow header pins the prompt file and its hash |
| Q4 Merge approval | no — automation may never approve | — |
| Q5 Release provenance | no (skill 16) | — |
| Q6 Capability snapshot | **yes** | the workflow's `permissions:` map plus the header's allowed outputs, captured at run time |

## 8b. Memory and orchestration contributions

Reads: the repository only. Writes: run summaries (session-only) and, for repository changes, a run record (durable, scope `project`, evidence = the PR it opened). An automation may never write durable memory directly; it proposes, and a human commits the memory change.

## 9. Handoff

Hand to skill 10: diffs produced by automation are reviewed by the same standard as human diffs — with an extra question, "what else could this token reach?"
