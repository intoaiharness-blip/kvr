<!-- Place at SECURITY.md. GitHub surfaces this file in the repository's Security tab. -->

# Security policy

## Supported versions

| Version | Supported |
|---|---|
| `<current>` | yes |
| `<previous>` | security fixes only |
| older | no |

## Reporting a vulnerability

**Do not open a public issue.** Report privately through GitHub's *Report a vulnerability* button (Security → Advisories → Report a vulnerability), which works on public repositories on the Free plan.

Include: what you did, what happened, what you expected, and the smallest input that reproduces it. If you have a proof of concept, attach it; do not exploit the finding further than proving it.

**Response times, stated honestly:** acknowledgement within `<n>` working days, an initial assessment within `<n>`, and a fix or a written decision within `<n>`. A zero-budget project that promises hours it cannot keep is lying to the person reporting.

## Secrets

- A leaked credential is rotated, not deleted from history and hoped over. Deleting the commit is not a fix; the value stays in forks, caches and clones.
- Secrets live in GitHub Actions secrets or the environment, never in the repository, the tests, the run records, or a prompt file.
- If a secret reaches a run record, treat the record as compromised: rotate first, then correct the record with a new version that cites the old one.

## What this project does not do

<The threats you are explicitly not defending against, and why. Naming them is the point.>
