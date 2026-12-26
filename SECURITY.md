# Security policy

## Supported versions

| Version | Supported |
|---|---|
| current repository revision | yes |
| previous repository revision | security fixes only after owner review |
| older | no |

## Reporting a vulnerability

**Do not open a public issue.** Report privately through GitHub's *Report a vulnerability* button (Security → Advisories → Report a vulnerability), which is available for public repositories.

Include what you did, what happened, what you expected, and the smallest input that reproduces it. Do not exploit the finding further than proving it.

**Response times:** not established. No acknowledgement, assessment, or fix SLA is claimed until the owner defines one.

## Secrets

- A leaked credential is rotated, not merely deleted from history.
- Secrets belong in GitHub Actions secrets or an equivalent secret store, never in the repository, tests, run records, or prompt files.
- If a secret reaches a run record, treat the record as compromised: rotate first, then correct the record with a new version that cites the old one.

## What this project does not do

No project-specific threat model has been defined. The pack validator performs a basic secret-pattern scan; it is not a complete security audit, dependency scan, or secrets-scanning service.
