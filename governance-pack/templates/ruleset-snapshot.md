# Manual Merge Gate Record

<!-- Place at docs/evidence/ruleset-snapshot.md. Use this INSTEAD of a ruleset when the plan does not enforce one (for example a private repository on GitHub Free). -->

**Why this file exists:** on this plan GitHub does not enforce required checks or required reviews. This file is the gate. It is weaker than enforcement, and that weakness is recorded here rather than hidden.

**Named enforcer:** @<handle> · **Adopted:** <yyyy-mm-dd> · **Re-verify:** <yyyy-mm-dd>

## Required conditions for any merge to `main`

- [ ] CI run is green on the exact head SHA being merged
- [ ] `python3 governance-pack/scripts/provenance_gate.py --root . --pr <n> --commit-sha <sha>` exits 0
- [ ] A human other than the author has reviewed (or, in a single-human project, the review is labelled `self-review` and 24 hours have passed for class 3)
- [ ] The PR's provenance fields are complete for its risk class
- [ ] No secret, key, or personal data in the diff or the PR body

## Merge log (one row per merge — append only)

| Date | PR | Head SHA | CI run | Class | Provenance complete | Reviewer | Enforcer |
|---|---|---|---|---|---|---|---|
| <yyyy-mm-dd> | #<n> | `<sha>` | `<url>` | <1/2/3> | yes/no | @<handle> | @<handle> |

## Bypass log (a bypass without a row here is an incident)

| Date | PR | What was bypassed | Why | Re-verified afterwards |
|---|---|---|---|---|
| — | — | — | — | — |
