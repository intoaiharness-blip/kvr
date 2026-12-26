---
name: 03-issues-agents-can-solve
description: "Issues agents can solve: bounded scope, binary acceptance criteria, a verification command, and the requester anchor (Q1)."
license: MIT
version: "1.7.1"
triggers:
  - a new request arrives
  - an agent asked a clarifying question that the issue should have answered
  - an agent changed files outside the task
inputs:
  - the requester's own words
  - SCOPE.md and the current baseline
outputs:
  - a filled issue form with a risk class and a requester reference
  - a verification command the requester can recognise
requires:
  - 00-governance-kernel
  - 02-repository-setup-for-agents
free_tier: full
min_evidence_level: 1
---

# Issues an Agent Can Solve

## 1. Purpose

This skill makes one thing true: **the task is bounded before anyone writes code, and the person who asked is recorded in a way that joins to the commit.** A good issue removes the two failure modes that waste the most quota: an agent guessing the outcome, and an agent wandering outside the task. It also creates Q1, the first link in the provenance chain.

## 2. When to use

Use it for every request that will change a tracked file, including small ones (a one-line issue is fine for a typo, not a blank one). Use it when an agent's clarifying question reveals a missing field.

**Do not use this skill to** plan multi-week work (that is a milestone plus several issues), or to record a decision (that is an ADR).

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| I0 | Is there a defined problem yet, or only an idea? | if only an idea, run the discovery step (procedure step 1) before any file boundary is drawn; an unstated outcome means the issue is not ready, however urgent it feels | Requester | `discovery:` lines in the issue body answer problem, beneficiary, and outcome, or link the note that does |
| I1 | Who is the requester of record? | the GitHub handle of the human who asked, plus a reference (issue number, message, or meeting date) | Requester | issue field `requester` and `request_reference` filled |
| I2 | What is "done"? | 1–5 binary acceptance criteria, each with an observable result | Requester | issue body has `AC-1..AC-n` |
| I3 | What is out of scope? | at least one explicit non-goal | Requester | issue field `non_goals` non-empty |
| I4 | Which files may change? | a declared file or folder boundary | Implementer proposes, Requester confirms | issue field `files_in_scope` |
| I5 | How will we know? | one command a non-author can run | Requester + verifier | issue field `verification` |
| I6 | How risky is it? | classify with `references/risk-classes.md`; when unsure, one class higher | Owner | issue field `risk_class` |

## 4. Procedure

1. **Discover before you bound (only when the request is still an idea).** Ask, and write the answers in one `discovery:` block: what problem is being solved, who benefits, what observable outcome would prove it solved, and what was considered and rejected. If the outcome cannot be stated observably, stop here — record the open question in the issue and do not draw a file boundary or assign a class yet. A one-line fix with an obvious outcome skips this step; nothing is gained by interviewing a typo.
   *Plain language:* you are making sure there is a problem worth solving before deciding how to solve it. Success is three short answers the requester confirms.
   *Check:* the `discovery:` block exists whenever the original request named no outcome, and each later acceptance criterion traces to it.

2. **Capture the request in the requester's own words, then paraphrase it back in one sentence.** If the two disagree, ask before building.
   *Plain language:* you are making sure the request is understood before any work starts. Success is one sentence the requester says is correct.
   *Check:* the issue body has both `verbatim:` and `restated:` lines.

3. **Write acceptance criteria as observables, not intentions.** Format: `Given <state>, when <action>, then <observable result>`. No "improve", "clean up", "make it better". If the change ships a user interface, at least one criterion states the accessibility observable (for example keyboard operation, visible focus, or text alternative) in the same binary form — never as a separate vague wish.
   *Check:* each criterion contains "then" and can be answered yes/no by someone who did not write it.

4. **Write at least one non-goal.** Most scope creep is a plausible neighbour of the request, not a wild idea.
   *Check:* `non_goals` has at least one entry that names a thing an agent might otherwise do.

5. **Declare the file boundary.** List the folders an agent may touch. Everything else is read-only for this task.
   *Plain language:* you are drawing a fence. Success is a list short enough that a reviewer can check the diff against it in under a minute.
   *Check:* the diff's changed-file list is a subset of `files_in_scope`; if not, the PR must record a SCOPE-CHANGE.

6. **Name the verification command.** It must be runnable by a non-author: a test path, a schema validator, a script, or a documented manual procedure with expected output.
   *Check:* a second person (or a fresh agent session) runs it and gets the same result.

7. **Record the requester anchor for Q1.** Two fields: `requester` (GitHub handle) and `request_reference` (issue number, chat timestamp, or email subject). The run record copies both verbatim.
   *Plain language:* you are noting who asked and where the ask is written down, so the change can be traced back later.
   *Check:* both fields non-empty; the run record's values match the issue's values exactly.

8. **Assign the risk class and stop if the issue is too large for one pass.** Too large means: more than one risk class, more than ~400 changed lines, or acceptance criteria that cannot all be verified by one command.
   *Check:* split into linked issues, each with its own boundary and verification.

## 5. GitHub mechanics

`.github/ISSUE_TEMPLATE/task.yml` (issue form) fields — all required unless marked:

| Field | Type | Why |
|---|---|---|
| `requester` | input | Q1 anchor |
| `request_reference` | input | Q1 anchor |
| `verbatim_request` | textarea | prevents paraphrase drift |
| `outcome` | textarea | one paragraph, plain language |
| `acceptance_criteria` | textarea | `AC-1..n`, binary |
| `non_goals` | textarea | scope fence |
| `files_in_scope` | input | diff fence |
| `verification` | input | the proof command |
| `evidence_required` | dropdown | level 1–4 (see kernel §5.5) |
| `risk_class` | dropdown | 1 / 2 / 3 |
| `prompt_version` | input | links to `prompts/` (Q3) |
| `links` | input (optional) | ADR, design note, screenshot |

Labels: exactly three axes, no more — `type:` (feature, bug, docs, chore), `risk:` (1, 2, 3), `state:` (ready, in-progress, blocked). A taxonomy nobody maintains is worse than none.

## 6. Verification

*Plain language:* this command lists every open issue missing one of the mandatory fields; an empty list means every task is answerable.

```bash
gh issue list --state open --json number,title,body --jq '.[] | select((.body|test("requester|risk_class|acceptance"))|not) | .number'
```

Minimum evidence level: **1**. First failed condition: an issue without a requester anchor or without a verification command — stop before G3.

Named human who accepts residual risk: the **Requester**, for the definition; the **Owner**, for the risk class.

## 7. Free-tier and sandbox fallback

- **Free, private repository:** issue forms work the same; the requester anchor is still a GitHub handle, which keeps Q1 joinable even when nobody else can read the repo.
- **Chat-only agent:** it cannot open an issue. It must emit the completed issue body as a fenced block; the human pastes it into the issue before any code is written. Untracked chat tasks are not issues.
- **No GitHub Issues available:** use `docs/tasks/TASK-<id>.md` with the same fields and link it from the PR. The join key stays the commit SHA.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Vague acceptance | three review rounds arguing about "done" | every criterion must contain "then"; review rejects intentions |
| Boundary drift | diff touches files outside the issue | PR template requires the changed-file list; review compares to `files_in_scope` |
| Anonymous work | nobody can say who asked for the change | `requester` + `request_reference` are required form fields |
| Epic disguised as a task | an agent runs out of budget mid-change | size check in step 8; split before starting |
| Stale taxonomy | labels diverge from reality | three axes only; quarterly prune |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | **yes** | issue fields `requester`, `request_reference`; copied into `docs/agent-runs/RUN-*.md` |
| Q2 Agent action log | no (skill 08) | — |
| Q3 Model and prompt version | yes (link only) | issue field `prompt_version` → `prompts/PROMPT_INDEX.md` |
| Q4 Merge approval | no (skill 05/07) | — |
| Q5 Release provenance | no (skill 16) | — |
| Q6 Capability snapshot | no (skill 08) | — |

## 8b. Memory and orchestration contributions

Reads: `SCOPE.md` and the current baseline. Writes: nothing durable to memory. The issue is the durable record; a task-lease (skill 17) may be created from the issue but the lease is never the authority for scope. Scope changes are new issue edits plus a State Delta, never silent.

## 9. Handoff

Hand to skill 04: a bounded issue with a requester, a class, a fence, and a proof command. The branch that follows must be short-lived and must name this issue.
