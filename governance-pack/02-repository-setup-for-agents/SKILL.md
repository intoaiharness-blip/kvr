---
name: 02-repository-setup-for-agents
description: "Repository setup: the files an agent needs, where provenance and orchestration write, and the clean-checkout test."
license: MIT
version: "1.7.1"
triggers:
  - new repository
  - adopting an existing repository
  - an agent reconstructed project state from conversation
  - repository settings review
inputs:
  - the installed kernel files (00)
  - the project's real install/test commands
outputs:
  - AGENTS.md, README.md, CONTRIBUTING.md, SECURITY.md, CODEOWNERS, .github/
  - docs/agent-runs, docs/blackboard, docs/releases, docs/evidence, docs/decisions, prompts/, memory/
  - a recorded clean-checkout result
requires:
  - 00-governance-kernel
  - 01-agent-ready-engineering-culture
free_tier: full
min_evidence_level: 2
---

# Repository Setup for Agents

## 1. Purpose

This skill makes one thing true: **a clone is enough.** Anyone — human or agent — can clone the repository, install it, run its checks, identify the current baseline, and find where evidence goes. It also fixes the folder contract that skills 05, 06 and 16 depend on, so evidence has a home before it is needed.

## 2. When to use

Use it when creating a repository, adopting one, or when an agent had to be told something the repository should have said.

**Do not use this skill to** design the product structure (skills 03/05), or to configure branch protection (skill 07). Do not add folders "for later" — each folder in the contract has a named reader.

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| R1 | What is the one command that installs, and the one that tests? | whatever the project already uses, written verbatim in `AGENTS.md` | Owner | `AGENTS.md` §Commands lists both, and they exit 0 on a clean clone |
| R2 | Where does evidence live? | `docs/agent-runs/`, `docs/blackboard/`, `docs/releases/`, `docs/evidence/`, `prompts/` | Owner | folders exist with a `README.md` or `.gitkeep` |
| R3 | What may an agent read but not write? | `GOVERNANCE.md`, `.github/`, `docs/releases/`, `main` | Owner | `CODEOWNERS` names the Owner for those paths |
| R4 | Which settings are enforced by GitHub, and which by the Owner? | enforced where the plan allows; manual sign-off where it does not | Owner | the next ADR in `docs/decisions/` records plan + visibility + date, and `docs/evidence/ruleset-snapshot.md` holds the verified settings |

## 4. Procedure

1. **Create the file skeleton.** Copy from `templates/`: `AGENTS.md`, `GOVERNANCE.md`, `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODEOWNERS`, `pull-request-template.md` → `.github/pull_request_template.md`, `task.yml` → `.github/ISSUE_TEMPLATE/task.yml`, `evidence-INDEX.md` → `docs/evidence/INDEX.md`, `blackboard-README.md` → `docs/blackboard/README.md`.
   *Plain language:* you are putting the standard files in place so both people and agents know where to look. Success looks like nine files at their standard paths with no placeholders left.
   *Check:* `for f in AGENTS.md GOVERNANCE.md README.md CONTRIBUTING.md SECURITY.md CODEOWNERS; do test -f "$f" || echo "MISSING $f"; done`

2. **Create the evidence and orchestration folders.** `docs/agent-runs/`, `docs/blackboard/leases/`, `docs/releases/`, `docs/evidence/`, `docs/decisions/`, `docs/prefix/`, `prompts/<yyyy-mm>/`, `memory/`. The two folders with a named reader contract get a `README.md` (`docs/blackboard/README.md` from `templates/blackboard-README.md`, `memory/README.md` from the pack's memory folder); the rest are empty evidence homes until their first record, marked with `.gitkeep` where the tool needs it. Empty decorated folders are theatre (see §8).
   *Plain language:* each drawer exists before anything needs filing, and the two with standing rules carry them in place. Success is every folder present and both READMEs in place.
   *Check:* `for d in docs/agent-runs docs/blackboard/deltas docs/blackboard/leases docs/releases docs/evidence docs/decisions docs/prefix prompts memory; do test -d "$d" || echo "MISSING $d"; done` prints nothing, and `find docs prompts memory -maxdepth 2 -name README.md | wc -l` is at least 2.

3. **Fill `AGENTS.md` with the six mandatory blocks:** purpose, architecture map, authoritative files (and their precedence), prohibited operations, exact commands, completion-evidence requirements.
   *Plain language:* this is the note you would give a new engineer on day one. Success is that all six headings exist and none is empty.
   *Check:* `grep -c "^## " AGENTS.md` is at least 6 and `grep -n "TODO\|<" AGENTS.md` shows no leftover placeholder.

4. **Copy the immutable prefix artifacts.** `docs/prefix/SYSTEM_CHARTER.md`, `docs/prefix/TOOL_SCHEMA.json`, `docs/prefix/PROBLEM_SPEC.md` from `templates/`. These are the tokens an orchestrator places at the front of every agent context and never rewrites (skill 17).
   *Check:* `python3 -m json.tool docs/prefix/TOOL_SCHEMA.json > /dev/null && echo "PASS: valid JSON"`.

5. **Set the repository settings that matter.** Default branch `main`; merge commits allowed, squash only if you accept that the provenance chain closes at the pull request (skill 16); auto-delete head branches; Actions default token permissions read-only; allow Actions to create and approve pull requests **off**; Dependabot alerts on; secret scanning on where the plan provides it.
   *Plain language:* these are the switches that stop an agent from merging its own work. Success is every switch matching the list.
   *Check:* screenshot or record the settings page in `docs/evidence/INDEX.md` with the date (an evidence entry, not a claim).

6. **Run the clean-checkout test.** In a fresh directory: `git clone <url> fresh && cd fresh` then run install and test exactly as written in `AGENTS.md`.
   *Plain language:* you are proving the repository works for someone who was not there when it was built. Success is the test command exiting 0 in the fresh clone.
   *Check:* paste the commands and exit codes into `docs/evidence/INDEX.md`.

7. **Record the baseline.** Write the current commit SHA and the passing check names at the top of `README.md` under "Baseline". Update it whenever the checks change.
   *Check:* `git rev-parse --short HEAD` matches the SHA written in `README.md`.

## 5. GitHub mechanics

```
/
├── AGENTS.md              # agent contract (<= 150 lines; link out for depth)
├── GOVERNANCE.md          # operating model, gates, ratchet log
├── README.md              # reading order + baseline + how to run
├── CONTRIBUTING.md        # how a human contributes
├── SECURITY.md            # how to report a vulnerability
├── SCOPE.md               # in scope / out of scope, dated
├── CODEOWNERS             # who must review which paths
├── .github/
│   ├── pull_request_template.md
│   ├── ISSUE_TEMPLATE/task.yml
│   └── workflows/ci.yml
├── docs/
│   ├── prefix/{SYSTEM_CHARTER.md,TOOL_SCHEMA.json,PROBLEM_SPEC.md}
│   ├── decisions/ADR-NNNN-*.md
│   ├── agent-runs/RUN-*.md
│   ├── blackboard/{README.md,deltas/,leases/}
│   ├── releases/v<semver>.md
│   └── evidence/INDEX.md
├── prompts/
│   ├── PROMPT_INDEX.md
│   └── <yyyy-mm>/<task>-<version>.md
├── memory/{README.md,CONTRACT.md,schema.json}
└── src/ or the project's own layout
```

Settings that matter, and why: default branch protection (skill 07), a merge strategy that keeps the join resolvable on `main` (merge commits if you join by ancestry; squash and rebase discard the cited SHAs), auto-delete of head branches (prevents zombie branches), read-only default `GITHUB_TOKEN` (limits blast radius), Actions forbidden from approving PRs (blocks self-approval), Dependabot alerts (free on all plans).

## 6. Verification

*Plain language:* these commands prove the layout exists; the first one prints every missing required file.

```bash
python3 governance-pack/scripts/validate_pack.py --root governance-pack
for f in AGENTS.md GOVERNANCE.md README.md CONTRIBUTING.md SECURITY.md CODEOWNERS .github/pull_request_template.md; do test -e "$f" || echo "MISSING $f"; done
```

Minimum evidence level: **2** (a clean clone ran the test command). First failed condition: a missing required file, or a clean clone that cannot run the test command as written.

Named human who accepts residual risk: the **Owner**.

## 7. Free-tier and sandbox fallback

- **Free, private repository:** settings still apply; branch protection does not. Record the manual gate in `docs/evidence/INDEX.md`.
- **No shell:** the human runs the two commands and pastes the output into `docs/evidence/INDEX.md`; the claim becomes level 2 only after that paste.
- **No file write:** the agent emits fenced blocks with exact paths; the human saves them and commits. The run record notes `write_mode: human-applied`.
- **Monorepo or unusual layout:** keep the evidence folders at the root regardless of source layout; the join key lives with the evidence, not with the source tree.

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Missing state file | an agent asks "what should I work on?" after a restart | the daily review's first step is `git log` + open issues; a missing answer becomes a new folder README |
| Evidence has no home | run records scattered in PR comments | `docs/agent-runs/` exists and the PR template links to it |
| Commands drift | `AGENTS.md` says `npm test`, reality is `pnpm test` | `README.md` baseline lists the exact commands; a mismatch is a class-1 fix |
| Template rot | PR template asks for fields nobody fills | quarterly review of merged PRs; any empty mandated field is removed or enforced in CI |
| Folder theatre | empty folders nobody reads | every folder README names its reader; unused folders are deleted, not decorated |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | no (skill 03) | — |
| Q2 Agent action log | no (skill 08) | — |
| Q3 Model and prompt version | yes (structure) | `prompts/` + `PROMPT_INDEX.md` exist and are indexed |
| Q4 Merge approval | yes (structure) | `CODEOWNERS` + PR template review fields |
| Q5 Release provenance | yes (structure) | `docs/releases/` + `docs/evidence/INDEX.md` |
| Q6 Capability snapshot | yes (structure) | `docs/prefix/TOOL_SCHEMA.json` defines the tools that the snapshot records |

## 8b. Memory and orchestration contributions

Reads: the kernel's artifact list. Writes: `docs/prefix/` (immutable prefix artifacts, durable, scope `project`, no expiry) and `memory/README.md` (configuration only). This skill never writes memory content; it creates the place where memory policy is declared.

## 9. Handoff

Hand to skill 03: a repository with a place for every artifact and a working clean clone. The next skill fills the intake gate that produces Q1.
