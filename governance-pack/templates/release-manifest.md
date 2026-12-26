# Release v<semver> — <yyyy-mm-dd>

<!--
Phase A: commit this manifest in the release PR before the tag exists.
Phase B: the tag push triggers intermediate verification of tag target, tree digest and ancestry.
Phase C: append the exact 40-character tag_commit SHA in a docs-only follow-up commit;
strict main-push CI verifies the final binding.
-->

## Identity

| Field | Value |
|---|---|
| Tag | `v<semver>` — <plain explanatory note, optional> |
| `source_commit` (full 40-character SHA whose governance-pack subtree is digested) | `<40-char SHA>` |
| `tag_commit` (exact commit SHA resolved by the release tag; Phase A: `PENDING`) | `PENDING` |
| Artifact | `governance-pack/` |
| Artifact digest (sha256) | `<64-character SHA-256 of git ls-tree -r <source_commit>:governance-pack output>` |
| Reproduce | `git ls-tree -r <source_commit>:governance-pack | sha256sum`; compare the same digest at `<tag>` |
| Build identity | `<workflow run URL / local build command>` |
| Ruleset snapshot | `docs/evidence/ruleset-snapshot.md` (or `n/a — plan does not support rulesets`) |
| SBOM reference | `<path or "not produced — reason">` |
| Evidence index row | `docs/evidence/INDEX.md#<anchor>` |

### Release binding procedure

1. In Phase A, use the full source commit SHA and content digest. Set `tag_commit` to literal `PENDING` because the release tag does not exist yet.
2. Pull-request CI may use `--allow-pending-tags`. It must say `PASS-WITH-PENDING`; only the source commit and source-tree digest are verified.
3. Merge the PR and create the tag at the intended release commit. Do not move an existing tag.
4. The tag-push workflow runs `--allow-tag-event <tag>`. It must verify the concrete tag target, tagged-tree digest, and source ancestry, then report only `PASS-TAG-EVENT`.
5. Resolve the tag to its commit SHA and replace `PENDING` with that exact 40-character SHA in a docs-only follow-up commit.
6. Strict main-push CI must pass without pending/tag-event exceptions and verify the committed binding against the tag ref.

A digest establishes identity/integrity of the declared tree; it does not establish that the contents are correct or safe.

## Provenance join (Q5)

- Requester of the headline change: `@<handle>` (`issue #<n>`)
- Run records included: `docs/agent-runs/RUN-*.md` (`<count>`)
- Prompts used: `<paths + hashes>`
- Approving review: `<PR #n, reviewer handle, date>`

## What ships

- `<user-visible change, one line>`

## Verification performed

| Check | Command | Result |
|---|---|---|
| tests | `<command>` | <n> passed, exit 0 |
| provenance | `python3 governance-pack/scripts/provenance_gate.py ...` | exit 0 |
| release identity | `python3 governance-pack/scripts/check_release_manifest.py --root .` | exit 0 |

## Known limitations

- `<what is deliberately not covered>`

## Rollback

```bash
<exact revert or redeploy command>
```

Irreversible effects: `<data migrations, external side effects, or "none">`

## Security blockers

- [ ] no known critical vulnerability in shipped dependencies
- [ ] no live secret in history
- [ ] no unauthorised data flow
- [ ] no unapproved trust boundary
- [ ] no poisoned memory entry that is load-bearing

`Skipped / not checked: <items or none> · Residual risk: <items or none>`
