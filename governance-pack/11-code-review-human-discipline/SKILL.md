---
name: 11-code-review-human-discipline
description: "Human review: what a person verifies personally, how to write it, and when a second human is mandatory."
license: MIT
version: "1.7.1"
triggers:
  - a human is about to approve a merge
  - a class-3 change needs sign-off
  - the same class of defect shipped twice
inputs:
  - the review verdict from skill 10
  - the risk class and the provenance join
outputs:
  - a named human approval with the list of things personally verified
  - a ratchet rule for every escaped defect
requires:
  - 10-reviewing-ai-generated-code
free_tier: full
min_evidence_level: 4
---

# Code Review as a Human Discipline

## 1. Purpose

This skill makes one thing true: **the approval means a person looked, understood, and is willing to be named.** Review is not politeness and not a formality that unblocks a merge; it is the moment accountability attaches to a specific human. Automating everything else is fine; automating this is how projects lose the ability to say who decided.

## 2. When to use

Use it for every approval on a class-2 or class-3 change, before any release, and after any escaped defect.

**Do not use this skill to** re-review style (skill 10), or to create a second approval ritual where one suffices — a redundant signature nobody reads is worse than none.

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| H1 | What must a human personally verify? | security boundaries, data migration, user-visible behaviour, release risk | Owner | `GOVERNANCE.md` lists the four; each review names which applied |
| H2 | When is a second human required? | class 3 where a second human exists; where none exists, a **challenge review** by a fresh context, recorded in `docs/reviews/` | Owner | PR shows two distinct human approvals, a written waiver, or a challenge review naming what it attacked and what it failed to break |
| H3 | What makes an approval valid? | the reviewer ran at least one check and can state what they did not check | Owner | review body contains a command and a "not checked" line |
| H4 | What happens after an escaped defect? | the miss becomes a checklist item or an automated check | Owner | new entry in `.github/review-checklist.md` or CI |
| H5 | Who may waive a review? | nobody, for class 3; the Owner in writing for class 2 during an incident | Owner | incident record naming the waiver |
| H6 | What substitutes for a second human? | nothing equivalent. The best available is a challenge review: a separate pass, briefed to break the change rather than confirm it, recorded with its findings and its blind spots. It raises the cost of a wrong change; it does not restore a second opinion | Owner | `docs/reviews/CHALLENGE-*.md` exists for the change, and the PR body names its strongest finding |

## 4. Procedure

1. **Confirm the class and the provenance join before reading the code.** If the chain is broken, the review is not about code yet.
   *Check:* the PR shows the class and `provenance_gate.py` exits 0.

2. **Read the acceptance criteria and then the diff yourself.** No summaries. If the diff is too large to read, request a split — that is a legitimate blocking comment.
   *Plain language:* an approval you cannot personally justify is a liability, not a courtesy.
   *Check:* your review names at least one specific thing you verified in the diff.

3. **Run at least one check yourself.** The test, the build, or the exact scenario in the acceptance criteria.
   *Check:* the review quotes the command and the result signature.

4. **Walk the four accountability items and state which applied:**
   - **Security boundary:** does this change who can do what, or what data leaves the system?
   - **Data migration:** does this change stored shape or meaning, and can it be rolled back without data loss?
   - **User-visible behaviour:** did you observe the user-visible effect, not just the tests?
   - **Release risk:** if this ships and is wrong, what is the blast radius and the recovery time?
   - **Fresh evidence:** re-run at least one line of the author's evidence block yourself. A claim you did not reproduce is a claim you are trusting, and the review must say so in those words.
   *Check:* five bullets in the review, each answered or marked "not applicable because …", and one command you ran that the author did not hand you the output for.

5. **Write the review so the author knows what evidence would clear it.** "This feels risky" is not a review; "this changes the token scope; show the permission diff and the test that proves the old scope fails" is.
   *Check:* every blocking comment names the evidence that clears it.

6. **State what you did not check.** This is the sentence that makes the approval honest and the residual risk visible.
   *Check:* the review ends with `Not checked: …`.

7. **Approve, request changes, or escalate — then own it.** If you approve, you are the named human for Q4. If you are unsure, escalate to the Owner rather than approving "to keep things moving".
   *Check:* the approval comment contains your handle and the class.

## 5. GitHub mechanics

- One approval per human; `dismiss_stale_reviews_on_push` and `require_last_push_approval` prevent approval-then-edit.
- `CODEOWNERS` maps the sensitive paths (`.github/`, `GOVERNANCE.md`, `AGENTS.md`, `docs/releases/`, auth code) to the Owner so a review is requested automatically.
- Class-3 PRs need two human approvals where possible; if only one human exists, the PR must contain a written note: `single-human project: second review unavailable`, plus a longer cooling-off period (for example 24 hours between approval and merge).
- Keep the human checklist in `.github/review-checklist.md` and version it; the ratchet edits the checklist, not a memory.

## 6. Verification

*Plain language:* this proves the approval is attributable and that the reviewer's claim is documented.

```bash
gh pr view <n> --json reviews --jq '.reviews[] | {author: .author.login, state: .state}'
gh pr checks <n>
```

Minimum evidence level: **4**. First failed condition: an approval from the author's own account, or an approval whose review body has no command and no "not checked" line.

Named human who accepts residual risk: the **reviewer**, for the code; the **Owner**, for the release.

## 7. Free-tier and sandbox fallback

- **Free, private repository:** approval is not enforced. The manual gate record (`templates/ruleset-snapshot.md`) carries the reviewer's handle and the sentence "reviewed personally, checks run: …". Weaker, and labelled as such.
- **Single-human project:** self-review with the checklist, explicitly labelled `self-review`, plus a 24-hour cooling-off for class 3. Never label it "independent".
- **No ability to run code:** review the evidence rather than the behaviour, say so, and downgrade the claim to level 3.
- **Borrowed reviewer on a different model/tool:** acceptable as an advisory second opinion; the human signature is still required.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Rubber stamp | approvals under a minute after the PR opens | review body must contain a command; a reviewer who cannot run one says so |
| Approval then edit | unreviewed commits land after the approval | `require_last_push_approval` + `dismiss_stale_reviews` |
| Accountability fog | nobody will say who approved | Q4 is filled with a handle in the PR, always |
| Second-review ritual | a second signature nobody reads | second review only for class 3, where it changes the decision |
| Repeat escape | the same defect class ships twice | convert the miss into a checklist item or a test (this is the ratchet) |
| Review debt | a queue of unreviewed PRs grows | WIP limit: no more than two open PRs awaiting review |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | no | — |
| Q2 Agent action log | no | — |
| Q3 Model and prompt version | no | — |
| Q4 Merge approval | **yes** | GitHub review record + PR approver line + manual gate record on private |
| Q5 Release provenance | no (skill 16) | — |
| Q6 Capability snapshot | no (verified by skill 10) | — |

## 8b. Memory and orchestration contributions

Reads: the review verdict and the class. Writes: nothing to memory. A human approval is authority; memory may not hold authority, and it may not be used to shortcut a future review. Durable review findings go into the committed checklist, which is a repository artifact, not a memory entry.

## 9. Handoff

Hand to skill 12: an approved change that still needs its security boundary checked against the project's threat model before release.
