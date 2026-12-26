# Evidence Index

<!-- Place at docs/evidence/INDEX.md. One row per release and per gate result. Append-only. -->

| Date | What | Command / check | Result | Link |
|---|---|---|---|---|
| <yyyy-mm-dd> | clean-checkout test | `<install && test>` | exit 0 | `<commit sha>` |
| <yyyy-mm-dd> | settings evidence | plan + visibility + which controls are enforced | recorded | `docs/evidence/ruleset-snapshot.md` and the next ADR in `docs/decisions/` |
| <yyyy-mm-dd> | release v<semver> | `sha256sum <artifact>` | `<digest>` | `docs/releases/v<semver>.md` |
| <yyyy-mm-dd> | provenance drill | Q1–Q6 answered for `<merge sha>` in <n> minutes | pass/fail | `<answers below>` |

## Provenance drill log

### <yyyy-mm-dd> — merge `<sha>`

- Q1 requester: @<handle>, issue #<n>
- Q2 action log: `docs/agent-runs/RUN-….md`
- Q3 model + prompt: `<model/version>`, `<prompt path>` @ `<hash>`
- Q4 approver: @<handle>, `<review date>`
- Q5 release: `docs/releases/v<semver>.md`, digest `<sha256>`
- Q6 capability: `credential_scope` = `<summary>`
- Time taken: `<minutes>`

## Retention

| Artifact | Kept for | Then | Why |
|---|---|---|---|
| Run records (`docs/agent-runs/`) | forever | — | the primary audit record; cheap, and the only thing that survives a vendor change |
| Release manifests (`docs/releases/`) | forever | — | what shipped and its digest |
| Prompt files (`prompts/`) | forever | never edited; add a version | a merged record cites a hash that must stay resolvable |
| Blackboard deltas | 90 days | summarised into the monthly metrics or an ADR, then removed | compact by design; the commit and the run record carry the durable part |
| Task leases | 90 days after release | removed | they prove no duplicate work; only the recent window matters |
| Raw transcripts, screenshots, full third-party documents | never committed | commit the hash and the reference instead | privacy, size, and the licence of the original |

Owner of this policy: @<handle> · Last reviewed: <yyyy-mm-dd> · Deltas older than the window are removed in the same PR that summarises them.
