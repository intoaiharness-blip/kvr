# Install

Three paths, chosen by what your AI tool can do. All three install the same governance; they differ in who writes the files.

Before you start: you need a GitHub repository and either a terminal or a text editor. You do **not** need a paid plan, a paid model, or a paid memory service.

---

## Which path am I on?

| Your tool can… | Path | Evidence ceiling |
|---|---|---|
| read the repo, run commands, write files | **A — Full filesystem** | level 3–4 (CI + independent review) |
| read the repo but not write to it | **B — Repository read-only** | level 3 if CI runs; otherwise 2 |
| neither (browser chat only) | **C — Chat-only** | level 2 |

Write the chosen path into `AGENTS.md` so the next session does not guess.

---

## Path A — Full filesystem

1. **Copy the pack into the repository and commit it.**
   ```bash
   git switch -c chore/install-governance-pack
   cp -r /path/to/governance-pack ./governance-pack
   git add governance-pack && git commit -m "chore: install governance pack v1.7.1"
   ```
   *Success:* the directory is committed and `git status` is clean.

2. **Copy the root artifacts into place.**
   ```bash
   cp governance-pack/templates/AGENTS.md ./AGENTS.md
   cp governance-pack/templates/GOVERNANCE.md ./GOVERNANCE.md
   mkdir -p docs/decisions docs/agent-runs docs/blackboard/deltas docs/blackboard/leases \
            docs/releases docs/evidence docs/status docs/prefix prompts/2026-12 memory
   cp governance-pack/templates/SYSTEM_CHARTER.md docs/prefix/
   cp governance-pack/templates/TOOL_SCHEMA.json docs/prefix/
   cp governance-pack/templates/PROBLEM_SPEC.md docs/prefix/
   cp governance-pack/templates/PROMPT_INDEX.md prompts/
   cp governance-pack/memory/CONTRACT.md governance-pack/memory/README.md memory/
   cp governance-pack/memory/schema.json memory/
   cp governance-pack/templates/blackboard-README.md docs/blackboard/README.md
   cp governance-pack/templates/evidence-INDEX.md docs/evidence/INDEX.md
   cp governance-pack/templates/README.md ./README.md
   cp governance-pack/templates/CONTRIBUTING.md ./CONTRIBUTING.md
   cp governance-pack/templates/SECURITY.md ./SECURITY.md
   cp governance-pack/LICENSE ./LICENSE
   ```

   *Recorded trial scope (2026-12-25, pack v1.7.1):* the run record reports that Path A steps 1–3 were executed verbatim in an empty repository and exited 0 (10 files under `docs prompts memory`, including `docs/agent-runs/.gitkeep`). It also reports six Step 5 checks that do not need a PR as passing; the provenance gate was not expected to pass before a first PR and run record. This is a recorded trial claim, not a repeatable result from every adopter environment; adopters must run the full verification sequence below and record their own output. Two defects this trial class has caught historically, both fixed at the root rather than in the trial notes: a `cp` into `.github/workflows/` whose directory was never created (v1.7.1), and a `cp -r governance-pack/.github` that copied nothing because the pack ships workflows as templates (v1.6.0). `check_doc_paths.py` now sweeps install code blocks, not only backticked paths, so this class is a script's job.
   *Success:* `find docs prompts memory -maxdepth 2 -type f | wc -l` is at least 8.

3. **Create the GitHub-side files.**
   ```bash
   mkdir -p .github/ISSUE_TEMPLATE .github/workflows
   cp governance-pack/templates/pull-request-template.md .github/pull_request_template.md
   cp governance-pack/templates/task.yml .github/ISSUE_TEMPLATE/task.yml
   cp governance-pack/templates/ci-quality-gate.yml .github/workflows/ci.yml
   cp governance-pack/templates/CODEOWNERS ./CODEOWNERS
   touch .gitkeep docs/agent-runs/.gitkeep docs/blackboard/deltas/.gitkeep docs/blackboard/leases/.gitkeep
   ```
   Then edit `CODEOWNERS` (replace `@OWNER`), `ci.yml` (replace or deliberately delete every step marked `REPLACE` — they fail closed until you do; the actions ship pre-pinned to full SHAs, re-resolve them with the `gh api` command in the file header when you upgrade), and `GOVERNANCE.md` (owner, plan, visibility, date).

   *Success:* every `<angle bracket>` placeholder is gone from the files you edited. Check with:
   ```bash
   grep -rn "<[a-zA-Z0-9]" AGENTS.md GOVERNANCE.md CODEOWNERS README.md .github/workflows/ci.yml || echo "no placeholders left"
   grep -n "@OWNER" CODEOWNERS && echo "replace @OWNER with the real handle"
   ```

4. **Protect `main` where the plan allows it.**
   - Public repository: *Settings → Rules → New ruleset → Import* → `governance-pack/templates/ruleset-main.json`, set **Active**, and match the required-check names to your job names.
   - Private repository on Free: rulesets are not available. Copy `governance-pack/templates/ruleset-snapshot.md` to `docs/evidence/ruleset-snapshot.md`, fill the enforcer line, and record every merge there.

5. **Run the seven checks and record the result in `docs/evidence/INDEX.md`.** Each one exists because it caught a real defect in this pack's own history: a licence that was claimed and absent, a prompt register that was required and never written, a documented path that pointed at a file nobody had created.
   ```bash
   python3 governance-pack/scripts/validate_pack.py --root governance-pack   # structure, licence, version, secrets
   python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py'    # the checks can reject things
   python3 governance-pack/scripts/check_doc_paths.py --root governance-pack # every documented path exists
   python3 governance-pack/scripts/check_prompt_index.py --root .            # the register matches the prompt files
   python3 governance-pack/scripts/check_blackboard.py --root .              # deltas resolve, leases do not collide
   python3 governance-pack/scripts/check_release_manifest.py --root .       # each release digest reproduces from its tag
   python3 governance-pack/scripts/provenance_gate.py --root . --pr <n> --commit-sha <sha>   # once a PR exists
   ```
   Wire the first six into CI (`.github/workflows/ci.yml`): a check a human has to remember is a check that stops happening. The seventh needs a PR to join against.

6. **Do the first real change through the gates.** Pick something small but real, class 1 or 2: an issue from the task form, a branch, a run record, a PR with the evidence block, a review, a merge, and — if it is a release — a manifest. The first change is the training run; do not skip it because it is small.

---

## Path B — Repository read-only

The agent can read but not write. You are the hands.

1. Do steps 1–2 of Path A yourself (or paste the commands to a helper).
2. Paste this at the start of every agent session:

   ```text
   You are working in a governed repository. Read, in this order:
   GOVERNANCE.md, AGENTS.md, SCOPE.md, the active issue, and the matching skill under governance-pack/.
   You may not write files. For every artifact, output a fenced block whose first line is the exact
   path. Include a draft run record (docs/agent-runs/) and one State Delta (docs/blackboard/deltas/)
   with every change. Run no command you cannot verify; for anything you cannot run, write
   "unverified: <what a human must run>".
   Report shape: READY | UNVERIFIED | BLOCKED, blank line, then changed / evidence / provenance /
   orchestration / not checked, then "Skipped / not checked: … · Residual risk: …".
   ```

3. After each agent turn, save each block to its path, then run the checks yourself — all six from step 5 of path A, plus the gate once a PR exists:
   ```bash
   python3 governance-pack/scripts/provenance_gate.py --root . --pr <n> --commit-sha <sha>
   ```

4. Record `write_mode: human-applied` in the run record. The chain is still valid; the level is capped at 2 unless CI ran the checks.

---

## Path C — Chat-only

No repository access at all. The governance still works; it is slower and the ceiling is level 2.

1. Prepare one paste bundle per session (keep it under ~6,000 words):
   - `GOVERNANCE.md` (the rules), `AGENTS.md` (boundaries), `SCOPE.md`, the issue, and one skill body.
2. Ask for the artifacts you need as fenced blocks with exact paths — including a draft run record and a delta.
3. You commit every file and run every command. In the run record set `mode: chat-only`, `write_mode: human-applied`, and `cache_reuse: unverified`.
4. Never let the agent state that a check passed. Its action log records "attempted", "not run", or the output **you** pasted back.

Two things that keep chat-only honest: the requester field comes from the issue (not from the chat), and the prompt you pasted is saved as a versioned file in `prompts/` before the work starts, so Q3 has a real hash.

---

## Verify the installation

```bash
python3 governance-pack/scripts/validate_pack.py --root governance-pack   # pack integrity
python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py'    # validators can fail
python3 governance-pack/scripts/provenance_gate.py --root governance-pack/examples --pr 1 \
  --commit-sha a37d31f956abd28ce3803eccd11ab79cdd7fb68e                   # a resolved chain
```

Success is `PASS`, `OK`, and `PASS` respectively. Then break something on purpose in `governance-pack/examples/prompts/2026-12/impl-0001.md` and confirm the gate turns red. A gate you have never seen fail is not a gate.

## Rollback

The pack is additive. To remove it: `git revert <install commit>` and delete the folders you created. To remove only the strictness, lower the risk class thresholds in `GOVERNANCE.md` §4 — but keep the run record and the prompt register, because those are the parts that make the history explainable.
