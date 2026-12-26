# State Artifacts and the Provenance Join

The pack keeps project truth in files, not in conversations. This page is the single list of those files: who writes each one, which gate reads it, and which provenance question it answers.

## 1. The artifact list

| Path | Written by | Read at | Purpose | Provenance |
|---|---|---|---|---|
| `AGENTS.md` | Owner (class 3 change) | every session start | standing agent contract: boundaries, commands, evidence requirements | Q6 baseline |
| `GOVERNANCE.md` | Owner (class 3 change) | every gate | operating model, gate owners, stop conditions, risk classes | control definition |
| `SCOPE.md` | Owner + definition gate | G1, G5 | what is in scope now, and what is explicitly not | Q1 context |
| `SYSTEM_CHARTER.md` (`docs/prefix/`) | Owner | every agent turn | immutable prefix tier 1: role, boundaries, evidence law | Q6 |
| `TOOL_SCHEMA.json` (`docs/prefix/`) | Owner | every agent turn | immutable prefix tier 2: the tools the agent may call | Q6 |
| `PROBLEM_SPEC.md` (`docs/prefix/`) | Definition gate | every agent turn | immutable prefix tier 3: the problem, frozen for the run | Q1 |
| `docs/decisions/ADR-NNNN-*.md` | definition/design gate | G2–G6 | consequential decisions, alternatives, reconsideration triggers | Q1, Q3 |
| `docs/agent-runs/RUN-*.md` | the agent, before the PR is opened | G4–G6 | the run record: requester, actions, model, prompt hash, commit join | Q1, Q2, Q3, Q6 |
| `docs/blackboard/` | every agent, append-only | before claiming work | state deltas and task leases | Q2 |
| `docs/blackboard/leases/LEASE-*.yaml` | claiming agent | before claiming work | prevents two agents doing the same task | Q2 |
| `prompts/<version>/*` + `PROMPT_INDEX.md` | prompt author | G4–G5 | versioned prompts and their content hashes | Q3 |
| `docs/releases/v<semver>.md` | release authority | G6 | tag, artifact digest, commit SHA, ruleset snapshot, SBOM reference | Q5 |
| `docs/evidence/INDEX.md` | every gate | G6, weekly review | the index that joins a release to its gate evidence | Q5 |
| `memory/` | memory owner | task start | memory contract, schema, scopes; **never** the authority | index only |
| `.github/` | Owner | every PR | templates, workflows, CODEOWNERS, ruleset export | Q4, Q6 |

## 2. The join key

Everything joins on the **commit SHA**.

```
issue (Q1 requester)
   └─ run record  commit_sha: <sha> , pr_number: <n>
        ├─ prompt_path + prompt_hash  (Q3)
        ├─ capability_snapshot        (Q6)
        └─ action_log                 (Q2)
              └─ PR #n  review approval (Q4)
                    └─ merge commit <sha>
                          └─ release manifest v<semver>  (Q5)
                                └─ artifact digest
```

Rules:

- A run record without a `commit_sha` is a draft, not evidence. It may not be cited in a PR body.
- A run record whose `commit_sha` is not an ancestor of the merge commit is stale. Regenerate or re-run.
- The record normally travels inside the change it describes, so its `commit_sha` names the implementation commit, not the head — a commit cannot contain its own hash. `provenance_gate.py` proves the ancestry with git rather than assuming equality.
- A release manifest without an artifact digest is a note, not provenance.
- If two run records claim the same `commit_sha` for the same task, the later one must say what superseded the earlier one.

## 3. What is never a state artifact

- Chat history, vendor-side memory, agent scratchpads, and CI logs are **supporting** evidence only. They expire, change, or disappear when the vendor changes its product.
- Screenshots without a command and an exit code are illustrations, not verification.
- "It works on my machine" is a claim at evidence level 0.

## 4. Minimum viable set

A repository can start with five files and still be honest: `AGENTS.md`, `GOVERNANCE.md`, `docs/agent-runs/` with one record per agent-assisted merge, `prompts/` with `PROMPT_INDEX.md`, and `docs/blackboard/README.md`. Everything else in the table is added when the change class first requires it (skill 15 has the staged path).
