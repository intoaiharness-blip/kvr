# Self-audit — 26 questions, answered with evidence

Run before emitting this pack. Every "yes" below points at a file or a command that a reader can check. Two answers are deliberately qualified; they are marked.

| # | Question | Answer | Evidence |
|---|---|---|---|
| 1 | Does every skill name a GitHub artifact, file, or check for every rule? | **yes** | each §4 step ends in a `Check:` line naming a path or command; §5 tables name files and settings |
| 2 | Does every procedure explain, in plain language, what success looks like? | **yes** | "Plain language:" lines precede command steps in all 18 skills; `AGENTS.md` §8 makes it a standing rule |
| 3 | Does every gate name a stop condition and a human owner? | **yes** | kernel §5.4 gate table; each skill §6 ends with "First failed condition" and "Named human who accepts residual risk" |
| 4 | Does every skill state its minimum evidence level? | **yes** | `min_evidence_level` in each frontmatter + the §6 sentence; validator enforces the field |
| 5 | Does every skill include a free-tier fallback? | **yes** | §7 of all 18; truth table copied into skills 00 and 15 and drift-checked by `validate_pack.py` |
| 6 | Does every skill include a sandbox fallback? | **yes** | §7 capability tables in 15 skills; skills 00/02/12/16 delegate to skill 15 explicitly rather than repeating it |
| 7 | Does every skill include ratchet rules? | **yes** | §8 tables with six rows each; kernel §8 adds the self-test rule |
| 8 | Does any skill depend on a named AI vendor, model, paid service, or paid vector database? | **no** | `scripts/validate_pack.py` vendor scan over skills, templates, memory; `mem0ai/mem0` appears only as optional prior art in skill 17, never as a dependency |
| 9 | Does any skill claim a GitHub capability without a verification source? | **no** | every truth-table row carries a doc URL and date; the two unverified rows say "unverified" and name the settings page that resolves them |
| 10 | Does the kernel bind the skills into one lifecycle? | **yes** | kernel §5.4 maps six gates to skills; manifest `requires` graph is validated for unknown ids |
| 11 | Is the pack usable by an agent with only chat access? | **yes, with a ceiling** | `INSTALL.md` path C; evidence level capped at 2 and recorded as `mode: chat-only` |
| 12 | Would a future engineer with no private context understand why each gate exists? | **yes** | each skill opens with "makes this true"; `ANALYSIS-agents-proposed-v3.md` records why the design changed |
| 13 | Does every skill state which of Q1–Q6 it produces evidence for? | **yes** | §8a tables; validator fails a skill with a missing Q row or an empty verdict |
| 14 | Does the pack define a join key linking Q1–Q6? | **yes** | `commit_sha` in `manifest.json`, `references/state-artifacts.md` §2, run-record frontmatter, and `provenance_gate.py` |
| 15 | Does the pack require prompt versioning before an agent-assisted merge? | **yes** | `prompts/PROMPT_INDEX.md` + hash check in `provenance_gate.py`; skill 05's PR template carries the hash |
| 16 | Does the capability snapshot capture credential scope, not just a tool list? | **yes, with a caveat** | the gate rejects an empty or placeholder `credential scope` row; it cannot prove the value is true — that is a human review item (skill 10 step 6) |
| 17 | Does the pack survive the loss of the AI vendor's sandbox and logs? | **yes** | committed run records, prompt register, release manifests are primary; Actions logs explicitly demoted to supporting evidence |
| 18 | Is there a test that proves the six-question test can be answered from records? | **yes** | `examples/` contains a fully resolved chain and the gate passes against it; skill 16 step 8 makes the quarterly drill mandatory. It is a drill, not an automated proof of truthfulness |
| 19 | Does every skill that reads or writes memory declare scope, evidence, expiry, and trust? | **yes** | §8b in all 18; the full policy is `memory/CONTRACT.md` §3–§4 |
| 20 | Does the pack define the immutable prefix and mutable tail, and require cache reuse to be measured or marked unverified? | **yes** | skill 17 §5.3 layout; `cache_reuse` accepts a number or the literal `unverified`; the run-record template pre-fills `unverified` |
| 21 | Does the pack define concurrency by backend tier and cap the task budget? | **yes** | skill 17 §5.2 tier table; `budget` block with four caps; the report must state usage |
| 22 | Does the pack forbid raw chain-of-thought and full file dumps on the blackboard? | **yes** | delta schema; `check_blackboard.py` rejects banned content and deltas over 4,000 characters |
| 23 | Does the pack forbid judge agents and consensus voters as verification? | **yes** | kernel §5.8 stop condition; skill 17 §5.6; skill 08's prohibited list |
| 24 | Does the pack define task leases and a dedupe key? | **yes** | `templates/task-lease.yaml`; `check_blackboard.py` duplicate-key detection; skill 04 step 2 |
| 25 | Is `mem0ai/mem0` treated as optional prior art, not a mandatory dependency? | **yes** | skill 17 §5.7, `memory/README.md` cost check; no code, config, or import refers to it |
| 26 | Does the pack make the repository the source of truth over memory? | **yes** | kernel §5.1 orchestration rule; `memory/CONTRACT.md` §6 conflict rule; skill 17 §5.1 non-negotiables |

## Verification actually run for this pack

Every row was run in the session that wrote this table (2026-12-25, at v1.7.0). A previous run is not evidence, so the counts are the ones these commands produced, not the ones an earlier version printed.

| Command | Result |
|---|---|
| `python3 governance-pack/scripts/validate_pack.py --root governance-pack` | `PASS: pack is complete and internally consistent` — notes: 18 skills, 3 truth-table copies, 2 licence copies |
| `python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py'` | `Ran 59 tests … OK` |
| `python3 governance-pack/scripts/check_prompt_index.py --root .` | `PASS: every prompt file is registered and every registered hash matches` — 6 rows |
| `python3 governance-pack/scripts/check_doc_paths.py --root governance-pack` | `PASS: every documented path resolves` — 118 documented paths (deduplicated per document, backticked or bare); a deliberately dangling template path, a bare `cp` target in an install block, and an empty root all fail it |
| clean-room install: empty repository, `INSTALL.md` path A steps 1–3 run verbatim | exit 0, 10 files under `docs prompts memory`; all six step-5 checks that need no PR pass, and the provenance gate correctly fails until a first PR exists |
| `python3 governance-pack/scripts/provenance_gate.py --root governance-pack/examples --pr 1 --commit-sha a37d31f…` | `PASS: provenance chain resolves for this change` |
| `python3 governance-pack/scripts/check_blackboard.py --root governance-pack/examples` | `PASS: blackboard deltas resolve and no duplicate leases are active` |
| deliberate break: one character changed in `examples/prompts/2026-12/impl-0001.md` | gate fails with `Q3 broken: prompt_hash … != actual …` — the gate can fail |
| `python3 governance-pack/scripts/provenance_gate.py --root governance-pack/examples --pr 0 --commit-sha deadbeef --expect-fail` | `PASS: the gate correctly reported a failure (self-test)` |
| `python3 governance-pack/scripts/provenance_gate.py --root . --pr 4 --commit-sha 835a5bf` | `PASS` — a merged change that had no record now resolves, at evidence level 0–1 (reconstructed) |

## Known weaknesses (not hidden)

1. **Truthfulness is not machine-checkable.** The gate verifies presence, format, and joins. A determined person can write a false action log. The compensating control is the two-minute drill plus review, not the script.
2. **`captured_at` is self-reported.** Nothing proves the snapshot was taken before the first tool call. The gate checks the field exists and is not a placeholder.
3. **Manual gate records are weaker than rulesets.** On a private Free repository, enforcement is a human writing a row. The pack states this in three places rather than implying enforcement.
4. **Chat-only sessions cannot reach level 3.** The pack caps and labels them instead of pretending otherwise.
5. **The free-tier table ages.** It carries a verification date and a 180-day re-verify; a stale table is still better than an unstated assumption, but it is not current.
6. **This pack has not been run on a real project end to end** in this session. Its scripts and example chain pass; its social claims (that teams will follow it) are untested.
7. **There is one human, so there is no second reviewer.** Class-3 approvals here are a recorded owner grant, not a second opinion. `GOVERNANCE.md` §5 says so; nothing in the pack can fix it.
8. **`delete_branch_on_merge` is off in this repository** while skill 04 recommends deleting head branches. The deviation is deliberate — the branch is an agent session's workspace — and recorded in `GOVERNANCE.md` §5 rather than left as a silent inconsistency.
9. **The licence duplicated in two files is duplication.** It is byte-compared by the validator, which is the same trade the truth table makes: duplication with a drift check beats a missing artefact.
10. **Repository settings are outside the agent's reach.** On this repository the agent token receives API 403 for settings updates, so visibility and the squash/rebase toggles are owner actions recorded in `docs/evidence/ruleset-snapshot.md`, not agent-fixable code. The pack can name the gap and verify it on re-read; it cannot close it.
11. **A release manifest legitimately precedes its tag.** Pull-request CI therefore runs the release check with `--allow-pending-tags` (merge must not wait on a tag that cannot exist yet) and the check prints `PASS-WITH-PENDING`, never a bare PASS. A push to `main` runs it strict: a merged-but-untagged release is a red build until the tag exists, which is the intended loudness.
