---
name: 04-branches-and-integration
description: "Branches: short-lived, one issue each, leased owners, serialized merges, and a long-lived branch named as a defect."
license: MIT
version: "1.7.1"
triggers:
  - starting work on an issue
  - integration conflicts or repeated rebases
  - two agents or two people on the same task
  - merge strategy review
inputs:
  - the bounded issue from skill 03
  - the repository's merge settings
outputs:
  - a named feature branch linked to the issue and to a task lease
  - a merged commit SHA on trunk
requires:
  - 03-issues-agents-can-solve
free_tier: full
min_evidence_level: 3
---

# Branches and Integration

## 1. Purpose

This skill makes one thing true: **trunk is always releasable, and every change lands as one small, attributable commit.** Short-lived branches make review cheap, make the provenance join unambiguous (one change → one PR → one merge commit SHA), and make rollback a single revert. A long-lived branch is not a productivity strategy; it is a divergence debt that hides integration risk until it is expensive.

## 2. When to use

Use it for every change. Use its conflict rules when integration starts to hurt.

**Do not use this skill to** plan releases (skill 16), or to set protection rules (skill 07). Do not create a branch "to keep work safe" — the branch is safe; trunk is what needs protecting.

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| B1 | What is the trunk? | `main`, always releasable | Owner | repository default branch = `main` |
| B2 | How is a branch named? | `task/<issue-number>-<short-slug>` | implementer | branch name matches the issue it closes |
| B3 | What is the maximum branch lifetime? | 2 working days, or 400 changed lines, whichever comes first | Owner | PR opened as draft on day 1; a stale branch is a review finding |
| B4 | Who may own a branch? | exactly one human or one agent, recorded in a task lease | Owner | `docs/blackboard/leases/LEASE-<task>.yaml` |
| B5 | How do changes land? | merge commits by default; squash only if you accept that the provenance chain closes at the pull request instead of on `main` (see skill 16 and the reasoning in step 5) | Owner | repository merge settings, recorded in `GOVERNANCE.md` |
| B6 | What if a merge queue is unavailable? | serialized merge: one PR merged at a time by the Owner, in a stated order | Owner | merge order recorded in the PR or the daily note |

## 4. Procedure

1. **Create the branch from the current trunk, named for the issue.** 
   *Plain language:* you are starting a short, clearly labelled line of work from the current baseline. Success looks like a branch whose name contains the issue number.
   *Check:* `git switch -c task/42-add-health-endpoint && git log --oneline -1` shows trunk's tip as the parent.

2. **Claim a task lease before the first edit.** Copy `templates/task-lease.yaml` to `docs/blackboard/leases/LEASE-<task-id>.yaml`, fill `owner`, `agent`, `started_at`, `expires_at`, `dedupe_key`.
   *Plain language:* you are putting your name on the task so a parallel agent does not duplicate it. Success is one lease file that no other active lease shares a dedupe key with.
   *Check:* `grep -r "dedupe_key" docs/blackboard/leases/ | sort | uniq -d` returns nothing.

3. **Push the branch on day one and open a draft PR.** A draft PR makes the work visible, runs the cheap CI checks, and gives reviewers an early look. It also makes the run record's `pr_number` field fillable early.
   *Check:* `gh pr list --head task/42-add-health-endpoint --json isDraft` returns `true`.

4. **Rebase onto trunk at least once per day, not at the end.** Small rebases are cheap; a week of drift is not.
   *Plain language:* you are keeping your work on top of the latest shared state so surprises arrive early and small.
   *Check:* `git log --oneline main..HEAD` shows only your commits; `git merge-base --is-ancestor main HEAD` exits 0.

5. **Merge only when the gate passes.** Use a **merge commit** if your records are joined by commit ancestry: squash and rebase discard or rewrite the commits a run record cites, so the provenance gate would fail on `main` exactly where an auditor looks. Delete the head branch, and record the resulting SHA. If the PR contains more than one logical change, split it before merging (skill 05).
   *Check:* `git log --oneline -1 main` shows a commit whose message references the issue; `gh pr view --json mergeCommit` shows the same SHA; if you join by ancestry, `git merge-base --is-ancestor <record commit_sha> main` exits 0.

6. **Release the lease in the same commit path as the merge.** Either mark `released_at` and `reason: completed`, or, if abandoning, `reason: verified-failure` with the failing check.
   *Check:* no lease file older than 24 hours remains without a `released_at` or an `expires_at` in the future.

7. **Record the integration order when there is no merge queue.** If two PRs are ready, the Owner merges one, the other rebases and re-runs CI, then merges. Never merge a second PR whose CI ran against a stale trunk.
   *Check:* the second PR's checks list a run whose `head_sha` equals the current trunk tip.

## 5. GitHub mechanics

- **Merge settings:** allow merge commits if run records are joined by commit ancestry; disable rebase merges either way (they rewrite every cited SHA). Squash is safe only when the chain is allowed to close at the pull request. Enable auto-delete of head branches — except where the head branch is an agent session's workspace that must survive the merge for the session to finish; then keep it, record the exception in `GOVERNANCE.md` with a deletion owner and date, and delete it by hand when the session ends. An unrecorded exception is drift; a recorded one is a decision. Rationale: an attribution rule that stops resolving on `main` is worse than a busier history.
- **Merge queue:** availability depends on plan and repository type — verify in *Settings → General → Pull Requests* before relying on it. If present, require it on `main`; it re-tests each PR against post-merge trunk automatically. If absent, use the serialized rule in step 7 and record it in `GOVERNANCE.md`.
- **Branch naming convention:** `task/<issue>-<slug>` for work, `fix/<issue>-<slug>` for defects, `hotfix/<incident>` only during containment. Never `main2`, `backup`, `tmp`, or a person's name.
- **Stale branch triage:** anything with no commits for 3 working days is either closed or split into smaller issues. The record of the decision goes in the PR, not in a chat.
- **Do not use long-lived `develop`/`release` branches on a zero-budget single-owner project.** They double the CI cost, double the merge work, and hide the only thing that matters: whether trunk is releasable.

## 6. Verification

*Plain language:* these commands prove your branch is aligned with trunk and that no two agents hold the same task.

```bash
git merge-base --is-ancestor main HEAD && echo "PASS: branch is on top of trunk"
grep -rh "dedupe_key:" docs/blackboard/leases/ | sort | uniq -d
gh pr view --json mergeCommit,state,isDraft
```

Minimum evidence level: **3** (CI green on the exact head SHA). First failed condition: the branch is behind trunk at merge time, or two active leases share a dedupe key.

Named human who accepts residual risk: the **Owner**.

## 7. Free-tier and sandbox fallback

- **Free, private repository:** no required status checks, so the merge decision is manual. Use the sign-off record in `templates/ruleset-snapshot.md` and paste the CI run URL into it.
- **No merge queue:** serialized merging. Cost: throughput. Benefit: every merge was tested against the trunk it landed on.
- **Disposable cloud sandbox that locks pushes after a PR merges:** do not merge from inside that sandbox; open the PR, finish all edits, then merge from the durable environment.
- **Agent with no git access:** the human creates the branch and applies the patch; the run record notes `git_applied_by: human`. The lease, the run record, and the merge SHA still form the chain.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Zombie branch | a branch older than a week keeps conflicting | 3-day stale triage; branch lifetime budget in `GOVERNANCE.md` |
| Duplicate work | two agents produce conflicting patches for one task | lease file per task with a unique dedupe key; CI check for duplicate keys |
| Merge-train failure | trunk breaks after a "green" merge | require the check run whose `head_sha` equals trunk tip; rebase before merge |
| Attribution lost at merge | records resolve in the PR but not on `main` | merge commits when the join is by ancestry; the post-merge CI run is the proof |
| Attribution loss | one PR contains five unrelated changes, one SHA | one logical change per PR (skill 05) |
| Force-push over review | reviewer comments vanish after a force-push | allow force-push only to your own un-reviewed branch; required reviews reset on force-push |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | no (skill 03) | — |
| Q2 Agent action log | partly | lease file plus the delta written at completion |
| Q3 Model and prompt version | no (skill 08/16) | — |
| Q4 Merge approval | yes | the merge commit SHA and the PR that produced it |
| Q5 Release provenance | partly | trunk tip SHA becomes the release manifest's `commit_sha` |
| Q6 Capability snapshot | no (skill 08) | — |

## 8b. Memory and orchestration contributions

Writes: task leases (`docs/blackboard/leases/`, scope `project`, expiry = `expires_at`, trust `verified-by-merge` only after the merge). Reads the blackboard before claiming work. Durable because leases prevent duplicate spend; a released lease is never deleted, only annotated, so the history of who did what survives.

## 9. Handoff

Hand to skill 05: a short branch, a draft PR, a lease, and a clean rebase. The next skill turns that PR into the evidence container the merge gate reads.
