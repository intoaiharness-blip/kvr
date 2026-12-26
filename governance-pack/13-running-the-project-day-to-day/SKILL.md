---
name: 13-running-the-project-day-to-day
description: "Daily rhythm: baseline, evidence, first failed gate, next authorised action — a status that cannot drift."
license: MIT
version: "1.7.1"
triggers:
  - daily start of work
  - weekly review
  - writing a status update
  - a report that does not match the repository
  - a bug, flaky check, or regression to diagnose
inputs:
  - the repository at its current commit
  - open issues, PRs, and the last merged change
outputs:
  - a daily note with five fixed sections
  - a weekly review with decisions, not observations
requires:
  - 07-branch-protection-merge-gate
  - 16-evidence-retention-and-attribution
free_tier: full
min_evidence_level: 2
---

# Running the Project Day to Day

## 1. Purpose

This skill makes one thing true: **the project's status is read from the repository, not remembered.** It defines a short daily loop and a longer weekly loop, both anchored to the same five sections, so that "how is it going?" has an answer with evidence attached and the next action is always authorised by someone.

## 2. When to use

Use it at the start of every working session and once a week. Use the two-minute test whenever you are about to report status to someone else. When the day's work is a defect rather than a plan, this is also the debugging home: procedure step 6 (reproduce, minimise, hypothesise, fix and pin) is the systematic-debugging loop every other skill points to, and the daily note is where its evidence is recorded before any fix is proposed.

**Do not use this skill to** produce a dashboard (skill 14), or to plan a release (skill 16).

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| D1 | What are the five status sections? | baseline · completed · verification evidence · blockers/risks · next authorised work | Owner | daily note uses exactly these headings |
| D2 | Where does the daily note live? | `docs/status/<yyyy-mm-dd>.md`, committed | Owner | file exists per working day |
| D3 | What ends a day? | one merged or explicitly blocked change, or a written reason | Owner | daily note's last line |
| D4 | What does the weekly review decide? | scope, next feature, debt to pay, whether a metric changed a decision | Owner | weekly entry contains at least one decision |
| D5 | What is the escalation rule? | three rounds without new evidence → stop and ask the Owner | Owner | note records the bounce count |

## 4. Procedure

1. **Read the baseline from git, not from memory.**
   *Plain language:* the first act of the day is looking at what actually exists. Success is a commit SHA you can quote.
   *Check:* `git log --oneline -3` and `git status --short`; paste the SHA into the note's Baseline line.

2. **Write the five sections.**
   - *Baseline:* trunk SHA, last release tag, current failing check (if any).
   - *Completed:* what merged since the last note, each with its PR number.
   - *Verification evidence:* the commands that passed, with exit codes.
   - *Blockers/risks:* what is stuck, who owns unblocking it, and the class of risk.
   - *Next authorised work:* the one next action, and who authorised it.
   *Check:* all five headings present; no section says "in progress" without a next action.

3. **Run the two-minute provenance test on the most recent merge.** Answer Q1–Q6 from files only, without opening a chat thread or a vendor console.
   *Plain language:* if you cannot answer who asked, what the agent did, which prompt and model, who approved, what shipped, and what it could reach — in two minutes — the chain is broken and fixing it is the next authorised work.
   *Check:* six answers written in the note, or a blocker entry naming the missing link.

4. **Run the delta check.** Take the most recent State Delta and resolve it to a commit and a verification command.
   *Check:* both resolve; otherwise the blackboard is decoration and the entry is recorded as a defect.

5. **Stop at the first failed gate.** Do not start new work while a gate is red; fix or explicitly park it with the Owner.
   *Check:* the note names the first failed gate (or "none").

6. **Fix the cause, not the symptom.** When a gate goes red, work the four phases in order and do not propose a fix before phase 1 is done: **reproduce** (a command that fails the same way twice), **minimise** (the smallest input or case that still fails), **hypothesise** (one cause, stated so it can be wrong), then **fix and pin** (the fix plus a test that fails without it).
   *Plain language:* a fix you cannot reproduce is a guess with good manners. The cost of guessing is a second failure with less evidence than the first.
   *Check:* the note quotes the reproducing command before the fix and the same command passing after it, and names the regression test that now covers it.

7. **Weekly: convert observation into decision.** For each section: what changed, what it means, and one decision (scope, priority, debt, or metric to stop collecting).
   *Check:* the weekly entry contains at least one decision with a date and an owner.

8. **Weekly: check the controls that drift.** Ruleset state, required checks matching workflow job names, license/secret scan results, dependency freshness, and stale branches.
   *Check:* five lines in the weekly note, each with a pass/fail and a link.

## 5. GitHub mechanics

Daily note template (committed, short):

```markdown
# 2026-12-25

## Baseline
main @ <sha> · last release v0.3.0 · failing checks: none

## Completed
- #57 health endpoint (merge <sha>)

## Verification evidence
- `pytest -q` → 34 passed (CI run <url>)
- `python3 governance-pack/scripts/provenance_gate.py --pr 57` → exit 0

## Blockers / risks
- #58 blocked on Owner decision: token scope (class 3)

## Next authorised work
- #59 docs for the health endpoint (class 1, authorised by @owner in #59)
```

Useful commands, each with what success looks like:

```bash
git log --oneline -5                     # the baseline you are reporting
gh pr list --state open --json number,title,isDraft,reviewDecision
gh run list --limit 5 --json conclusion,displayTitle
```

"Almost done" is not a status. A change is merged, or it is blocked with a named owner, or it has not started.

## 6. Verification

*Plain language:* this proves yesterday's and today's notes exist and that the baseline lines match real commits.

```bash
ls docs/status | tail -3
python3 governance-pack/scripts/validate_pack.py --root governance-pack
```

Minimum evidence level: **2**. First failed condition: a status claim with no command or SHA behind it, or a two-minute test that requires private context.

Named human who accepts residual risk: the **Owner**.

## 7. Free-tier and sandbox fallback

- **No CI minutes left for the month:** the daily note carries local command output; the level is 2 and is labelled.
- **Chat-only agent:** it drafts the note from pasted `git log` and PR titles; the human corrects and commits. The note is never committed unread.
- **No GitHub access:** `git log` and the local files carry everything; the provenance test still works because the records are committed.
- **Interrupted day:** write the note anyway with `Interrupted: <reason>`; an honest gap is better than a fabricated status.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Status drift | the note says "done", the repo says otherwise | baseline line must contain a SHA; the note is committed before it is sent |
| Permanent "in progress" | the same item appears for two weeks | next-authorised-work line must name an owner and a date |
| Provenance rot | the two-minute test fails | it is run daily on the last merge; a failure becomes the next authorised work |
| Blackboard decoration | deltas no longer resolve | daily delta check; two failures in a row removes the board or fixes the process |
| Review debt | PRs pile up unreviewed | WIP limit of two awaiting review |
| Meeting replaces artifact | decisions happen in calls and vanish | a decision without a committed note is recorded as "undecided" |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | verified | daily two-minute test |
| Q2 Agent action log | verified | daily two-minute test |
| Q3 Model and prompt version | verified | daily two-minute test |
| Q4 Merge approval | verified | daily two-minute test |
| Q5 Release provenance | verified (near release) | weekly control check |
| Q6 Capability snapshot | verified | daily two-minute test |

## 8b. Memory and orchestration contributions

Reads: everything. Writes: the daily note and weekly decision (durable, scope `project`, evidence = the commands quoted, expiry = none). Writes one session-scoped memory entry per day at most, summarising the note — never a fact that is not in the note.

## 9. Handoff

Hand to skill 14: a daily and weekly stream of honest notes, which is the only raw material a metric can be computed from without inventing anything.
