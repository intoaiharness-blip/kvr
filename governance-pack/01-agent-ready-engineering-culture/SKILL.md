---
name: 01-agent-ready-engineering-culture
description: "Agent-ready culture: durable context, explicit boundaries, correction from evidence, and a ratchet from mistake to rule."
license: MIT
version: "1.7.1"
triggers:
  - first week of a project
  - an agent repeated the same mistake
  - the owner and a technical helper disagree on who decides
  - a handoff to a new human or a new agent failed
inputs:
  - GOVERNANCE.md and AGENTS.md from the kernel
  - the last three incidents or rework loops
outputs:
  - a written culture contract inside AGENTS.md
  - one ratchet rule per past failure
requires:
  - 00-governance-kernel
free_tier: full
min_evidence_level: 1
---

# Agent-Ready Engineering Culture

## 1. Purpose

This skill makes one thing true: **the project can be picked up cold — by a new engineer, a new agent, or the same agent next month — without a conversation.** Agent-ready means four properties: durable context (the repository explains itself), explicit boundaries (an agent can tell what it may not touch), reviewable evidence (every claim has a command behind it), and correctness under correction (a mistake becomes a rule, not an apology).

## 2. When to use

Use it at project start, after any repeated agent mistake, before hiring or onboarding help, and whenever a handoff required re-explaining something the repository should have said.

**Do not use this skill to** write motivational guidance or "best practices" lists — every line here must name an artifact. Do not use it to design a feature or a CI job.

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| C1 | Who is accountable for product decisions, and who for technical decisions? | the same human holds both, but the two are recorded separately so a technical choice never silently changes the product | Owner | `docs/decisions/ADR-0002-roles.md` lists both hats and the tie-break rule |
| C2 | What is the minimum context a cold reader needs? | `AGENTS.md` (boundaries) + `README.md` (how to run) + `SCOPE.md` (what is in scope) | Owner | the clean-checkout test in skill 02 passes |
| C3 | How may a human correct an agent? | with a rule, a check, or a template — never with a repeated instruction in chat | Owner | a new entry in the skill's ratchet list or a new check in CI |
| C4 | What is the evidence bar for the word "done"? | a fresh exit-0 command plus a run record | verifier | `AGENTS.md` §Evidence contains the sentence; PR template enforces it |

## 4. Procedure

1. **Write the correction contract into `AGENTS.md`.** Add a section that says: corrections arrive as a revised instruction *and* a durable check; if only the instruction changes, the mistake will return.
   *Plain language:* you are telling every future agent how it will be corrected. Success looks like a short paragraph that a stranger could act on.
   *Check:* `grep -n "correction" AGENTS.md` returns the section.

2. **Convert the last three mistakes into ratchet entries.** For each: the mistake, the class ("missing context", "boundary unclear", "claim without evidence", "scope creep"), and the permanent check that now catches it. Put them in `GOVERNANCE.md` §Ratchet log.
   *Plain language:* every mistake gets a seatbelt. Success looks like one row per mistake, each naming a file or a command.
   *Check:* every row has a non-empty "check" column naming a path.

3. **Run the cold-reader test.** Ask a person (or a fresh agent session) with no history to answer five questions from the repository alone: what does this do, how do I run it, what must I not touch, how do I prove a change works, who approves a merge.
   *Plain language:* you are checking that the repository explains itself. Success is five correct answers without anyone explaining anything verbally.
   *Check:* record the result in `docs/evidence/INDEX.md` with the date and the five answers.

4. **Separate the two hats in writing.** Add `docs/decisions/ADR-0002-roles.md`: as product owner the human decides *what* and *for whom*; as technical owner the human decides *how* and accepts technical risk. When the two conflict, product wins on scope, technical wins on safety, and a written note records which applied.
   *Check:* the ADR contains both sentences and one worked example.

5. **Set the tone rule for agents.** Add to `AGENTS.md`: "Do not lower the engineering bar because the reader is non-technical. Raise the explanation quality instead." Pair it with the plain-language requirement that every command is preceded by one sentence saying what success looks like.
   *Check:* the sentence exists in `AGENTS.md` and in `templates/pull-request-template.md`.

6. **Publish a one-page reading order.** Put it at the top of `README.md`: `GOVERNANCE.md` → `AGENTS.md` → `SCOPE.md` → the active issue → the relevant skill.
   *Check:* `README.md` contains the five ordered links and each resolves.

## 5. GitHub mechanics

- The culture contract lives in files, not in a wiki: `AGENTS.md` (boundaries), `GOVERNANCE.md` (decisions and ratchet log), `README.md` (reading order), `docs/decisions/` (why).
- `.github/ISSUE_TEMPLATE/task.yml` carries the boundary fields; `.github/pull_request_template.md` carries the evidence block. Culture that is not in a template does not survive contact with a deadline.
- The ratchet log is a markdown table with columns `date | mistake class | what happened | permanent check | owner`. It is append-only; corrections are new rows.
- Do not create a second "culture guide" document. Duplicated norms drift and then contradict each other.

## 6. Verification

*Plain language:* these commands prove the contract exists and that the ratchet log has no empty checks.

```bash
test -f AGENTS.md && test -f GOVERNANCE.md && echo "PASS: contract files present"
grep -c "|" GOVERNANCE.md   # ratchet rows exist
python3 governance-pack/scripts/validate_pack.py --root governance-pack
```

Minimum evidence level: **1**. First failed condition: a ratchet row with no named check, or a cold-reader question that needs a human to answer it verbally.

Named human who accepts residual risk: the **Owner**.

## 7. Free-tier and sandbox fallback

- **Free, public:** the cold-reader test can be run by any anonymous reader — the strongest form of the test.
- **Free, private:** the cold reader must be invited; record who read it and when.
- **Chat-only agent:** it cannot read the repository, so paste `AGENTS.md` and the five questions; treat its answers as a signal, not as the test.
- **No second person available:** use a fresh session on a different model as the cold reader, and label the result `UNVERIFIED (self-review)` rather than pretending it is independent.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Verbal correction | the same instruction is pasted into chat three times | every correction adds a line to `GOVERNANCE.md` §Ratchet log; the third repetition is a process defect |
| Context in someone's head | the owner is the only one who can explain the build | quarterly cold-reader test recorded in `docs/evidence/INDEX.md` |
| Condescending simplification | guidance that hides the engineering bar | `AGENTS.md` carries the tone rule; review flags any "just trust it" phrasing |
| Two cultures | `AGENTS.md` says one thing, the PR template another | the PR template is generated from the same checklist text; drift is a review finding |
| Agent deference | an agent agrees with an incorrect owner statement instead of showing the conflict | `AGENTS.md` requires naming the conflict and the evidence, not the agreement |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | no (skill 03) | — |
| Q2 Agent action log | indirectly | the requirement that corrections are recorded in `GOVERNANCE.md` §Ratchet log |
| Q3 Model and prompt version | no (skill 16) | — |
| Q4 Merge approval | indirectly | `docs/decisions/ADR-0002-roles.md` names who may approve |
| Q5 Release provenance | no (skill 16) | — |
| Q6 Capability snapshot | no (skill 08) | — |

## 8b. Memory and orchestration contributions

Reads: the incident list. Writes: durable culture rules into `GOVERNANCE.md` and `AGENTS.md` (scope `project`, no expiry, evidence = a dated ratchet row). Never writes session memory: a chat correction is not durable until it becomes a file.

## 9. Handoff

Hand to skill 02: the correction contract, the ratchet log, and the reading order. The next skill must place these inside a repository layout that a cold reader can actually navigate.
