# kvr

Governance pack: **Version 1.7.1** · **Status:** early · **Owner:** `@intoaiharness-blip` · **Visibility:** public · **Plan:** not verified

This repository contains the kvr project files and the universal GitHub governance pack. The current installation scope is governance and validation; application purpose, runtime, and build commands are not yet specified.

## Validate the installation

The validators use Python 3.10+ and only the Python standard library.

```bash
python3 governance-pack/scripts/validate_pack.py --root governance-pack
python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py'
python3 governance-pack/scripts/check_doc_paths.py --root governance-pack
python3 governance-pack/scripts/check_prompt_index.py --root .
python3 governance-pack/scripts/check_blackboard.py --root .
```

## Governance

Read `GOVERNANCE.md` for the operating model and `AGENTS.md` for the agent contract. The pack's skills and templates are under `governance-pack/`.

| Question | Where the answer lives |
|---|---|
| Who decides? | `GOVERNANCE.md` §2 |
| What must be true before a merge? | `GOVERNANCE.md` §3 and `.github/pull_request_template.md` |
| What did the last change prove? | `docs/agent-runs/` and `docs/evidence/INDEX.md` |
| What is the current scope? | `SCOPE.md` |

## Deliberately not configured

- Application install, run, lint, typecheck, and build commands.
- GitHub plan details, branch protection, required reviews, and rulesets.
- Provenance run records and release manifests; these require project-specific evidence.
