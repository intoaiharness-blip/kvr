---
name: 15-free-tier-and-sandbox-adaptation
description: "Free-tier adaptation: verified limits, a capability matrix naming each fallback, and an install path for chat-only."
license: MIT
version: "1.7.1"
triggers:
  - the plan, repository visibility, or AI provider changes
  - a control cannot be enforced
  - an agent lacks shell, network, file write, CI access, cache metrics, or memory
inputs:
  - the current plan and repository visibility
  - the agent's available capabilities
outputs:
  - a recorded adaptation decision (ADR) per limitation
  - the fallback path chosen from the matrix, with the evidence level it can reach
requires:
  - 00-governance-kernel
free_tier: full
min_evidence_level: 1
---

# Free-Tier and Sandbox Adaptation

## 1. Purpose

This skill makes one thing true: **the pack runs on the resources the owner actually has, and every limitation is compensated in writing rather than wished away.** A zero-budget project fails in two predictable ways: it assumes a capability its plan does not include, and it assumes an agent can see what it cannot. This skill removes both assumptions.

## 2. When to use

Use it at installation, on any plan or visibility change, before adopting a new AI provider or sandbox, and whenever a skill's control cannot be enforced as written.

**Do not use this skill to** bargain down the engineering bar. The fallback changes *who* produces the evidence and *what level* is reachable; it never removes the requirement.

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| F1 | What plan and visibility are we on? | whatever it is today; written down, dated | Owner | the next ADR in `docs/decisions/`, plus `docs/evidence/ruleset-snapshot.md` |
| F2 | Which controls does GitHub enforce for us? | the rows marked "available" in the table below | Owner | truth table row cited in `GOVERNANCE.md` |
| F3 | What does each agent we use actually have? | the lowest capability; assume nothing | Owner | adapted skill list per agent in `docs/decisions/` |
| F4 | Which fallback is active? | the one named in the capability matrix | Owner | the fallback's artifact exists (record or sign-off) |
| F5 | When is this re-checked? | every 180 days and on any plan change | Owner | dated entry in `docs/evidence/INDEX.md` |

## 4. Procedure

1. **Record your plan and visibility, then read only the rows that apply.** Do not plan around a control you cannot see in *Settings*.
   *Plain language:* you are checking which buttons you actually have. Success is a dated answer, not an assumption.
   *Check:* an ADR in `docs/decisions/` names plan + visibility + date, and `docs/evidence/ruleset-snapshot.md` records which controls the plan actually enforces.

2. **Mark each unavailable control with its compensating control and the human who owns it.** Write this into `GOVERNANCE.md` §Plan limits.
   *Check:* every "not available" row in the table has a matching line in `GOVERNANCE.md`.

3. **Fill the capability matrix for each agent you use.** One row per provider/sandbox, columns as in §5.2. Do not merge two providers into one row.
   *Check:* each row has a named fallback and the maximum evidence level it can reach.

4. **Choose the installation path** (full filesystem / repository read-only / chat-only) from `INSTALL.md`, and write the chosen path in `AGENTS.md`.
   *Check:* `AGENTS.md` names the path; the artifacts that path requires exist.

5. **Set the evidence-level ceiling honestly.** If the agent cannot run commands, the ceiling is 1 until a human runs them. Write the ceiling next to the agent's name.
   *Check:* no run record claims a level above its agent's ceiling.

6. **Re-check after any change** to plan, repository visibility, provider, or sandbox. A fallback that silently outlives its cause becomes a permanent weakness.
   *Check:* the ADR has a `re-verified` line with a date.

## 5. GitHub mechanics

### 5.1 Free-tier truth table

Canonical file: `00-governance-kernel/references/free-tier-truth-table.md`. This block is byte-identical to the kernel's copy; the pack validator fails if they drift.

<!-- FREE-TIER-TABLE:START -->
| Capability | GitHub Free · public repository | GitHub Free · private repository (personal account) | Verified source (2026-12-25) |
|---|---|---|---|
| Standard hosted runner minutes | Free; does not draw down included compute usage | Draws from **$12 USD/month included compute usage**, then billed to the account owner | Billing: `https://docs.github.com/en/billing/concepts/product-billing/github-actions`; Limits table: `https://docs.github.com/en/actions/reference/limits` |
| Included compute usage | $12 USD/month (shared with cloud sandbox usage) | $12 USD/month | Plans: `https://docs.github.com/en/get-started/learning-about-github/githubs-plans` |
| Artifact storage / cache storage | 500 MB artifacts · 10 GB cache per repository | 500 MB artifacts · 10 GB cache per repository | Limits: `https://docs.github.com/en/actions/reference/limits` |
| Concurrent hosted jobs | 20 total (5 macOS) on Free | 20 total (5 macOS) on Free | Limits (job concurrency table) |
| Workflow run log and artifact retention | Configurable in *Settings → Actions → General*; the exact default window is **unverified here** — read the value in your own repository settings before relying on it | Same | Resolution step: Settings → Actions → General → Artifact and log retention |
| Rulesets (branch/tag rules) | Available and enforced | **Not available** on a personal private repository; requires GitHub Pro/Team/Enterprise | Rulesets: `https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets` |
| Protected branches, required reviews, required status-check enforcement | Available and enforced | **Not available**; requires GitHub Pro/Team/Enterprise | Protected branches: `https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches` |
| CODEOWNERS file | Usable; enforcement depends on branch protection | File usable; automatic review request/enforcement not guaranteed without paid protection | Protected branches (required review by code owner) |
| Secret scanning (partner/provider patterns) | Runs automatically, free | Available only on organization-owned repos with GitHub Secret Protection (Team/Enterprise) | Secret scanning: `https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning` |
| Push protection | Verify in *Settings → Code security* (not verified in this session) | Not expected on Free; verify in settings | Resolution step: repository Settings → Code security and analysis |
| Code scanning (CodeQL or SARIF upload) | Available | Organization repos on GitHub Team/Enterprise with GitHub Code Security; **not** on a personal private repository | Code scanning: `https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning` |
| Dependabot alerts | Included on Free | Included on Free | Plans page (GitHub Free personal account features) |
| Deployment protection rules / required environment reviewers | Public repositories on Free | Not listed for Free; treat as unavailable and use a manual release sign-off | Plans page |
| GitHub Actions log as lasting audit record | Runs are re-runnable, logs are prunable, and repo deletion removes them | Same, and usage is metered | Billing + Actions docs; conclusion: **the committed run record is the primary evidence, Actions logs are supporting evidence** |
| Organization audit-log streaming | Not available on Free | Not available on Free | Plans page (Enterprise feature) |
| Ruleset state export | Export the JSON via *Settings → Rules → Export* or the REST API and commit it | No ruleset to export; commit the manual check record instead | This pack's compensating control in skill 07 |
| Memory service / vector database | Not provided by GitHub; vendor-dependent | Vendor-dependent | Verify licence, free-tier limits, self-host cost, and whether it needs a paid model key **before** recommending |
<!-- FREE-TIER-TABLE:END -->

### 5.2 Sandbox capability matrix

| Capability | If available | If not available | Max evidence level |
|---|---|---|---|
| Repository read | inspect the real baseline before changing | human pastes `AGENTS.md`, `SCOPE.md`, the issue, and the touched files; record `inspect: pasted` | 1 |
| Shell / terminal | run checks, capture exit codes | human runs the command and pastes output; the agent never claims level 2+ | 2 (human-run) |
| File write | create artifacts directly | agent emits fenced blocks with exact paths; human saves and commits; record `write_mode: human-applied` | 1–2 |
| Network / docs | verify versions, APIs, plan limits | mark version-sensitive claims `unverified` and name the exact URL a human must open | 1 |
| CI access | read run status and logs | human pastes the run URL and conclusion | 3 (if CI ran) |
| Cache / prefix metrics | record hit ratio in the run record | write `cache_reuse: unverified`; rely on artifact separation | unchanged |
| Memory layer | scoped, evidence-bound memory with expiry | repository-native memory: ADRs, run records, deltas | unchanged |
| Parallel slots | lease-bounded parallelism by backend tier | N = 1, strictly sequential | unchanged |
| GitHub Issues | issue form with requester anchor | `docs/tasks/TASK-<id>.md` with the same fields | unchanged |

### 5.3 Three installation paths

1. **Full filesystem (agent can write):** clone, copy the pack in, run the validator, let the agent create records directly. Fastest, highest evidence level.
2. **Repository read-only (agent can read, human writes):** the agent produces every artifact as a fenced block with its exact path; the human commits. Slower, still level 3 if CI runs.
3. **Chat-only (no repository access):** the human pastes `AGENTS.md`, `SCOPE.md`, the issue, and one file at a time. The agent returns blocks plus a draft run record; the human commits and runs every command. The ceiling is level 2, and the run record carries `mode: chat-only`.

## 6. Verification

*Plain language:* these commands prove the pack is internally consistent and that no skill promises a control the truth table denies.

```bash
python3 governance-pack/scripts/validate_pack.py --root governance-pack
python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py' -v
```

Minimum evidence level: **1**. First failed condition: a skill that assumes an unenforceable control, or a run record claiming a level above its agent's ceiling.

Named human who accepts residual risk: the **Owner**.

## 7. Free-tier and sandbox fallback

This skill *is* the fallback. The rule that governs all of it:

> The fallback may move the work to a human, and it may lower the evidence level. It may never remove the artifact, and it may never leave the limitation unrecorded.

Specific traps:

- **"It works on the free tier" without a row in the table** is an assumption, not a finding.
- **A memory service that needs a paid model key** is not zero-budget; use repository-native memory and say why.
- **A sandbox that locks pushes after a PR merges** must never be the place you merge from.
- **A provider that hides its cache metrics** means `unverified`, not "probably fine".

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Assumed capability | a rule references a button that does not exist on the plan | every non-enforced control is listed in `GOVERNANCE.md` §Plan limits with an owner |
| Stale truth | the table says one thing, the settings page another | 180-day re-verification with a date |
| Silent downgrade | an agent claims level 3 from a chat window | the agent's ceiling is written in `AGENTS.md`; the provenance gate checks the claimed level |
| Fallback creep | a permanent manual process where automation was possible | quarterly review asks "can this be enforced now?" |
| Vendor lock | the only copy of evidence is in a vendor console | the committed record is primary; the quarterly drill proves it |
| Paid default | advice quietly assumes a paid tier | review rejects any skill change that adds a paid prerequisite without a free-tier path |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | no | — |
| Q2 Agent action log | yes (fallback mode) | `action_log: agent-supplied` in the run record when no export exists |
| Q3 Model and prompt version | no | — |
| Q4 Merge approval | yes (fallback mode) | manual gate record on plans without enforced review |
| Q5 Release provenance | yes (fallback mode) | manual release sign-off naming the human |
| Q6 Capability snapshot | **yes** | the matrix row for the agent, reflected in the run record's snapshot |

## 8b. Memory and orchestration contributions

Reads: plan, visibility, agent capabilities. Writes: one durable adaptation ADR per limitation (scope `project`, expiry = re-verification date, evidence = the settings page check). Session memory may hold "which provider today"; durable memory must not, because a provider change would silently invalidate it.

## 9. Handoff

Hand to skill 16: the honest ceiling for each agent, so the provenance chain records what it can actually prove.
