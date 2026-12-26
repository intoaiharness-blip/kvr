# Blackboard

<!-- Place at docs/blackboard/README.md. Two folders, two jobs. Neither is the source of truth: the repository and its commits are. -->

## `deltas/` — what happened, compactly

One file per verified task result: `DELTA-<yyyy-mm-dd>-<id>.yaml` (template: `state-delta.yaml`). A delta carries the hypothesis, the files touched, a diff reference, the verification command **and its result**, and the evidence link. It does not carry reasoning, transcripts, or full files — `check_blackboard.py` rejects both.

## `leases/` — who is working on what

One file per claimed task: `LEASE-<task>-<n>.yaml` (template: `task-lease.yaml`). A live lease blocks a second session from starting the same task. Release is an annotation (`released_at`, `release_reason`), never a deletion.

## Read before you claim

1. `grep -r "dedupe_key" leases/` — is someone else already on this task?
2. `ls deltas/ | tail -5` — what was just learned that changes the plan?

## Rules

- Deltas are append-only. A correction is a new delta that cites the one it supersedes.
- A lease has an expiry. An expired lease that was never released is a defect, not a reservation.
- Nothing here is evidence on its own: a delta without a resolving commit and a real command is decoration.

Generated and read by `governance-pack/scripts/check_blackboard.py`.
