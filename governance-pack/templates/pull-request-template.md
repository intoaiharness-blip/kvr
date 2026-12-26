<!-- Place at .github/pull_request_template.md -->

## What changed

<One paragraph. User-visible effect first.>

## Why

Closes #<issue>

<One or two sentences on the problem. Link the ADR if this is class 3: `docs/decisions/ADR-NNNN-*.md`.>

**Risk class:** `<1 | 2 | 3>` · **Files in scope:** `<from the issue>` · **Changed lines:** `<n>` (budget 400)

**Merge danger:** `<one-way door | two-way door>` · **Blast radius:** `<who or what breaks if this is wrong: this repo only | every adopter's repo | consumers of the artifact | data that cannot be restored>`

Smallest visual that makes the change obvious (a diff, a tree, a call tree, or pseudocode — one is enough, skip if prose already does it):

```diff
<...>
```

## Evidence

- [ ] Issue verification command: `<command>` → `exit <code>`
- [ ] Project tests: `<command>` → `<n> passed, exit <code>`
- [ ] Build: `<command>` → `exit <code>`
- [ ] Secrets scan: `gitleaks git --config .gitleaks.toml --redact -v .` → `exit <code>`
- [ ] CI run: `<URL>`
- [ ] Visual change (if any): screenshot with the command that produced it

```text
<paste the actual output signature here: counts, exit codes>
```

Each line above was run on this revision, in this session. A previous run, a partial run, and "should pass" are not evidence.

Anything not run:

```text
not run: <what> because <reason>
```

## Provenance (Q1–Q6)

| Question | Answer |
|---|---|
| Q1 requester | `@<handle>` — `<issue # / reference>` |
| Q2 action log | `docs/agent-runs/RUN-<date>-<id>.md` |
| Q3 model + prompt | `<model> <version>` · `prompts/<yyyy-mm>/<task>-<version>.md` · hash `<sha256>` |
| Q4 merge approver | *filled at merge*: `@<handle>` |
| Q5 release manifest | `docs/releases/v<semver>.md` (class 3 required) |
| Q6 capability snapshot | `present` — credential scope: `<summary>` |

## Orchestration

| Field | Value |
|---|---|
| Backend tier | `<local | free-hosted | unknown>` |
| Concurrency | `slot <n>/<cap>` |
| Cache reuse | `<number or the word unverified>` |
| Memory writes | `<n>` — evidence: `<paths or none>` |
| Blackboard deltas | `<paths>` |
| Lease | `docs/blackboard/leases/LEASE-*.yaml` |
| Budget used | `<tool calls>/<cap>`, `<minutes>/<cap>` |

## Security and data impact

- Touches auth, secrets, personal data, or permissions: `<yes/no>`
- If yes: reviewer `<handle>`, boundary described in `<ADR/path>`
- New data flows: `<none | described>`

## Known limitations

- `<what was not tested and what could break>`

## Rollback

```bash
<exact revert or redeploy command>
```

## Checklist

- [ ] No secrets, keys, or personal data in the diff, the logs, or the PR body
- [ ] Changed files are a subset of the issue's file scope (or a SCOPE-CHANGE is recorded)
- [ ] Tests were executed, not merely generated, and every evidence line was run after the last edit it covers
- [ ] The author is not the approver
- [ ] No memory entry was written without an evidence link
- [ ] The run record's `commit_sha` names a commit inside this change (head or ancestor)

`Skipped / not checked: <items or none> · Residual risk: <items or none>`
