---
name: 07-branch-protection-merge-gate
description: "Merge gate: rulesets where the plan allows, sign-off where it does not, provenance as a merge condition, bypasses audited."
license: MIT
version: "1.7.1"
triggers:
  - setting up or reviewing protection on main
  - a merge bypassed a check
  - the repository is private on GitHub Free
inputs:
  - the CI job names from skill 06
  - the risk classes from the kernel
outputs:
  - a ruleset (or a committed manual gate record) naming required checks and reviewers
  - an incident record for every bypass
requires:
  - 06-github-actions-quality-gate
free_tier: partial
min_evidence_level: 3
---

# Branch Protection as a Merge Gate

## 1. Purpose

This skill makes one thing true: **a change cannot reach trunk without its named checks and its provenance.** CI once and protection every time — that is the difference between a quality signal and a quality gate. On GitHub Free the enforcement varies by repository visibility, so this skill states plainly what GitHub enforces, what the Owner must enforce, and what evidence the Owner's enforcement leaves behind.

## 2. When to use

Use it when `main` is first protected, when a new required check is added, after any bypass, and whenever the repository's plan or visibility changes.

**Do not use this skill to** design CI (skill 06), or to make an emergency impossible — an unrecoverable gate is a different kind of failure.

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| M1 | Which checks are required? | the blocking subset of `ci.yml`, by exact job name | Owner | ruleset `required_status_checks` or the manual record |
| M2 | How many approvals? | 1, and never the author | Owner | ruleset review rule; `CODEOWNERS` |
| M3 | Is conversation resolution required? | yes | Owner | ruleset setting |
| M4 | May administrators bypass? | only through a recorded incident, never silently | Owner | `docs/evidence/INDEX.md` bypass entries |
| M5 | What is the provenance condition for merge? | class 1: Q1/Q2/Q4; class 2–3: Q1–Q4 + Q6 (class 3 adds Q5 at release) | Owner | `provenance_gate.py` required check |
| M6 | What is the emergency path? | declared incident, containment first, full record within 24h, labelled a compensating control | Owner | incident ADR + backfilled run record |

## 4. Procedure

1. **Confirm what your plan actually enforces before writing any rule.**
   *Plain language:* this tells you whether GitHub or a human will hold the gate. Success is knowing which of the two you are relying on.
   *Check:* read `00-governance-kernel/references/free-tier-truth-table.md` rows for rulesets and protected branches, then confirm in *Settings → Rules* whether the button exists.

2. **Public repository: import the ruleset.** Copy `templates/ruleset-main.json`, replace `<OWNER>` and the required-check names, import via *Settings → Rules → New ruleset → Import*, and set it to **Active**.
   *Check:* `gh api repos/:owner/:repo/rulesets --jq '.[].name'` lists your ruleset; opening a PR shows the required checks.

3. **Private repository on Free: install the manual gate instead.** Copy `templates/ruleset-snapshot.md` to `docs/evidence/ruleset-snapshot.md`, list the required checks, the reviewer name, and the merge condition. Every merge records: PR number, head SHA, CI run URL, the sentence "provenance complete for class N", and the reviewer's handle.
   *Plain language:* because GitHub will not block the merge for you, you write the block yourself, in a file, every time. Success is a row per merge, with no blank cells.
   *Check:* the number of rows equals the number of merges since adoption (`git log --merges --oneline | wc -l`).

4. **Add the provenance condition to the merge gate.** Require the `provenance` job as a status check (public), or make "provenance complete" a mandatory line in the manual record (private). A missing Q-field for the change's class blocks the merge.
   *Check:* attempt a merge with a deliberately broken run record → it is blocked (public) or the manual record cannot be completed truthfully (private).

5. **Require review from someone other than the author.** Enable required review with `CODEOWNERS`; on Free private, the Owner clicks *Request review* and does not merge until the reviewer's comment exists.
   *Check:* `gh pr view <n> --json reviews --jq '.reviews[].author.login'` contains a login different from the PR author.

6. **Decide the administrator bypass policy in writing.** Recommended: bypass is allowed only through an incident, and the incident file must contain what was bypassed, why, and what re-verification happens afterwards.
   *Check:* `GOVERNANCE.md` contains the sentence "no bypass without an incident record".

7. **Record the ruleset state at every release, so the gate is auditable later.** Export the JSON (`gh api repos/:owner/:repo/rulesets > docs/evidence/ruleset-<date>.json`) and reference it from the release manifest (Q5's `ruleset snapshot ref`).
   *Check:* the release manifest's `ruleset_snapshot` path resolves to a committed file.

## 5. GitHub mechanics

Ruleset shape (`templates/ruleset-main.json`):

```json
{
  "name": "main-protection",
  "target": "branch",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    { "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 1,
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": true,
        "require_last_push_approval": true,
        "required_review_thread_resolution": true
      } },
    { "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": true,
        "required_status_checks": [
          { "context": "lint-and-test" },
          { "context": "provenance" }
        ]
      } }
  ],
  "bypass_actors": []
}
```

Notes that matter:

- `strict_required_status_checks_policy: true` means the branch must be up to date — this is what makes "CI ran against the trunk it landed on" true.
- `required_last_push_approval` stops an author from adding a commit after approval and merging anyway.
- `bypass_actors: []` is deliberate; an empty list plus a written incident policy is safer than a permanent bypass for administrators.
- A bypass is not a merge method. If an administrator merges past a check, GitHub records it in the ruleset insights; the incident record is what makes it auditable in the repository.

## 6. Verification

*Plain language:* the first command proves the ruleset exists and is active; the second proves the provenance condition can fail.

```bash
gh api repos/:owner/:repo/rulesets --jq '.[] | {name, enforcement}'
python3 governance-pack/scripts/provenance_gate.py --root . --pr <n> --commit-sha <head-sha>
```

Minimum evidence level: **3**. First failed condition: a merge with an incomplete provenance chain for the change's class, or a required check that can be skipped.

Named human who accepts residual risk: the **Owner**. On a private Free repository the Owner *is* the enforcement mechanism, and that fact is written in `GOVERNANCE.md` rather than disguised.

## 7. Free-tier and sandbox fallback

| Situation | What GitHub enforces | The honest compensating control |
|---|---|---|
| Public repository, Free | ruleset, required review, required checks | none needed; keep the ruleset exported at each release. No linear-history rule: merge commits preserve the ancestry that provenance records join through (skill 04 step 5), and `non_fast_forward` already prevents history rewriting |
| Private repository, personal, Free | nothing | manual gate record per merge + Owner sign-off + provenance job as an advisory check |
| Private repository, Pro/Team | rulesets available | use the ruleset; keep the manual record for release-time export |
| No merge queue | one merge at a time | serialized merge order recorded in the PR |
| Deployment approvals unavailable (Free private) | nothing | release sign-off in `docs/releases/v<semver>.md` naming the human |

The rule for all fallbacks: **the artifact must exist before the merge, and it must name a human.** A promise to check later is not a control.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Protection assumed, absent | "but main is protected" on a private Free repo | truth table row cited in `GOVERNANCE.md`; settings verified once per quarter |
| Stale required checks | a required name no longer exists → PRs stuck or silently unprotected | ruleset export compared to workflow job names at each release |
| Self-approval | the same login authors and approves | `require_last_push_approval` + review check that author ≠ approver |
| Silent bypass | an admin merge appears in history with no record | bypass audit step in the daily review; incident record required |
| Gate lock-out | nobody can merge during an outage | documented emergency path with 24h backfill, not a permanent bypass |
| Provenance optional | a broken run record merges anyway | provenance is a required check (public) or a mandatory manual line (private) |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | verified | merge blocked if the run record's requester is empty |
| Q2 Agent action log | verified | merge blocked if no action log is joinable |
| Q3 Model and prompt version | verified | prompt hash check is a required status |
| Q4 Merge approval | **yes** | review record + `CODEOWNERS` + manual record on private |
| Q5 Release provenance | partly (ruleset snapshot) | `docs/evidence/ruleset-<date>.json` referenced by the release manifest |
| Q6 Capability snapshot | verified | merge blocked for class 2/3 when absent |

## 8b. Memory and orchestration contributions

Reads: the merge decision and the provenance job result. Writes: the manual gate record (durable, scope `project`, no expiry) and, at release, a dated ruleset export. Never writes to memory: a merge approval is authority, and memory may not carry authority.

## 9. Handoff

Hand to skill 08: a gate that will reject an unproven change. Skill 08 is where the agent is instructed to produce the evidence the gate demands.
