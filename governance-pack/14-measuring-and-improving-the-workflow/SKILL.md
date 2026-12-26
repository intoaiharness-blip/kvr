---
name: 14-measuring-and-improving-the-workflow
description: "Workflow metrics: lead time, change fail rate, recovery time, provenance completeness, and an anti-vanity rule."
license: MIT
version: "1.7.1"
triggers:
  - monthly or quarterly review
  - a metric is being quoted in a decision
  - the workflow feels slow but nobody can say where
inputs:
  - merged PR and issue timestamps
  - run records, deltas, leases, release manifests
outputs:
  - five delivery metrics and three orchestration metrics, sampled from records
  - one decision per metric that is kept
requires:
  - 13-running-the-project-day-to-day
  - 16-evidence-retention-and-attribution
free_tier: full
min_evidence_level: 2
---

# Measuring and Improving the Workflow

## 1. Purpose

This skill makes one thing true: **the project can say where its time goes, using data it already has, without buying a dashboard.** Five delivery metrics and three orchestration metrics are enough for a small project. The point is not the number; it is the decision the number changes.

## 2. When to use

Use it monthly once there are at least ten merged changes, and whenever someone proposes a process change "because it feels slow".

**Do not use this skill to** build a metrics platform, or to compare against another project's numbers — baselines differ, and the comparison is almost always wrong.

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| T1 | Which metrics are kept? | lead time, change fail rate, failed-change recovery time, provenance completeness, orchestration waste | Owner | `docs/evidence/metrics/<yyyy-mm>.md` lists exactly these |
| T2 | How often? | monthly, with a 10-change minimum sample | Owner | the file states the sample size |
| T3 | What makes a metric admissible? | it changed at least one decision, recorded in the same file | Owner | each metric has a "decision" row or is deleted |
| T4 | Where do product outcomes live? | separately, in the weekly review — never mixed into delivery metrics | Owner | separate section, separate question |
| T5 | What is never measured about people? | individual throughput, lines of code, prompts per day | Owner | written in `GOVERNANCE.md` |

## 4. Procedure

1. **Collect from records you already have.** PR open/merge timestamps, issue creation, release manifests, run records, deltas, leases. No new tooling.
   *Plain language:* every number comes from something already written down, so nothing has to be trusted on faith.
   *Check:* each metric row links to the file or query that produced it.

2. **Compute the five delivery metrics.**

   | Metric | Definition | Source |
   |---|---|---|
   | Change lead time | median hours from issue `ready` label to merge commit | issue + PR timestamps |
   | Change fail rate | share of merges that needed a fix or revert within 14 days | `git log` + linked fix PRs |
   | Recovery time | median hours from failure detection to green trunk | daily notes + CI runs |
   | Provenance completeness | share of merged changes whose Q1–Q6 resolve for their class | `provenance_gate.py` over the month's merges |
   | Rework rate | share of merges whose follow-up PR fixes the same file within 7 days | PR file lists |

3. **Compute the three orchestration metrics.**
   - *Duplicate-work incidents:* lease conflicts detected, or two PRs for one issue.
   - *Budget overruns:* runs that exceeded their declared tool-call or wall-clock budget.
   - *Cache reuse:* reported hit ratio where the backend exposes it, otherwise the count of runs marked `unverified` (the honest denominator).

   *Check:* no orchestration metric is reported as a percentage when the backend could not measure it.

4. **Sample, do not scrape.** Ten changes per metric per month is enough for a direction; a full census is waste on a small project.
   *Check:* the sample size is stated next to each number.

5. **Write one decision per metric.** "Lead time 6 days, driven by review waiting; decision: WIP limit of two PRs awaiting review." If there is no decision, delete the metric that month.
   *Check:* the file has a decisions table with a date, an action, and an owner per row.

6. **Keep product outcomes separate.** Delivery metrics say how fast; product metrics say whether it matters. Never optimise deployment frequency while the product solves no user problem.
   *Check:* the file's last section is product-facing and answers "did a user get value?"

7. **Record the sample and its bias.** A month with two changes is not evidence of a trend; say so.
   *Check:* `n=` appears next to every metric.

## 5. GitHub mechanics

- **Timestamps:** `gh pr list --state merged --json number,createdAt,mergedAt,author`; issue `ready` label time via the timeline API.
- **Runs:** `gh run list --limit 100 --json conclusion,createdAt,updatedAt,displayTitle`.
- **Releases:** `docs/releases/v<semver>.md` gives the ship dates without any external service.
- **Provenance completeness:** run `governance-pack/scripts/provenance_gate.py` over each merged SHA in the sample; the pass rate is the metric.
- Store the monthly file at `docs/evidence/metrics/<yyyy-mm>.md` so the history is diffable and survives vendor changes.

## 6. Verification

*Plain language:* these commands produce the raw data; the monthly file must show the sample size and the decision.

```bash
gh pr list --state merged --limit 50 --json number,createdAt,mergedAt
gh run list --limit 50 --json conclusion,createdAt,updatedAt
python3 governance-pack/scripts/provenance_gate.py --root . --commit-sha <sample-sha>
```

Minimum evidence level: **2**. First failed condition: a metric quoted in a decision with no source file, or a metric kept for three months without changing anything.

Named human who accepts residual risk: the **Owner**.

## 7. Free-tier and sandbox fallback

- **No API access:** `git log --merges --format='%H %cI'` gives merge times offline; issues can be counted by hand once a month.
- **No historical data:** start today. A first honest month beats an invented trend line.
- **Log retention shorter than the period:** the committed notes and run records are the history; never rely on the Actions log as the archive.
- **Very small project:** lead time and provenance completeness alone are enough until there are ten changes a month.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Vanity metric | a number that has never changed a decision | delete after one month without a decision row |
| Gaming | splitting PRs to improve "lead time" while quality drops | pair every speed metric with fail rate and rework |
| Denominator inflation | counting drafts and closed PRs as work | count merges only, and state `n` |
| Survivorship | only successful changes measured | include reverts and fix-forward PRs in the sample |
| Measurement theatre | elaborate dashboards nobody reads | one markdown file per month, in the repository |
| People metrics | per-author throughput appears | banned in `GOVERNANCE.md`; review rejects such a proposal |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | no (measured) | provenance completeness metric |
| Q2 Agent action log | no (measured) | duplicate-work and budget metrics |
| Q3 Model and prompt version | no (measured) | prompt-hash failures counted |
| Q4 Merge approval | no (measured) | review-wait time in lead time |
| Q5 Release provenance | no (measured) | release manifest coverage as a completeness sub-metric |
| Q6 Capability snapshot | no (measured) | snapshot-missing counts |

## 8b. Memory and orchestration contributions

Reads: run records, deltas, leases, manifests. Writes: one durable monthly metrics file (scope `project`, expiry none, evidence = the queries and sample SHAs it cites). Never writes a metric that cannot be recomputed from committed files.

## 9. Handoff

Hand to skill 15: the places where the workflow is slow or blind, so the adaptation decision (plan, visibility, sandbox) is made with evidence rather than preference.
