---
name: 10-reviewing-ai-generated-code
description: "Reviewing AI code: behaviour before style, invented-API and silent-fallback traps, provenance read from records."
license: MIT
version: "1.7.1"
triggers:
  - reviewing a diff written by an AI agent
  - an agent's change looks reasonable but does not work
  - an AI reviewer's verdict is being treated as approval
inputs:
  - the diff and the issue from skills 03/05
  - the run record and the delta from skill 08
outputs:
  - a review verdict with file:line findings, split into blocking and non-blocking
  - a resolved or refused provenance join
requires:
  - 05-pull-requests-as-collaboration
  - 08-ai-coding-agents-in-the-loop
free_tier: full
min_evidence_level: 4
---

# Reviewing AI-Generated Code

## 1. Purpose

This skill makes one thing true: **an agent's change is judged by behaviour and evidence, not by plausibility.** Agent-written code fails differently from human code: it invents APIs that almost exist, adds fallbacks that hide errors, over-broadens permissions to make the happy path work, and writes tests that assert what the code does rather than what it should do. This skill targets those failures in that order.

## 2. When to use

Use it for every agent-authored or agent-assisted diff, including "trivial" ones, and whenever an AI reviewer's comment is about to be treated as the approval.

**Do not use this skill to** restyle code, or to substitute for human accountability on class-3 changes (skill 11).

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| V1 | What is reviewed first? | behaviour against acceptance criteria, then boundaries, then data flow, then failure handling, then tests, then style | Owner | review comment order follows this list |
| V2 | What counts as proof the change works? | a command run by the reviewer, not a claim by the author | Owner | reviewer's own command output quoted in the review |
| V3 | May an AI reviewer approve? | no — it may find risks; approval requires a human | Owner | review record shows a human login on class 2/3 |
| V4 | What happens when provenance does not resolve? | request changes, regardless of code quality | Owner | review verdict says "provenance incomplete" |
| V5 | What is the smallest acceptable test for agent code? | one test that fails without the change | Owner | test named in the review with the red-green evidence |

## 4. Procedure

1. **Read the issue's acceptance criteria and the diff, in that order.** Not the PR description first — it was written by the party under review.
   *Plain language:* you check the code against the ask, not against the author's summary of the ask. Success is a list of criteria, each marked met or not met with a file:line.
   *Check:* every `AC-n` has a verdict line in the review.

2. **Run the verification command yourself.** Copy it from the issue, run it on the PR branch, and quote the exit code.
   *Check:* the review contains the command and its output signature (counts, exit code).

3. **Apply the plausible-but-wrong checklist.** For each item, look at the *whole* diff, not just the changed lines in isolation:

   | Trap | What it looks like | Required evidence to clear it |
   |---|---|---|
   | Invented API / parameter | a method that "should" exist; an option that is silently ignored | the exact official doc line, or the local type/`--help` output, pasted |
   | Silent fallback | `try/except: pass`, defaults that mask failure, retry loops that always succeed | an explicit error path or a logged failure with a test |
   | Over-broad permission | `write-all`, admin scope, `--no-verify`, disabled check | the minimum scope, with a one-line justification |
   | Missing negative test | only the happy path is tested | a failing-input test and its expected error |
   | Scope creep | refactors or renames not asked for | a separate issue, or removal from this PR |
   | Hallucinated dependency | a package name that is plausible but nonexistent or typosquatted | the registry page and the lockfile diff |
   | Fabricated verification | "tested manually" with no command | a command and output, or the claim is deleted |
   | Comment-code drift | the comment describes what the model intended, not what the code does | comment matches the code, or is removed |
   | Missing accessibility evidence | a user-interface change with no keyboard, focus, contrast, or text-alternative check | the issue's accessibility criterion (skill 03) re-run by the reviewer, with its result quoted; "not applicable" needs a reason, not silence |

4. **Check boundaries and data flow.** Does the change read data it did not before? Write where it should not? Send anything to a network endpoint? For each new data flow, ask: who authorised it?
   *Check:* the review names each new data flow, or states "no new data flow".

5. **Check failure handling explicitly.** Ask: what happens when this dependency is down, this input is malformed, this credential is missing? If the answer is "it crashes", say whether that is acceptable for this class.
   *Check:* at least one failure-mode question is answered in the review.

6. **Resolve the provenance join from files, not from the PR narrative.** Open the run record: does `commit_sha` name a commit inside this change (head or ancestor)? Does `prompt_hash` match the prompt file? Is `credential_scope` present and minimal? Does the delta's verification command exist?
   *Plain language:* you are checking the receipts instead of trusting the summary.
   *Check:* `python3 governance-pack/scripts/provenance_gate.py --root . --pr <n> --commit-sha <sha>` exits 0, or the review blocks.

7. **Write the verdict in three parts:** blocking findings (`file:line` + why + what evidence clears it), non-blocking findings, and a plain-English summary for the Owner. If an AI contributed review comments, label them as suggestions.
   *Check:* the verdict contains all three parts and a recommendation (`APPROVE` / `CHANGES REQUESTED`).

## 5. GitHub mechanics

- Use `blocking:`, `question:`, `nit:` prefixes so the author knows what must change.
- On class 2/3 PRs, the approving review must come from a human account; an AI review may be linked in the description as advisory.
- Require the reviewer's own command output in the review body; a review that only reads the diff is a style review.
- If the PR is over the size budget, request a split before reviewing. Reviewing a 2,000-line diff is theatre.
- Keep the checklist in `.github/review-checklist.md` and link it from the PR template, so it is not re-invented every review and it can be tuned by ratchet.

## 6. Verification

*Plain language:* this proves the provenance chain resolves; the review itself is verified by the human verdict line.

```bash
python3 governance-pack/scripts/provenance_gate.py --root . --pr <n> --commit-sha <sha>
git diff --stat main...HEAD   # compare against files_in_scope
```

Minimum evidence level: **4** (independent review; the reviewer is not the author and runs the command). First failed condition: an acceptance criterion with no verdict, or a provenance field that does not resolve.

Named human who accepts residual risk: the **reviewer** for the code, the **Owner** for the class.

## 7. Free-tier and sandbox fallback

- **One human only:** review your own agent's work with the checklist and label the result `self-review` — it is weaker, and the label is mandatory. Use a different model session as a second opinion and mark it advisory.
- **No shell for the reviewer:** the author pastes the command output into the PR; the reviewer verifies the command is the one in the issue and reads the output. The level becomes 3, not 4.
- **Chat-only reviewer:** paste the diff, the criteria, and the checklist; the output is advisory only.
- **No CI:** the reviewer runs the tests locally and records the exit code.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Plausibility approval | "looks good" on code with an invented API | checklist item requires the doc line or type output |
| Style-first review | long comments about naming, no test of behaviour | review order is fixed by step 1; style comes last |
| AI-approves-AI | a model review stands as the approval | protection requires a human reviewer; AI verdicts labelled advisory |
| Provenance by narrative | the PR says "run record attached" but the SHA differs | provenance gate as a required check |
| Test theatre | tests assert the implementation, not the requirement | one test must fail without the change (red-green evidence) |
| Escape | the same defect class ships twice | add the missed item to `.github/review-checklist.md` and, where possible, to CI |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | verified | review confirms the record's requester matches the issue |
| Q2 Agent action log | verified | review confirms the actions named in the record match the diff |
| Q3 Model and prompt version | verified | prompt hash compared in step 6 |
| Q4 Merge approval | yes (input) | the human review record and verdict |
| Q5 Release provenance | no (skill 16) | — |
| Q6 Capability snapshot | verified | credential scope checked for minimality |

## 8b. Memory and orchestration contributions

Reads: the delta and the run record. Writes: a review delta only when the review finds something durable (a new checklist item, a new ratchet rule). That write is durable, scope `project`, evidence = the review comment link, and it must be committed as a checklist change rather than stored as an opinion.

## 9. Handoff

Hand to skill 11: the verdict a human must own. Skill 11 defines what a human must personally verify before that verdict becomes accountability.
