# GOVERNANCE.md — Operating Model

**Owner:** @intoaiharness-blip · **Adopted:** 2026-12-26 · **Plan/visibility:** plan not verified · public · **Re-verify:** 2027-03-26

## 1. Source of truth

The repository at a specific commit SHA is the only source of truth. Chat history, vendor sandboxes, CI logs, and any memory layer are supporting evidence. If a memory entry conflicts with a committed ADR, run record, or line of code, the repository wins.

> **Attribution rule.** Every merged change should answer requester, agent action log, model and prompt version, merge approver, release artifact, and capability-at-run-time questions through durable records joined by commit SHA. Missing evidence must be reported as missing, never reconstructed as a pass.

> **Orchestration rule.** The repository is the source of truth; memory is an index. Shared state is append-only. Parallel work requires a lease. Verification is deterministic, not consensual.

> **Universal rule.** No implementation claim without evidence. *Done, fixed, passing, ready,* and *secure* appear only next to the command that proves them and its exit code.

## 2. Roles and decision rights

| Role | Who | May decide | May not |
|---|---|---|---|
| Owner | @intoaiharness-blip | scope, risk acceptance, merge, release, credential scope, rule changes | delegate accountability |
| Requester | the person who asked | what correct means | approve the implementation |
| Implementer | human or agent | how to build inside the boundary | approve or merge own work |
| Reviewer | a human other than the author | approve / request changes | approve without reading or running anything |
| Release authority | Owner or named delegate | that a release ships | ship without a manifest |
| Advisory agent | any AI session | suggest, draft, verify deterministically | vote, approve, merge, accept risk, hold unnecessary credentials |

## 3. Gates and owners

| Gate | Exit artifact | Stop condition | Owner |
|---|---|---|---|
| G1 Definition | issue with criteria, non-goals, file boundary, verification command, risk class | missing requester or criteria | Requester |
| G2 Foundation | ADR, contract, or design note where behaviour changes | unverified capability is load-bearing | Owner |
| G3 Build | branch + PR with evidence block | work outside the boundary | Implementer |
| G4 Verify | fresh command output + run record | any claim without output | Reviewer |
| G5 Merge | approved PR + complete provenance for its class | author is the approver, or chain broken | Owner |
| G6 Release | release manifest with digest + evidence index | no digest or no rollback note | Owner |

## 4. Risk classes and required evidence

| Class | Scope | Required questions | Merge authority | Minimum level |
|---|---|---|---|---|
| 1 | docs, comments, formatting, test-only | Q1, Q2, Q4 (+Q3, Q6 if an agent ran) | Owner may self-merge after green CI | 2 |
| 2 | behaviour, dependencies, CI, templates, prompts | Q1–Q4, Q6 | reviewer ≠ author | 3 |
| 3 | auth, secrets, personal data, migrations, release config, rulesets, `GOVERNANCE.md`/`AGENTS.md` | Q1–Q6 | Owner in writing, two reviews where two humans exist | 4 |

Full definitions: `governance-pack/00-governance-kernel/references/risk-classes.md`.

## 5. Plan limits (what GitHub does not enforce here)

| Control | Enforced by GitHub? | Compensating control | Human who checks |
|---|---|---|---|
| Required status checks | not configured | CI runs local governance checks; branch protection remains manual | @intoaiharness-blip |
| Required human review | not configured | reviewer comment before merge, recorded in the gate record | @intoaiharness-blip |
| Secret scanning | not verified | pack validator includes a basic secret-pattern scan; a full scanner is not configured | @intoaiharness-blip |
| Code scanning | not configured | manual surface review | @intoaiharness-blip |
| Deployment approvals | not configured | release sign-off in `docs/releases/` | @intoaiharness-blip |

## 6. Stop conditions

Stop and report: unverifiable capability carrying a decision; two rules in conflict; a request to trust an unverified AI claim; a dependency on a paid service with no free path; a provenance mechanism that lives only in a vendor console; a reconstructed record presented as level 2+; a capability snapshot without credential scope; memory treated as authority; cache reuse claimed without measurement; concurrency chosen without a tier; a judge agent used as verification; parallel work without a lease.

## 7. Ratchet log (append-only)

| Date | Mistake class | What happened | Permanent check | Owner |
|---|---|---|---|---|
| — | No entries | No ratchet events recorded | — | — |

## 8. Emergency path

During an outage or a leaked secret: contain first. Record an incident file, merge the narrow fix, and backfill the full record within 24 hours. A backfilled record is labelled `reconstructed: true` and graded level 0–1. Bypasses are recorded; there is no silent bypass.

## 9. Scheduled reviews

- **Daily:** baseline, changes, evidence, first failed gate, next authorised work (`docs/status/YYYY-MM-DD.md`).
- **Weekly:** scope, decisions, control drift, stale branches.
- **Monthly:** metrics and one decision per metric (`docs/evidence/metrics/`).
- **Quarterly:** the two-minute provenance drill and a plan/limits re-check.

## 10. Initial installation limitations

The GitHub plan, branch protection, required reviews, and rulesets have not been changed. Provenance and release checks are not enabled in CI until their required records and manifests exist. The workflow runs the pack integrity, unit-test, prompt-register, blackboard, configuration, and documented-path checks.
