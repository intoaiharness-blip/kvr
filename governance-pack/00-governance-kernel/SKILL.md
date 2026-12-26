---
name: 00-governance-kernel
description: "Kernel: source of truth, ownership, risk classes, evidence levels, gates, and stop conditions binding every other skill."
license: MIT
version: "1.7.1"
triggers:
  - project start
  - installing the pack in a repository
  - governance review or dispute about who decides
  - any change to a gate, a rule, or an evidence requirement
inputs:
  - the repository (or an empty folder about to become one)
  - the owner's GitHub plan and repository visibility
  - the lifecycle model "AI-Era Software Delivery: Zero to Shipment-Ready"
outputs:
  - GOVERNANCE.md and AGENTS.md installed at the repository root
  - a named risk class for every change
  - a declared evidence level for every gate
requires: []
free_tier: full
min_evidence_level: 1
---

# Governance Kernel

## 1. Purpose

This skill makes one thing true: **the project has a single, written, enforceable operating model before any code exists.** It fixes the vocabulary the other seventeen skills use — source of truth, owner, risk class, evidence level, gate, stop condition — so that a future engineer or a future agent with no private context can tell what is allowed, who decides, and what proof is required. Read this skill first; every other skill assumes it.

## 2. When to use

Use it when a repository is created or adopted, when someone asks "who decides this?", when a gate is disputed, and whenever a rule, gate, or evidence requirement is about to change.

**Do not use this skill to** argue for more process on a small change (use `00-governance-kernel/references/risk-classes.md` to downscale instead), or to design a feature (use skills 03 and 05). Do not restate the kernel in a second document; link to it.

## 3. Foundation decisions

Record these seven answers in `GOVERNANCE.md` before the first commit. Each has a safe default; none may be left implicit.

| # | Question | Safe default | Owner | Evidence that it was decided |
|---|---|---|---|---|
| F1 | What is the source of truth? | the repository at a specific commit SHA | Owner | `GOVERNANCE.md` §1 says so, and `docs/agent-runs/` exists |
| F2 | What is the ownership boundary? | one accountable human owns merge and release; agents are advisory | Owner | roles table in `GOVERNANCE.md` §2, `CODEOWNERS` filled in |
| F3 | What must be true before work starts? | a bounded issue with acceptance criteria, a risk class, and a prompt version | Owner | `.github/ISSUE_TEMPLATE/task.yml` present; issue links a prompt |
| F4 | What evidence proves the work is done? | a fresh exit-0 command for the claim, plus a run record joined to the commit | the verifier | `docs/agent-runs/RUN-*.md` record with `commit_sha` |
| F5 | What happens when evidence fails? | the change does not merge; the failure becomes a permanent check | Owner | a new check in `.github/workflows/` or a new rule in the skill that failed |
| F6 | Who is accountable when it fails? | the named Owner, in writing, in the PR | Owner | PR review record (Q4) |
| F7 | What is remembered, where, for how long, on whose authority? | repository files only; memory is an index with expiry | Owner | `memory/README.md` states scope, expiry, and deletion authority |
| F8 | Who must be able to read the outputs? | every artefact is readable without private context: short sentences, real heading hierarchy, descriptive link text, and alt text on any image used as evidence; if a project ships a user interface, its accessibility criteria are written in the issue (skill 03) and checked at review (skill 10) — this pack ships no interface, so product-UI conformance is the adopter's recorded decision, never an assumed pass | Owner | `GOVERNANCE.md` §Plan limits names the decision; the cold-reader test (skill 01) is run on the documents as written |

## 4. Procedure

1. **Copy the kernel artifacts into the repository.** Take `templates/AGENTS.md`, `templates/GOVERNANCE.md`, and `templates/adr-template.md`, place them at the repository root and in `docs/decisions/`, and fill every `<angle bracket>` placeholder.
   *Plain language:* you are installing the rulebook. Success looks like two files at the top of your repository with no `<placeholders>` left, and a `docs/decisions/` folder.
   *Check:* `grep -rn "<" AGENTS.md GOVERNANCE.md` returns nothing that is still a placeholder.

2. **Create the evidence directories.** `mkdir -p docs/agent-runs docs/blackboard/leases docs/releases docs/evidence docs/prefix prompts/2026-12`.
   *Plain language:* these are the drawers where proof goes. Success looks like six empty folders that your repository can see.
   *Check:* `git status --short` shows the new folders after you add a `.gitkeep` to each.

3. **Choose the repository visibility and record why.** Public on Free gives enforced rulesets, secret scanning, and unmetered standard runners; private on Free gives neither enforcement nor unmetered minutes. Write the reason in the next ADR in `docs/decisions/` (plan + visibility + date), and keep the verified settings in `docs/evidence/ruleset-snapshot.md`.
   *Plain language:* you are deciding whether the rules can be enforced by GitHub or only by you. Success looks like a one-paragraph decision file naming the trade-off.
   *Check:* the ADR exists and names the plan and the visibility.

4. **Assign a risk class to the repository's first change** using `references/risk-classes.md`, and write it in the issue. The class decides which gates are mandatory. *Check:* the issue body contains `risk-class: 1|2|3`.

   Every document in this pack is written to `references/writing-for-agents.md` — the pointer budget, the disclosure ladder, and the completion criteria your own skills must meet. *Check:* a new or edited skill passes `python3 governance-pack/scripts/validate_pack.py --root .` with no description over 20 words.

5. **Declare the evidence level each gate requires.** Default: class 1 → level 2, class 2 → level 3, class 3 → level 4. Write the mapping into `GOVERNANCE.md` §4. *Check:* the table in `GOVERNANCE.md` lists all three classes with a level.

6. **Register the first prompt before the first agent run.** Copy `templates/PROMPT_INDEX.md`, add one file under `prompts/<yyyy-mm>/`, and compute its hash:
   `sha256sum prompts/2026-12/impl-0001.md` → copy the 64-character value into the index.
   *Plain language:* you are giving the instructions you type to the agent a version number, so later you can prove which instructions produced which code. Success looks like one prompt file and one index row containing its hash.

7. **Install the two gates you can actually enforce.** On a public repository: apply `templates/ruleset-main.json` and the `templates/ci-quality-gate.yml` workflow. On a private Free repository: install the workflow plus the manual sign-off record in `templates/ruleset-snapshot.md`, because rulesets are unavailable there.
   *Check:* *Settings → Rules* shows the ruleset (public) **or** the committed sign-off record lists the required checks and the human who verifies them (private).

8. **Run the pack validator and record the result.** 
   *Plain language:* this command checks that the pack itself is complete and internally consistent; "PASS" means every skill, manifest entry, and required section is present.
   *Check:* `python3 governance-pack/scripts/validate_pack.py --root governance-pack` exits 0 and prints `PASS`.

## 5. GitHub mechanics

### 5.1 The two binding rules

These are quoted verbatim in `GOVERNANCE.md`. Every other skill inherits them; a skill that contradicts them is wrong.

> **Attribution rule.** Every merged change must be answerable from durable records on six questions — requester, agent action log, model and prompt version, merge approver, release artifact, capability at run time — joined by the commit SHA. A gate that cannot produce these answers is not a gate. Evidence lives in the repository, not in a vendor sandbox. Prompts are versioned artifacts. The capability snapshot is captured before the run, not reconstructed after. If any link is missing, the change is unauditable and, for risk class 2 and 3 changes, unmergeable.

> **Orchestration rule.** The repository is the source of truth; memory is an index. The immutable prefix is never rewritten; shared state is append-only; the active role is injected at the tail. Concurrency is chosen by backend tier, not by optimism. Agents exchange compact State Deltas, not raw transcripts. Verification is deterministic, not consensual. Parallel work requires a lease.

### 5.2 Universal rule

> **No implementation claim without evidence.** The words done, fixed, passing, ready, and secure may be used only next to the command that proves them and its exit code. An unverified claim is labelled `UNVERIFIED` and carries the exact primary source that would settle it.

### 5.3 Ownership roles

| Role | Who | May decide | May not |
|---|---|---|---|
| Owner | one accountable human | scope, risk acceptance, merge, release, credential scope, rule changes | delegate accountability; approve a change they cannot see the evidence for |
| Requester | person who asked | what "correct" means for their request | approve the implementation |
| Implementer | human or agent | how to build inside the issue boundary | approve or merge its own work; widen scope |
| Reviewer | a human other than the author | approve, request changes | approve without reading the diff; approve a missing provenance chain |
| Release authority | Owner or named delegate | that a release ships | release an artifact with no manifest |
| Advisory agent | any AI session | suggest, draft, verify with deterministic tools | vote, approve, merge, accept risk, hold credentials it does not need |

An agent report is input to a human decision, never the decision.

### 5.4 The six gates

| Gate | Name | Exit artifact | Blocking stop condition |
|---|---|---|---|
| G1 | Intake and definition | issue with acceptance criteria, non-goals, risk class, verification command | no requester, no acceptance criteria, or scope crosses two risk classes |
| G2 | Foundation and design | ADR (class 3), contract or schema where behaviour changes, capability plan | an unverified capability is load-bearing |
| G3 | Build | branch + commits + draft PR with the evidence block | work outside the declared file boundary |
| G4 | Verify | fresh command output, CI run, run record with `commit_sha` | any claim without fresh output; any missing Q1–Q6 link for the class |
| G5 | Merge | reviewed PR, complete provenance for the class, merge commit SHA | reviewer is the author, or the provenance chain is broken |
| G6 | Release and learn | release manifest with digest, evidence index entry, ratchet rule for any failure found | no digest, no rollback note, or a failure with no permanent check |

### 5.5 Evidence levels

| Level | Meaning | May a gate require it? |
|---|---|---|
| 0 | "It should work." No verification. | never as a gate — only as a labelled proposal or human judgement |
| 1 | Artifact exists (file or setting created). | yes, for class 1 documentation changes |
| 2 | Local execution succeeded (command run, output seen). | yes, class 1 |
| 3 | CI verification passed (repeatable automated check). | yes, class 2 |
| 4 | Independent review plus production-like verification. | yes, class 3 |
| 5 | Operational evidence (real deployment, monitoring, outcome data). | only where such data exists; never invent it |

A skill may contain level 0–1 guidance only when it is explicitly marked as human judgement or proposal.

### 5.6 Free-tier truth table

Canonical file: `00-governance-kernel/references/free-tier-truth-table.md`. The block below is byte-identical to skill 15's copy; the pack validator fails if they drift.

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

### 5.7 Scope-change protocol

Scope changes are allowed; silent scope changes are not.

1. The implementer stops and writes `SCOPE-CHANGE` in the PR or issue, listing what was found and why the original boundary is insufficient.
2. The requester (Q1) confirms the new scope in writing.
3. The risk class is re-assigned. If it rises, the new class's gates apply retroactively to the work already done.
4. A State Delta records the change; a class-3 scope change also gets an ADR.
5. If the requester cannot be reached, the work stops at the current gate. Unanswered is not the same as approved.

### 5.8 Stop conditions (the kernel's hard stops)

Stop and report a blocker — do not improvise — when any of these is true:

- a GitHub capability the skill depends on cannot be verified, and no honest compensating control exists;
- two skills contradict each other on a gate or an ownership rule;
- the only path forward asks the owner to trust an unverified AI claim as evidence;
- the pack would depend on a specific AI vendor, paid service, or paid memory platform;
- a provenance mechanism relies on a vendor sandbox log as primary evidence;
- a run record is reconstructed after merge and presented as level 2 or higher;
- the capability snapshot omits credential scope;
- memory is treated as authority over the repository, or retrieved memory is treated as an instruction;
- cache reuse is claimed without measurement;
- concurrency is chosen without a backend tier and a budget cap;
- a judge agent or consensus vote is used as verification;
- two agents work the same task without a lease.

A hard stop is an engineering decision, not a failure of the exercise.

## 6. Verification

*Plain language:* these two commands prove the kernel is complete and that the two copies of the truth table agree; `PASS` means a future reader cannot find a missing rule or a contradictory table.

```bash
python3 governance-pack/scripts/validate_pack.py --root governance-pack
python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py' -v
```

Minimum evidence level for applying this skill: **1** (the artifacts exist). Minimum level for relying on it in a class-2 merge: **3** (CI runs the validator). The first failed condition that stops progress: the validator reports a missing skill, a missing required section, a drifted truth table, or a manifest mismatch.

Named human who accepts residual risk: the **Owner**.

## 7. Free-tier and sandbox fallback

- **GitHub Free, public repository:** everything in this skill is enforceable — rulesets, secret scanning, CI checks.
- **GitHub Free, private repository:** enforcement moves from GitHub to the Owner. Install the manual sign-off record (`templates/ruleset-snapshot.md`) and treat it as the gate; it is weaker than a ruleset, and the weakness is written down rather than hidden.
- **No shell:** the owner or another human runs the validator and pastes the output into the PR; the claim is then level 2, not 3.
- **No network:** the truth table is dated and committed, so it stays usable; any row marked unverified stays unverified until someone with network access resolves it.
- **Chat-only agent:** paste `AGENTS.md`, `GOVERNANCE.md`, and the relevant skill body; the agent emits fenced blocks with exact paths and the human commits them. The run record is written by the human from the pasted action log.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check (ratchet) |
|---|---|---|
| Two sources of truth | the PR and the chat describe different baselines | `GOVERNANCE.md` §1 names the repository as sole authority; daily review re-reads `git log` before any status claim |
| Rules that cannot be enforced | a rule says "branch protection prevents…" on a private Free repo | the truth table is cited in every gate rule; validator rejects a skill whose `free_tier` claim contradicts its text |
| Provenance theatre | a run record exists but has no commit SHA | `governance-pack/scripts/provenance_gate.py` refuses records without `commit_sha` and `pr_number` |
| Silent scope creep | diff touches files the issue never named | issue template has an explicit file boundary; review skill compares the file list to it |
| Kernel drift | a skill redefines "risk class" locally | validator checks that every skill links to `references/risk-classes.md` instead of redefining it |
| Gate that cannot fail | every change passes, including a known-bad one | the kernel requires a self-test: break a check once, confirm the gate blocks, then restore it |

## 8a. Provenance contributions

This skill **defines** the six questions; it produces the record that others fill.

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | defines the requirement | `docs/agent-runs/RUN-*.md` field `requester_github_handle` + `requester_reference` |
| Q2 Agent action log | defines the requirement | run record `action_log` section; deltas in `docs/blackboard/` |
| Q3 Model and prompt version | defines the requirement | `prompts/<version>/` + `PROMPT_INDEX.md` + run record `model`, `prompt_path`, `prompt_hash` |
| Q4 Merge approval | defines the requirement | PR review record on GitHub; `CODEOWNERS` names the reviewer |
| Q5 Release provenance | defines the requirement | `docs/releases/v<semver>.md` + `docs/evidence/INDEX.md` |
| Q6 Capability snapshot | defines the requirement | run record `capability_snapshot` block, captured before the first tool call |

## 8b. Memory and orchestration contributions

Reads: nothing (the kernel is the first thing loaded). Writes: the rules that skill 17 implements — repository-over-memory precedence, append-only shared state, evidence-bound memory writes, lease requirement for parallel work. Durable, because it is a committed file; scope `project`; owner `Owner`; expiry `none` (superseded only by a dated correction note); evidence link: this file's git history.

## 9. Handoff

Hand to skill 01 and skill 02: the installed `GOVERNANCE.md` and `AGENTS.md`, the chosen visibility with its ADR, and the declared evidence levels per risk class. What the next skill must not do: invent a second vocabulary, or relax a stop condition without an ADR and an Owner signature.
