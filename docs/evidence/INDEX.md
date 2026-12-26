# Evidence Index

One row per gate result. Results below were produced locally on 2026-12-26 during the Path A installation.

| Date | What | Command / check | Result | Link |
|---|---|---|---|---|
| 2026-12-26 | Pack integrity | `python3 governance-pack/scripts/validate_pack.py --root governance-pack` | PASS, exit 0 | `governance-pack/` |
| 2026-12-26 | Validator negative controls | `python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py'` | 83 tests passed, exit 0 | `governance-pack/scripts/test_validators.py` |
| 2026-12-26 | Documented paths | `python3 governance-pack/scripts/check_doc_paths.py --root governance-pack` | 119 paths checked, PASS, exit 0 | `governance-pack/` |
| 2026-12-26 | Prompt register | `python3 governance-pack/scripts/check_prompt_index.py --root .` | PASS with zero prompt files, exit 0 | `prompts/PROMPT_INDEX.md` |
| 2026-12-26 | Blackboard | `python3 governance-pack/scripts/check_blackboard.py --root .` | PASS, exit 0 | `docs/blackboard/` |
| 2026-12-26 | Configuration JSON | `python3 -m json.tool` on the four installed JSON files | PASS, exit 0 | `docs/prefix/TOOL_SCHEMA.json` |

## Not yet available

- **Provenance gate:** not run; no run record has been supplied for this change.
- **Release manifest check:** not run; no release manifests exist, and the strict checker refuses vacuous success.
- **GitHub settings:** not changed. The plan, branch protection, required reviews, and rulesets remain unverified.
- **Hosted CI:** the workflow is installed but its first run has not been inspected.

## Retention

| Artifact | Kept for | Then | Why |
|---|---|---|---|
| Run records (`docs/agent-runs/`) | forever | — | primary audit record |
| Release manifests (`docs/releases/`) | forever | — | what shipped and its digest |
| Prompt files (`prompts/`) | forever | never edited; add a version | cited prompt hashes must remain resolvable |
| Blackboard deltas | 90 days | summarise into metrics or an ADR, then remove | compact by design |
| Task leases | 90 days after release | remove | prove no duplicate work |
| Raw transcripts, screenshots, full third-party documents | never committed | commit the hash and reference instead | privacy, size, and licence |

Owner of this policy: @intoaiharness-blip · Last reviewed: 2026-12-26
