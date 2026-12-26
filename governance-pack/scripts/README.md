# Scripts

Stdlib only. No network, no third-party packages, no installation step. Python 3.10+.

Six check scripts and one negative-control suite — the seven checks `INSTALL.md` step 5 names. `validate_pack.py` fails if this file stops listing every script, because the document that lists the checks drifting from the checks is how a check silently stops being run.

| Script | Question it answers | Exit codes |
|---|---|---|
| `validate_pack.py` | is the pack complete, consistent, and vendor-neutral? | 0 pass · 1 fail · 2 usage |
| `provenance_gate.py` | can this change answer Q1–Q6 from durable records? | 0 pass · 1 fail · 2 usage |
| `check_blackboard.py` | do deltas resolve, and is any lease duplicated? | 0 pass · 1 fail · 2 usage |
| `check_doc_paths.py` | does every path the pack tells a reader to use exist? | 0 pass · 1 fail · 2 usage |
| `check_prompt_index.py` | does the prompt register match the prompt files and their hashes? | 0 pass · 1 fail · 2 usage |
| `check_release_manifest.py` | do the full source SHA, exact tag target, both tree digests and source-to-tag ancestry agree? | 0 pass · 1 fail · 2 usage |
| `test_validators.py` | can these validators actually reject something? | unittest conventions |

## Use

```bash
# pack integrity (run before you trust the pack)
python3 governance-pack/scripts/validate_pack.py --root governance-pack

# the validators can reject things (run after any change to a validator)
python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py'

# documented paths resolve (backticked or in install code blocks)
python3 governance-pack/scripts/check_doc_paths.py --root governance-pack

# prompt register matches the prompt files (repository root)
python3 governance-pack/scripts/check_prompt_index.py --root .

# blackboard health (run on every push once installed)
python3 governance-pack/scripts/check_blackboard.py --root .

# release digests reproduce from their tags (needs full history plus tags:
# git fetch --unshallow --tags, or fetch-depth: 0 in CI)
python3 governance-pack/scripts/check_release_manifest.py --root .

# one change's provenance (run in CI and before a merge)
python3 governance-pack/scripts/provenance_gate.py --root . --pr 57 --commit-sha <head-sha>

# prove the gate can fail (run after any change to the gate)
python3 governance-pack/scripts/provenance_gate.py --root . --pr 0 --commit-sha deadbeef --expect-fail
```

## What each check refuses

`validate_pack.py`

- a manifest whose skill list does not match the directories on disk, or that requires an unknown skill;
- a skill missing a required frontmatter field, with a name that does not match its directory, or with an unknown `free_tier`;
- a skill missing one of the eleven required sections, including 8a and 8b;
- a provenance table with a missing question or an empty verdict;
- a free-tier truth table that has drifted between its three copies, or lost its ISO verification date;
- any required install artifact missing from `templates/` (the full `INSTALL.md` copy list), or a `templates/*.json` that does not parse;
- a script missing from this README, or a README (pack or repository) stating a version the manifest does not;
- a vendor or product name inside a skill, template, or memory policy;
- a shipped workflow template that swallows failures (`|| true`, `continue-on-error`), or an installed workflow whose actions are not pinned to full SHAs;
- a broken relative link, or a secret-shaped string.

`provenance_gate.py`

- a missing run record for a change (no caller-asserted bypass exists — the `--allow-missing-record-if-docs-only` flag was removed in v1.7.0 after the shipped CI template wired it on unconditionally; every change ships a record, class 1 included);
- any missing Q-field, or a field still holding a `<placeholder>`;
- a `commit_sha` that is not hexadecimal or is neither the head nor an ancestor of it;
- a `pr_number` that is not an integer or does not match the PR under test;
- a prompt file that does not exist, or whose hash differs from `prompt_hash`;
- a missing capability snapshot, an empty or placeholder `credential scope`, or a missing/placeholder `captured_at`;
- a reconstructed record claiming risk class 2 or 3;
- no action log, no numbered action rows, or a verification section with no data rows;
- a `--record` path that does not exist (usage error, exit 2 — never a traceback).

`check_blackboard.py`

- a delta missing a required field, or with a placeholder verification command or result;
- a delta whose `evidence_link` does not resolve to a real file;
- a delta containing raw reasoning, or larger than 4,000 characters (that is a dump, not a delta);
- two active leases sharing a `dedupe_key` (duplicate work);
- an active lease past its expiry that was never released;
- a missing `docs/blackboard/deltas/` or `docs/blackboard/leases/` folder — absence is reported, not passed vacuously.

`check_doc_paths.py`

- a `templates/`, `references/`, `scripts/` or `memory/` path that does not exist, whether it appears in backticks or bare in an install code block (`cp governance-pack/templates/…`);
- a file named after "Copy from `templates/`:" that is not in `templates/`;
- being pointed at a directory with no markdown in it (zero paths checked is a failure, not a pass).

`check_prompt_index.py`

- a prompt file missing from `prompts/PROMPT_INDEX.md`, or a register row for a file that does not exist;
- a registered hash that differs from the file's real hash;
- the same prompt listed twice — a later correct row must not hide an earlier stale one.

`check_release_manifest.py`

- a missing, abbreviated, malformed or duplicate digest/source/Tag identity row;
- a Tag row that names a different release than the manifest file itself;
- a digest that does not match the tree at `source_commit`, or does not reproduce from the tag;
- a tag (or source commit) that is not present locally — strict by default, so a shallow clone fails loudly with the remedy. `--allow-pending-tags` exists for pull-request CI, where a manifest legitimately precedes its tag; it prints `PASS-WITH-PENDING`, never a bare PASS. Only the explicit missing-ref result from `git show-ref` may be pending; Git/runtime errors fail closed.

## Wiring into CI

`templates/ci-quality-gate.yml` runs the unit tests and config validation in the fast job, `provenance_gate.py` plus `check_prompt_index.py` in the provenance job, and `validate_pack.py`, `check_blackboard.py` and `check_doc_paths.py` in the orchestration job. This repository's own workflow additionally runs `check_release_manifest.py` — strict on pushes to `main`, `--allow-pending-tags` on pull requests. The provenance job passes event data through `env:` and quotes it — never interpolate `${{ github.event.* }}` into a `run:` block, or issue titles become shell input. Release PRs use a two-stage binding: the tag may be pending before merge; after the tag is created, a docs-only commit must add its exact `tag_commit` SHA. Push validation is strict.

## Extending

The scripts are deliberately small and boring. If you add a check, add a negative-control test in `test_validators.py` in the same change — a check with no test that can fail is a decoration, and this pack's own ratchet rule applies to it. Listing the new script in this file is enforced by `validate_pack.py`.
