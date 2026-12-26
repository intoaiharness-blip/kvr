# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/), [Semantic Versioning](https://semver.org/).

## [1.7.1] — 2026-12-26

Release provenance hardening following adversarial review. Verification of this PR head remains pending; see the current evidence entry in `docs/evidence/INDEX.md`.

### Fixed

- Release manifests now require a full 40-character `source_commit`, exactly one digest row and exactly one Tag row matching the manifest filename.
- When a release tag exists, `tag_commit` is mandatory and must equal the exact commit resolved by the tag ref.
- The tagged `governance-pack/` tree must reproduce the declared SHA-256, and `source_commit` must be an ancestor of the tag target.
- Duplicate identity rows are rejected instead of allowing a valid row to mask an invalid duplicate.
- Pending-tag PR output verifies only the source commit/tree and explicitly leaves tag identity and tagged-tree verification outstanding.
- A tag-push event now runs an intermediate `PASS-TAG-EVENT` check for the resolved target, tagged-tree digest and source ancestry; a following docs-only `main` push must bind `tag_commit` and pass strict verification.
- Release instructions now document the three-phase lifecycle: prepare the manifest before tag creation, then append the exact tag target SHA in a post-tag documentation commit.
- Git lookup failures and timeouts fail closed. Only Git's explicit missing-ref result may enter the pre-tag pending path; runtime errors cannot masquerade as PENDING.
- Corrected a duplicated v1.7.0 changelog heading. A previously recorded 71-test green result applied to an older head and is not evidence for this revision.

### Security / limitations

- The digest and tag checks establish identity and consistency, not the substantive quality of the artifact.
- Pull-request CI retains a narrow, explicit pending-tag window; strict push validation must pass after the release tag and binding are present.
- No existing release tags are moved by this change.

## [1.7.0] — 2026-12-25

Production-readiness sweep, tests first. Every defect below was found by attacking the shipped checks and instructions, not by re-reading them; each fix lands with a negative control (59 tests, was 39). Decision record: `docs/decisions/ADR-0006` in the adopting repository.

### Added

- **`validate_pack.py` now enforces claims it previously only made**: every artifact `INSTALL.md` copies is required (skill 02 named three templates for years before they existed); every `templates/*.json` must parse; `scripts/README.md` must list every script; a README stating a version must state the manifest's version; shipped workflow templates must not swallow failures (`|| true`, `continue-on-error`), and installed workflows must pin actions to full SHAs. The free-tier date check accepts any ISO verification date instead of one hard-coded day.

### Changed — checks fail closed where they passed vacuously

- **`check_release_manifest.py`**: a missing tag is now a failure with the remedy (`git fetch --unshallow --tags`), not a note under a PASS line that claimed tag reproduction. `--allow-pending-tags` exists only for pull-request CI (a manifest precedes its tag by construction) and prints `PASS-WITH-PENDING`. The Tag row must name the manifest's own release. This closes the unresolved item recorded in the v1.6.1 run record.
- **`check_blackboard.py`** fails when either blackboard folder is missing, and **`check_doc_paths.py`** when pointed at a directory with no markdown: absence is not success.
- **`check_doc_paths.py`** sweeps bare paths in install code blocks (`cp governance-pack/templates/…`), not only backticked tokens — the form the dead-instruction defects actually took. Historical documents (this changelog, the v3 analysis) are excluded by lowercased name; the previous case-sensitive exclusion never matched `CHANGELOG.md`.
- **`provenance_gate.py`**: `captured_at` is required, an empty Verification table fails, `pr_number` must be an integer (`7.5` no longer passes as PR 7), and a missing `--record` file is usage error 2, not a traceback. The `--allow-missing-record-if-docs-only` bypass is **removed**: the shipped CI template wired it unconditionally, passing changes with no run record at all.
- **`check_prompt_index.py`** rejects duplicate register rows (a later correct row hid a stale one).
- **CI template**: no `|| true` on any step; placeholder steps fail closed with instructions instead of passing (`echo "no linter configured yet"` was a gate that could not fail); actions ship pre-pinned to full SHAs; the config-validate step checks paths that exist after install; the provenance job has Python set up and no record bypass.

### Fixed

- **`INSTALL.md` step 3 failed verbatim**: `cp … .github/workflows/ci.yml` targeted a directory the instructions never created. The documented placeholder grep also missed `<40-char-sha>` (starts with a digit).
- **The ruleset template required linear history**, forbidding the merge commits the provenance join is built on (skill 04). Removed, with the reason in the file; skill 07's example and matrix corrected to match.
- **Commands in skills/snippets used pack-relative `scripts/…` paths** that do not exist from an installed repository root; standardised on `governance-pack/scripts/…`.
- **Repository settings contradicted the docs**: this repository is private on Free (docs said public), so rulesets do not apply — now recorded in `docs/evidence/ruleset-snapshot.md` with the verified API values, and squash/rebase being enabled is an owned risk with the exact owner action.
- **Version and count drift**: root `README.md` said 1.6.0 against manifest 1.6.1; five documents disagreed on whether there were four, five, six or seven checks. One count (seven), enforced where a script can enforce it.
- **Removed `agents-proposed.zip`** (171,839 bytes of unscannable binary in a pack whose rules say explainable-from-the-repo): hash and contents recorded in `ANALYSIS-agents-proposed-v3.md`, recoverable from git history.

## [1.6.1] — 2026-12-25

### Added

- **`scripts/check_release_manifest.py`** and its negative controls: every `docs/releases/v*.md` must name a `source_commit` whose `governance-pack` tree hashes to the manifest's digest, **and** the digest must reproduce from the release tag — the place a reader actually looks.
- A test that fails when the tag anchor is dropped, because the first version of this check silently degraded to "source commit only" and passed a manifest that was wrong.

### Fixed

- **v1.6.0's digest did not reproduce from its tag.** The manifest digested `6252571`, but two later commits in the same PR edited `governance-pack/AUDIT.md`, so the tagged tree differed. `ADR-0004` already stated the rule; what was missing was verification. The manifest is corrected in place with the wrong value and the reason kept visible, and the check now performs it on every push.
- `INSTALL.md` names seven checks, not six.

## [1.6.0] — 2026-12-25

The pack now ships everything it asks of an adopter, the dangling-reference class of defect is owned by a script rather than by care, and the one-human problem is written down with controls and a sunset instead of being implied away.

### Added

- **`templates/README.md`, `templates/CONTRIBUTING.md`, `templates/SECURITY.md`.** Skill 02 told the reader to copy them from `templates/`; they had never existed. Its own acceptance check (`test -f SECURITY.md`) would have failed for every adopter on their first install.
- **`scripts/check_doc_paths.py`** with two negative controls: every `templates/`, `references/`, `scripts/` and `memory/` path in a pack document must resolve, and every file named after "Copy from `templates/`:" must exist. Three dangling-reference defects had been found by hand in three releases; hand-checks do not scale.
- **`templates/challenge-review.md`** and `docs/reviews/`: what replaces a second human when there is none — a separate pass briefed to break the change, with its attacks, results and blind spots recorded.
- **Skill 11 gains H2 (challenge review) and H6 (what substitutes for a second human, and that nothing does).**

### Fixed

- **A dead instruction in `INSTALL.md`**: `cp -r governance-pack/.github ./` copied nothing, because the pack ships workflows as templates. Found by running the install verbatim in an empty repository, which is now recorded next to the block.
- **`INSTALL.md` ran three checks; there are six.** The copy list now includes the licence, `README.md`, `CONTRIBUTING.md` and `SECURITY.md`, and the check list names every script with what it catches.
- **The prompt-register check was never wired into the install instructions.** It is now step 5 of path A.

### Changed

- **The self-installation is complete**: root `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODEOWNERS`, `.github/ISSUE_TEMPLATE/task.yml`, `docs/prefix/`.
- **A clean-room trial is part of the evidence**: an empty repository, the install block run verbatim, five checks green in under a minute.

## [1.5.0] — 2026-12-25

Production-readiness pass. The pack now ships everything it demands of an adopter, and three new checks make the claims about itself mechanical.

### Added

- **`LICENSE`** (MIT) at the repository root and inside the pack, byte-compared by `validate_pack.py` — a pack whose skills say `license: MIT` and which ships no licence is a claim without an artefact.
- **`prompts/PROMPT_INDEX.md`** and **`scripts/check_prompt_index.py`**: every prompt file listed, every listed hash equal to the real one. The register was required by skill 16 and by the self-audit, and did not exist; it now cannot drift, because CI fails when it does.
- **`scripts/check_prompt_index.py`** ships with two negative controls (unregistered file, stale hash), in line with the rule that a rule without a test that can fail is a suggestion.

### Fixed

- **A committed run record carried the sandbox's absolute path.** Environment detail is not part of the evidence; replaced with "the checkout root only".
- **The self-audit quoted a stale test count** (24) and a command that no longer reflects what runs. The table now quotes the numbers produced by the commands in this release.
- **A merged change had no run record** (the evidence correction). Remediated with a record explicitly marked `reconstructed: true` and capped at evidence level 0–1 rather than backdated.

### Changed

- **The pack is installed on this repository**, closing the "not yet installed on itself" item carried since 1.2.0: `AGENTS.md`, `GOVERNANCE.md`, `SCOPE.md`, `.github/pull_request_template.md`, `.github/review-checklist.md`, `docs/status/`, `docs/releases/`. `GOVERNANCE.md` records the two deliberate deviations (merge commits instead of squash, head branch kept) so they are decisions rather than folklore.

## [1.4.0] — 2026-12-25

Three disciplines the pack was asserting but not enforcing, each landed where the behaviour lives rather than in a fifth document.

### Added

- **Fresh evidence before any success claim** (skill 08, PR template). Name the command, run it in this session, read the whole output, compare, then claim. A previous run, a partial run, and "should pass" are not evidence; *should*, *probably*, *seems* and *looks good* must not appear next to a result.
- **Root cause before fix** (skill 13): reproduce → minimise → one hypothesis → fix plus a regression test, with the reproducing command quoted before and after.
- **Every rule lands with a test that failed first** (skill 06): the negative control is written, watched failing, then the rule is written. The pack now *enforces* the floor — `validate_pack.py` fails if any module in `scripts/` is not imported by the test suite, so an untested validator cannot ship.
- **The reviewer reproduces one line** (skill 11): an unreproduced claim is named as trust, not evidence.

### Changed

- PR template carries the freshness rule beside the evidence table and in the checklist, where it is read.

## [1.3.0] — 2026-12-25

Documentation layer plus two new validator rules. No gate, join key, or artifact changed; but the new rules can fail a pack that already passed 1.2.0, which is why this is a minor bump rather than a patch.

### Changed

- **Skill descriptions cut by half** (567 → 299 words across the 18 files). A `description` is loaded on every turn for every skill the agent can see, so it is the pack's most expensive real estate; each one now leads with the word that should trigger it, and the list of capabilities it used to spell out stays one heading away in the body.
- **PR template gained a merge-danger call**: `one-way door | two-way door` plus a blast-radius line. Rollback says how to undo a change; merge danger says whether undoing is possible at all.
- **`scripts/validate_pack.py`** now enforces the two rules above rather than trusting authors: a 20-word description budget, and every skill's `version` equal to `manifest.json`'s version (a pack that reports one version and ships another is provenance debt).

### Fixed

- **`scripts/provenance_gate.py` blamed every record for not belonging to the PR under test.** With one record that is invisible; with two, PR 1's own record fails a PR 2 check. The gate now selects the records that belong to the PR, prints the ones it skips and why, and still fails when no record matches. Two negative controls added. `docs/decisions/ADR-0003` in the adopting repository records the decision.

### Added

- **`00-governance-kernel/references/writing-for-agents.md`** — the standard this pack's own documents are written to: pointer budget, completion criteria, leading words, single source of truth, and the disclosure ladder.

## [1.2.0] — 2026-12-25

Derived from `.agents-proposed/` v3 (`agents-proposed.zip`) and the v1.2 specification. Analysis and mapping: `ANALYSIS-agents-proposed-v3.md`.

### Added

- **Provenance chain.** Six-question test (Q1–Q6) joined by `commit_sha`, implemented in skills 08 and 16, `templates/run-record.md`, and enforced by `scripts/provenance_gate.py` (including a `--expect-fail` self-test).
- **Prompt register.** `prompts/PROMPT_INDEX.md` + `templates/prompt-template.md`; the gate compares the recorded hash to the real file.
- **Capability snapshot with credential scope.** Captured before the first tool call; an empty scope fails the gate.
- **Memory and orchestration layer.** Skill 17, `memory/CONTRACT.md`, `memory/schema.json`: scopes, evidence-bound writes, expiry, immutable prefix, adaptive concurrency by tier, deterministic verification, task leases.
- **Task leases and blackboard checks.** `templates/task-lease.yaml`, `templates/state-delta.yaml`, `scripts/check_blackboard.py` (duplicate dedupe keys, unresolvable evidence links, banned raw reasoning, size cap).
- **Seven GitHub-facing skills** that the earlier pack lacked: issues (03), pull requests (05), Actions quality gate (06), branch protection (07), agentic workflows (09), human review (11), metrics (14).
- **Verified free-tier truth table** with a doc URL and date per row, inlined in skills 00 and 15 and byte-compared by the validator.
- **Risk classes 1–3** with mandatory provenance per class, replacing the tier/lens vocabulary.
- **Evidence levels 0–5** attached to gates, with a stated ceiling per sandbox.
- **Three installation paths** (`INSTALL.md`), including a chat-only path with an honest level ceiling.
- **`manifest.json`** with the 18-skill `requires` graph, join key, orchestration controls, free-tier truth and sandbox matrix.
- **24 negative-control tests** proving the validators can reject broken artifacts.
- **A worked example** (`examples/`) containing one fully resolved provenance chain.

### Changed

- Skills are one `SKILL.md` per capability, with the frontmatter fields required by the specification (`name`, `description`, `triggers`, `inputs`, `outputs`, `requires`, `free_tier`) plus `min_evidence_level`.
- Every skill now carries §8a (which of Q1–Q6 it produces) and §8b (memory and orchestration contributions), both validator-checked.
- Free-tier statements corrected against current documentation: GitHub Free includes **$12 USD/month of compute usage**, not "2,000 minutes"; secret scanning and code scanning are not available on a personal private repository; deployment protection rules are public-repository-only on Free.
- Deterministic verification is stated as a ban on judge agents and consensus votes, not a preference.
- Retention rules added: run records and release manifests forever, deltas summarised after 90 days, raw transcripts never committed.

### Removed

- Dual-harness adapter generation (`sync_agents.py`), 11 role files × 3 copies, `ADOPTION-LEVELS.md`, `PROVIDER-APPENDIX.md`, `stack-manifest.json` + `sync_stacks.py`, and the vendored third-party skill files. Reasons in `ANALYSIS-agents-proposed-v3.md` §5.

### Fixed

- The earlier pack failed its own advertised checks on a clean extraction: `validate_skills.py` exited 1 on a broken README link, `sync_agents.py --check` reported 11 missing adapters, `sync_stacks.py --check` reported drift. This pack ships green: validator `PASS`, tests `OK`, example gate `PASS`.
- The earlier pack validated prose but not a change; the gate and the pack validator are now separate scripts with separate failure modes.

### Security

- The truth table no longer implies enforcement that a private Free repository does not have; `templates/ruleset-snapshot.md` records the weaker manual gate explicitly.
- Memory poisoning is treated as a security finding: durable writes need an evidence link and, for class 2+, human approval.
- CI template passes event data through `env:`, requires SHA-pinned actions, forbids `continue-on-error` on blocking steps.

## [1.1.0] and earlier

Earlier revisions of the *specification* added persistent memory, orchestration economics, and the memory contract. They were prompts, not artifacts. This release is the first artifact pack.
