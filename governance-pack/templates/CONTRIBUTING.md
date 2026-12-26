<!-- Place at CONTRIBUTING.md. -->

# Contributing

## The loop

1. **An issue with a boundary.** Acceptance criteria, non-goals, the files you may touch, the command that proves it works, and a risk class (1–3). `GOVERNANCE.md` §4 defines the classes.
2. **A branch from `main`**, one issue per branch, with a lease if an agent is working on it (`docs/blackboard/leases/`).
3. **A pull request from the template**, every section filled or marked not-applicable *with a reason*.
4. **Evidence, run in this session.** A command and its exit code. `should pass` is not a result. Anything you did not run goes in `Skipped / not checked`.
5. **A merge by someone who is not the author.** With a merge commit: records join on commit ancestry, and squash discards the commits they cite.

## What gets a change sent back

- Evidence that was not run, or was run against a different revision.
- A change outside the issue's file boundary without a `SCOPE-CHANGE` note.
- A run record with a `commit_sha` that is not inside the change.
- A new rule with no test that can fail.
- Secrets, tokens, personal data, or a whole third-party document in the diff.

## Where things live

| Path | What |
|---|---|
| `docs/agent-runs/` | one run record per PR |
| `docs/blackboard/` | deltas (results) and leases (who is working) |
| `docs/evidence/INDEX.md` | gate results, retention rules, provenance drills |
| `docs/decisions/` | ADRs — anything a future reader would otherwise have to guess |
| `prompts/` + `PROMPT_INDEX.md` | versioned prompts; a prompt is immutable once cited |

## Reporting a security problem

See `SECURITY.md`. Do not open a public issue for a vulnerability.
