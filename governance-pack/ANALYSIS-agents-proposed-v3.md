# Deep analysis: `.agents-proposed/` v3 → this pack v1.2.0

This document records what was inspected in the earlier scaffold, what was kept, what was rejected, and why. It is written so that a reader can disagree with a decision and see exactly what it was based on.

## 1. What was inspected, and how

| Item | Detail |
|---|---|
| Source | `agents-proposed.zip` at the repository root (the only tracked file at the time of analysis). **Update (v1.7.0): the blob was removed from the tree** — sha256 `1efe411711873ab793da0c64e6642e7c8dc1b3799bf10a92aac785ecdedeea00`, 171,839 bytes, 76 files; no secret-shaped strings were found in its contents when it was removed. Recover it with `git show a37d31f:agents-proposed.zip`. A governance pack whose own checks cannot read a committed binary has a dark spot by definition; the derivation record is this file, not the blob. |
| Size | 4,954 lines across 76 files |
| Contents | 17 skills (`.agents/skills/*/SKILL.md`), 11 canonical roles, 11 generated agent adapters, 5 opt-in Tier 2–3 templates, 4 stdlib scripts (1,458 lines), a design spec (271 lines), an implementation plan (414 lines), and 12 root governance documents |
| Method | extracted to a temporary directory, every skill and role read in full, scripts read and executed, root documents read |

Executed against the extracted copy on 2026-12-25 (no changes made to the source):

| Command | Result | Reading |
|---|---|---|
| `python3 scripts/validate_skills.py --root .` | **exit 1** — `ERROR: README.md: broken relative link '.github/agents/'` | the pack, as shipped in the zip, does not pass its own headline validator |
| `python3 -m unittest discover -s scripts -p 'test_*.py'` | **OK** | the negative-control suite works in isolation |
| `python3 scripts/sync_agents.py --root . --check` | **fail** — `Missing .github/agents/*.agent.md` (11 files) | the parity check fails because generated adapters are absent from the archive |
| `python3 scripts/sync_stacks.py --root . --check` | **fail** — `stack-manifest.json is out of sync` | the stack detector fails closed on a clean extraction |

**Conclusion used in this pack:** a governance pack must ship green on its own checks. The failures above are not deep design flaws — they are packaging and drift — but a reader who runs the advertised first command and sees a red result learns to distrust the rest of the file. The new pack therefore ships a validator, a negative-control suite, and a worked example that all pass, and both are run in §6 of the kernel.

Limits of this analysis, stated plainly: I read the baseline's Markdown and Python; I did not evaluate it against a live repository, did not run its CI, and did not test its multi-harness generation against the harnesses it targets. Claims about those are therefore about content and self-consistency only.

## 2. What the earlier pack does well (and where it now lives)

| Strength | Why it matters | Where it went |
|---|---|---|
| Three-class data wall (`GREEN`/`YELLOW`/`RED`) with a hard floor on secrets | the single most useful safety idea in the pack; it prevents the most common zero-budget accident | `AGENTS.md` §Data wall, skill 01, skill 12 |
| Risk-tier gate matrix with an explicit "do not spam Tier 0–1 with artifacts" rule | keeps ceremony proportional; without it, governance dies on a typo fix | became risk classes 1–3 + `references/risk-classes.md` |
| Autonomy slider and a written `RISK_ACCEPTED` override with a hard safety floor | gives an escape hatch that leaves a record | `GOVERNANCE.md` §Emergency path, skill 07 |
| "Author ≠ Reviewer", with the reviewer in a fresh session | the cheapest integrity control available | skills 10 and 11, plus `require_last_push_approval` |
| Universal alignment signals `UA` / `FA` / `DC` | names the three ways an agent misleads without lying | folded into skill 10's checklist and the report shape |
| Runtime profiles and the four-tier immutable→mutable prefix | sophisticated, and correct: prefix stability is the main cost lever | skill 17 §Immutable prefix, `docs/prefix/` |
| Compact State Delta instead of transcripts; "no conversational judge agents" | prevents both context bloat and false certainty | skill 17 §Deltas, §Deterministic verification |
| `doc-grounding` with `[UNVERIFIED_OFFLINE]` | refuses to invent APIs, and labels the gap instead | skill 01/02 checks, skill 15 ceiling rules |
| `verification-before-completion` (fresh output or no claim) | the honest core of the whole enterprise | the universal rule in the kernel, `AGENTS.md` §Completion evidence |
| Validators that can fail (negative controls), fail-closed stack detection | governance as code, not prose | `scripts/validate_pack.py`, `provenance_gate.py`, `check_blackboard.py`, 24 negative-control tests |
| 24-hour exit test (vendor swap without loss) | the right anti-lock-in contract | skill 15, plus "the committed record is primary" in skill 16 |

## 3. Gaps against v1.2, and how each is closed

| Gap | Evidence in the baseline | Closure in this pack | Residual risk |
|---|---|---|---|
| No provenance chain | no run records, no commit join, no capability snapshot anywhere; §6 "Audit Trail" means changelog + provenance of upstream skills | skills 08 and 16; `templates/run-record.md`; `provenance_gate.py`; Q1–Q6 in every skill's §8a | a human can still fill a record carelessly; the gate checks presence and joins, not truthfulness |
| Prompts not versioned | prompts appear only as "the prompt" in `HANDOFF.md`; no register, no hash | `prompts/PROMPT_INDEX.md`, `templates/prompt-template.md`, hash check in CI | prompt edits outside the register are only caught if CI runs |
| No capability snapshot | roles carry `copilot_tools` / `agy_tools`, which describe intent, not reach | `TOOL_SCHEMA.json` + mandatory `credential_scope` captured before the run | nothing verifies the capture happened before the run; `captured_at` is self-reported |
| Memory is a paragraph, not a contract | `contracts-and-state` §4 and `execution-physics` mention memory boundaries in passing | `memory/CONTRACT.md`, `memory/schema.json`, skill 17 §Memory contract | no enforcement of the expiry policy unless a validator is extended |
| No task leases | nothing prevents two agents or two sessions from working the same task | `templates/task-lease.yaml`, `check_blackboard.py` duplicate-key detection | a lease only helps if agents read the folder first |
| No GitHub collaboration skills | no skill covers issues, PRs, Actions, branch protection, agentic workflows, human review, or metrics — the pack is methodology-first | skills 03, 05, 06, 07, 09, 11, 14 added | these are the skills most likely to need project-specific tuning |
| Free-tier facts buried and partly wrong | limits live in a dated `PROVIDER-APPENDIX.md`, not in the gates; no statement of what a private Free repo cannot enforce | `references/free-tier-truth-table.md`, inlined and drift-checked in skills 00 and 15 | the table itself ages; it carries a date and a 180-day re-verify |
| Enforcement assumed rather than stated | `GOVERNANCE.md` §6 lists rulesets and secret scanning as an "Owner UI checklist", implying they exist on every plan | skill 07's four-situation table; `templates/ruleset-snapshot.md` for plans without enforcement | manual gate records are weaker than rulesets, and say so |
| Validation of the pack, not of the work | the validator checks skill prose, role permissions, and SHA pinning — nothing about a change's evidence | `provenance_gate.py` runs per pull request; `check_blackboard.py` runs per push | CI can be disabled by someone with admin rights; the incident rule is the compensating control |
| Vendor-shaped tooling inside a "vendor-neutral" pack | `sync_agents.py` generates `.github/agents/*.agent.md` and `.agents/agents/*.md` for two specific harnesses; roles carry harness-specific YAML keys | generation dropped; skills are plain `SKILL.md`; harness adapters are the reader's choice | readers lose the convenience of pre-generated adapters |
| Three copies of every role | canonical `.agents/roles/` + two generated sets, kept in sync by a script | one skill per capability, no duplicated role files | the pack has no per-role file; role behaviour is expressed as instructions inside skills 08/10/11 |
| No pack manifest | no machine-readable index of skills, dependencies, or claims | `manifest.json` with 18 skills, `requires` graph, `join_key`, free-tier truth, sandbox matrix | the manifest is only as good as the validator that checks it — which exists |
| Metrics undefined | `evals-and-improvement` covers product evals, not delivery flow | skill 14 with five delivery and three orchestration metrics, each tied to a decision | small projects will have thin samples; `n=` is required |

## 4. Factual corrections

The v1.2 specification draft contains platform claims that do not match the current official documentation. This pack states the verified position and keeps the underlying policy.

| Claim in the draft | Verified position (2026-12-25) | Source |
|---|---|---|
| "GitHub Actions minutes: 2,000 minutes/month, then blocked" on Free | GitHub Free includes **$12 USD of compute usage per month**; usage is priced and metered in dollars, not a minutes allowance. Public repositories' standard runners are free and do not draw it down | `docs.github.com/en/billing/concepts/product-billing/github-actions`, `docs.github.com/en/get-started/learning-about-github/githubs-plans`, `docs.github.com/en/actions/reference/limits` |
| "Secret scanning: available on public repos; availability depends on plan" | public repositories: automatic and free. Organization-owned private repositories: only with GitHub Secret Protection (Team/Enterprise). User-owned private: not available on Free | `docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning` |
| "CodeQL: availability depends on plan and visibility" | public repositories: available. Organization repositories: Team/Enterprise with GitHub Code Security. A personal private repository: not available | `docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning` |
| "Environments and deployment approvals: available" | deployment protection rules are listed for **public** repositories on Free; treat private Free as unavailable and use a manual release sign-off | `docs.github.com/en/get-started/learning-about-github/githubs-plans` |
| "Actions log retention: 90 days default, up to 400 configurable" | the retention window is configurable in *Settings → Actions → General*; the exact default was **not verified** in this analysis, so the pack marks it unverified and names the settings page | resolution step recorded in the truth table |
| `mem0ai/mem0` as reference prior art | Apache-2.0 confirmed; it documents multi-level user/session/agent state and a 2026 change to single-pass ADD-only extraction, with proprietary optimisations in the managed platform | GitHub API + repository README, 2026-12-25 |

The pattern is deliberate: where a number could not be verified, the pack says so and gives the one page that resolves it. A governance pack that guesses at platform limits teaches its readers to guess.

## 5. What was deliberately dropped

| Dropped | Why | What replaces it |
|---|---|---|
| Dual-harness adapter generation (`sync_agents.py`) | it hard-codes two vendors into a vendor-neutral pack and creates three copies of the same rules; drift between copies is a permanent maintenance tax | one `SKILL.md` per capability; a harness adapter is a five-line pointer file the reader writes if they want one |
| 11 role files × 3 copies | roles were the pack's largest surface and its least enforceable one: an agent can ignore a role file, but it cannot ignore a merged record | role behaviour expressed as procedure inside skills 08/10/11, with the enforcement moved to records and gates |
| `G0`–`G6` gates with 16 lens codes | accurate but expensive to learn; the lens codes added vocabulary without adding a check | six gates, each with one exit artifact and one stop condition |
| `ADOPTION-LEVELS.md` (L0/L1/L2) | it duplicated the risk-tier matrix with a second scale | risk classes 1–3 plus skill 15's three installation paths |
| `PROVIDER-APPENDIX.md` | a dated list of provider quirks goes stale fastest of all | the capability matrix in skill 15, which describes *capabilities* rather than vendors, plus `cache_reuse: unverified` |
| `stack-manifest.json` + `sync_stacks.py` | useful in a multi-language repo, irrelevant to a governance pack, and it failed its own check on a clean extraction | a one-line dependency-governance rule in skill 12; the reader can add their own scanner |
| Vendored upstream skills (verbatim MIT files) | copying carries someone else's assumptions, and the licence bookkeeping outweighed the benefit at this size | patterns borrowed and rewritten; attribution in `PROVENANCE.md` |

## 6. Skill mapping

| Earlier skill | Destination |
|---|---|
| `skill-bootstrap` | kernel §3 procedure step 1–2 and `AGENTS.md` §Mandatory session start |
| `execution-physics` | skill 17 (prefix law, deltas, compaction, tiered concurrency) |
| `architecture-economics` | skill 02 foundation decisions + skill 12 threat note |
| `contracts-and-state` | skill 03 (definition) + skill 12 (memory boundaries) |
| `doc-grounding` | skill 15 (verification ceiling) + kernel universal rule |
| `evals-and-improvement` | skill 14 (delivery metrics) + skill 13 (weekly learning loop) |
| `verification-before-completion` | kernel universal rule + skill 10 step 2 + `AGENTS.md` §Completion evidence |
| `code-review` | skills 10 and 11 |
| `systematic-debugging` | skill 13 (first failed gate) + skill 14 (rework) |
| `executing-plans`, `tdd` | skill 04 (small branch, one change) + skill 05 (split rule) |
| `handoff` | `docs/status/` daily note + skill 13 |
| `grill-me` | skill 03 (requester restatement) |
| `wait-what` | skill 03 (verbatim request field) |
| `ops-and-release` | skill 16 (release manifest, digests) + skill 12 (blockers) |
| `ship-pipeline` | the kernel's gate table |
| `repo-governance` | the kernel itself |

## 7. Design decisions worth flagging

1. **Risk class belongs to the change, not the template.** The earlier tiers described task sizes; classes describe blast radius. A one-line auth change is class 3, and the pack says so.
2. **Every skill must produce or verify a provenance question.** Skills that only advise were merged or dropped, which is why there are 18 and not 25.
3. **Evidence levels are attached to gates, not to enthusiasm.** Class 1 needs level 2; class 3 needs level 4. A claim above the available ceiling is a defect, not a stretch.
4. **The validator checks the pack; the gate checks the work.** The earlier pack validated its own prose. Both are needed, and they are now separate scripts with separate failure modes.
5. **The truth table is duplicated on purpose and drift-checked.** Three copies exist because readers meet the table in three places; one hash comparison keeps them honest.

## 8. What this analysis cannot tell you

- Whether the earlier pack's methodology produced good software in practice. No outcome data was available.
- Whether this pack's stricter gates are worth their cost at your project's size. That is measurable with skill 14, and it should be measured rather than assumed.
- Whether any specific AI provider currently supports the orchestration features assumed in skill 17 — the skill states the tier and the fallback rather than assuming support.

## 9. How to re-check this analysis

```bash
# the earlier pack's own checks, on the archived zip
unzip -q agents-proposed.zip -d /tmp/baseline
python3 /tmp/baseline/.agents-proposed/scripts/validate_skills.py --root /tmp/baseline/.agents-proposed   # exit 1
python3 /tmp/baseline/.agents-proposed/scripts/sync_agents.py --root /tmp/baseline/.agents-proposed --check # missing adapters

# this pack's checks
python3 governance-pack/scripts/validate_pack.py --root governance-pack
python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py'
```
