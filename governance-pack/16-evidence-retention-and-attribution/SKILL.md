---
name: 16-evidence-retention-and-attribution
description: "Evidence: run records, prompt hashes, release manifests, the evidence index, and retention that outlives the vendor."
license: MIT
version: "1.7.1"
triggers:
  - creating the first run record
  - releasing anything
  - an audit question ("who approved this, with which prompt?")
  - switching AI provider
inputs:
  - the run records from skill 08
  - the release artifacts and their digests
outputs:
  - docs/agent-runs/RUN-*.md records joined to commits
  - prompts/ with PROMPT_INDEX.md and hashes
  - docs/releases/v<semver>.md and docs/evidence/INDEX.md
requires:
  - 05-pull-requests-as-collaboration
  - 08-ai-coding-agents-in-the-loop
free_tier: full
min_evidence_level: 3
---

# Evidence Retention and Attribution

## 1. Purpose

This skill makes one thing true: **any merged change can be explained from the repository alone, by someone who was not there, after the AI vendor's logs are gone.** It implements the Six-Question Provenance Test as concrete files, defines retention, and states which evidence is primary and which is merely supporting.

## 2. When to use

Use it when creating the first run record, before every release, when switching providers, and when any audit question is asked.

**Do not use this skill to** collect everything "just in case". Retention with no rule becomes a privacy problem and a repository nobody can clone quickly.

## 3. Foundation decisions

| # | Question | Safe default | Owner | Evidence |
|---|---|---|---|---|
| P1 | Which questions must resolve for which class? | class 1: Q1/Q2/Q4 (+Q3/Q6 if an agent ran); class 2: Q1–Q4, Q6; class 3: Q1–Q6 | Owner | `references/risk-classes.md` in the kernel |
| P2 | Where is the primary record? | the committed run record | Owner | `docs/agent-runs/RUN-*.md` |
| P3 | What is retained, and for how long? | run records and release manifests forever; deltas 90 days then summarised; raw transcripts never | Owner | the Retention section of `docs/evidence/INDEX.md` |
| P4 | What may be excluded for privacy? | personal data, secrets, and full third-party content; keep the hash, drop the payload | Owner | retention file lists exclusions |
| P5 | How are prompts versioned? | one file per version, immutable, indexed by hash | Owner | `prompts/PROMPT_INDEX.md` |

## 4. Procedure

1. **Create the run record from the template, before the PR is opened.** Required frontmatter: `run_id`, `requester_github_handle`, `requester_reference`, `model`, `model_version`, `prompt_path`, `prompt_hash`, `commit_sha`, `pr_number`, `risk_class`.
   *Plain language:* this is the receipt. Success is a record whose commit SHA names a commit inside this change — the head, or an ancestor of it. (A record committed with the change cannot contain the head's own hash, so ancestry, not equality, is the join.)
   *Check:* `python3 governance-pack/scripts/provenance_gate.py --root . --pr <n> --commit-sha <sha>` exits 0.

2. **Record the action log as a compact list, not a transcript.** Files read, tools called, commands run, outputs (exit codes and result counts). No chain-of-thought, no full file dumps.
   *Check:* every claim in the PR's evidence block has a matching action-log line.

3. **Register the prompt.** Copy `templates/prompt-template.md` to `prompts/<yyyy-mm>/<task>-<version>.md`, add a row to `PROMPT_INDEX.md` with path, sha256, purpose, and date. A prompt change is a new file and a new version — never an edit to an existing version.
   *Plain language:* prompts are code; changing one silently means last week's merge can no longer be explained.
   *Check:* `sha256sum prompts/2026-12/impl-0001.md` equals the index row and the run record.

4. **Capture the capability snapshot at run time, including credential reach.** `tools`, `credential_scope`, `network`, `filesystem`, `write_targets`, `captured_at`. Reconstructed snapshots are labelled `reconstructed: true` and graded level 0.
   *Check:* `credential_scope` present; `captured_at` earlier than the first action-log timestamp.

5. **Write the release manifest before announcing the release.** `templates/release-manifest.md`: tag, commit SHA, artifact name, artifact digest (sha256), build identity, ruleset snapshot path, SBOM reference (if produced), evidence index link, rollback note.
   *Plain language:* this is what shipped and how to prove it is the same thing you tested. Success is a digest you can recompute.
   *Check:* `sha256sum <artifact>` equals the manifest's digest.

6. **Add an evidence index entry.** `docs/evidence/INDEX.md` gets one row per release and per gate result: date, what, command, result, link.
   *Check:* the release manifest links to the index row and the row links back.

7. **Apply retention.** Deltas older than 90 days are summarised into the monthly metrics or an ADR and then removed; run records and release manifests stay; raw transcripts and screenshots are never committed.
   *Check:* the Retention section of `docs/evidence/INDEX.md` states each rule with a date.

8. **Run the audit drill quarterly.** Pick the most recent merge; answer Q1–Q6 in under two minutes from files only.
   *Check:* six answers, timestamped, in `docs/evidence/INDEX.md`; any missing link becomes the next authorised work.

9. **Switching provider is a move, not a rewrite.** When the AI provider or model changes: copy the prompt register, run records, evidence index, and memory contract exactly as they are; recompute every prompt hash in the new location and confirm each still matches its index row before the first run on the new provider; record the new model and version only in new run records — old records are immutable history and are never edited to name the new provider. If any hash cannot be recomputed in the new environment, mark the affected records `hash_unverified: <reason>` rather than carrying a stale claim of verification.
   *Plain language:* you are moving the filing cabinet, not rewriting the files inside it. Success is the same answers to Q1–Q6 before and after the move.
   *Check:* the prompt-index check and one provenance-gate run pass against the moved files, and the drill in step 8 still answers in two minutes.

## 5. GitHub mechanics

- **Run record location and name:** `docs/agent-runs/RUN-<yyyy-mm-dd>-<short-id>.md`. The short id appears in the PR body so the join is one grep away.
- **The chain must still resolve after merge.** A squash or rebase merge discards or rewrites the commits a record cites, so the record resolves inside the pull request and nowhere else — and `main` is where an auditor looks. If you join by ancestry, land with merge commits; if you prefer squash, write the trade-off in `GOVERNANCE.md` and accept that the chain closes at the pull request. Reasoning: `docs/decisions/ADR-0002` in any repository that adopted this pack, or skill 04 step 5.
- **Prompt register:** `prompts/PROMPT_INDEX.md` columns: `hash | path | version | purpose | created | supersedes`.
- **Release manifest:** `docs/releases/v<semver>.md`, committed before the tag is pushed; the tag message references the manifest path.
- **Actions logs are supporting evidence.** They are prunable, expire, and disappear with the repository. The committed record is primary; if a workflow is the only place a command ran, the workflow must write the result into a committed file.
- **Artifact digests:** `sha256sum dist/*` at build time, pasted into the manifest. If a hosted build produces the artifact, the workflow prints the digest into the job summary *and* the manifest PR.
- **Privacy:** never commit `.env` contents, tokens, personal data, or full third-party documents. Commit the hash and the reference instead.

## 6. Verification

*Plain language:* these commands prove the chain exists for the last change and for the last release.

```bash
python3 governance-pack/scripts/provenance_gate.py --root . --pr <n> --commit-sha <sha>
sha256sum <artifact>            # compare with docs/releases/v<semver>.md
grep -c "RUN-" docs/evidence/INDEX.md
```

Minimum evidence level: **3**. First failed condition: a merged change whose Q-fields do not resolve for its class, a prompt file that does not match its hash, or an artifact whose digest differs from the manifest.

Named human who accepts residual risk: the **Owner**.

## 7. Free-tier and sandbox fallback

| Situation | Fallback | What the evidence level becomes |
|---|---|---|
| Provider does not expose an action log | agent emits a compact action log as a fenced block; human commits it into the run record **before** merge | 2, and labelled `action_log: agent-supplied` |
| No shell to compute hashes | human runs `sha256sum` and pastes it; the run record notes `hash_computed_by: human` | 2 |
| No CI | local command output with exit codes in the run record | 2 for execution, 1 for automation |
| Repository must stay private on Free | the committed records are the audit trail; no ruleset export exists | 3 with manual review |
| Vendor deleted old logs | the repository is unaffected; that is the design goal | unchanged |
| Reconstructed record after an incident | allowed as a compensating control, clearly labelled `reconstructed: true` | 0–1, never 2+ |

## 8. Failure modes and ratchet rules

| Failure mode | Symptom | Permanent check |
|---|---|---|
| Missing Q1 | nobody knows who asked | `requester_github_handle` is a required field; the merge gate rejects an empty value |
| Missing Q3 | nobody knows which prompt produced the code | prompt-hash verification in CI |
| Missing Q6 | the record lists tools but not reach | `credential_scope` required; empty = fail |
| Broken join | the run record's SHA is not the merge's ancestor | `provenance_gate.py` ancestry check |
| Prompt drift | a prompt file is edited in place | `PROMPT_INDEX.md` hash mismatch fails CI |
| Evidence bloat | the repository is 400 MB of screenshots | retention rules + size budget in the validator |
| Vendor dependency | the only copy is in a vendor console | the committed record is defined as primary; the drill proves it quarterly |

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
| Q1 Requester | **yes** | run record frontmatter |
| Q2 Agent action log | **yes** | run record `## Action log` |
| Q3 Model and prompt version | **yes** | `prompts/` + `PROMPT_INDEX.md` + run record fields |
| Q4 Merge approval | **yes** (join) | review record referenced by `pr_number` |
| Q5 Release provenance | **yes** | `docs/releases/v<semver>.md` + artifact digest |
| Q6 Capability snapshot | **yes** | run record `## Capability snapshot` |

## 8b. Memory and orchestration contributions

Reads: everything. Writes: the durable record of record — run records, prompt index, release manifests, evidence index. All scope `project`, evidence = the files themselves, expiry per the Retention section of `docs/evidence/INDEX.md`. Memory may index these files; it may never replace them or outlive them.

## 9. Handoff

Hand to skill 17: a provenance chain that depends on precise, stable, cache-friendly context. Skill 17 makes that chain affordable to produce at scale.
