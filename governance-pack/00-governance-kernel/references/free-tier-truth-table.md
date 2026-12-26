# Free-Tier Truth Table (canonical copy)

**Verified:** 2026-12-25 by direct reading of the official documentation listed in the last column.
**Owner:** the repository owner (the human accountable for this repository).
**Re-verify:** before any plan change, and at least every 180 days. If a row changes, update this file first, then copy the block into `00-governance-kernel/SKILL.md` and `15-free-tier-and-sandbox-adaptation/SKILL.md` (the pack validator fails when the three copies drift).

**How to read this table.** "Available" means the control exists and can be enforced by GitHub. "Compensating control" means GitHub will not enforce it on that plan, so a named human must enforce it in writing with committed evidence. Never write a rule that assumes a control you cannot enforce.

<!-- FREE-TIER-TABLE:START -->
| Capability | GitHub Free · public repository | GitHub Free · private repository (personal account) | Verified source (2026-12-25) |
|---|---|---|---|
| Standard hosted runner minutes | Free; does not draw down included compute usage | Draws from **$12 USD/month included compute usage**, then billed to the account owner | Billing: `https://docs.github.com/en/billing/concepts/product-billing/github-actions`; Limits table: `https://docs.github.com/en/actions/reference/limits` |
| Included compute usage | $12 USD/month (shared with cloud sandbox usage) | $12 USD/month | Plans: `https://docs.github.com/en/get-started/learning-about-github/githubs-plans` |
| Artifact storage / cache storage | 500 MB artifacts · 10 GB cache per repository | 500 MB artifacts · 10 GB cache per repository | Limits: `https://docs.github.com/en/actions/reference/limits` |
| Concurrent hosted jobs | 20 total (5 macOS) on Free | 20 total (5 macOS) on Free | Limits (job concurrency table) |
| Workflow run log and artifact retention | Configurable in *Settings → Actions → General*; the exact default window is **unverified here** — read the value in your own repository settings before relying on it | Same | Resolution step: Settings → Actions → General → Artifact and log retention |
| Rulesets (branch/tag rules) | Available and enforced | **Not available** on a personal private repository; requires GitHub Pro/Team/Enterprise | Rulesets: `https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets` |
| Protected branches, required reviews, required status-check enforcement | Available and enforced | **Not available**; requires GitHub Pro/Team/Enterprise | Protected branches: `https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches` |
| CODEOWNERS file | Usable; enforcement depends on branch protection | File usable; automatic review request/enforcement not guaranteed without paid protection | Protected branches (required review by code owner) |
| Secret scanning (partner/provider patterns) | Runs automatically, free | Available only on organization-owned repos with GitHub Secret Protection (Team/Enterprise) | Secret scanning: `https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning` |
| Push protection | Verify in *Settings → Code security* (not verified in this session) | Not expected on Free; verify in settings | Resolution step: repository Settings → Code security and analysis |
| Code scanning (CodeQL or SARIF upload) | Available | Organization repos on GitHub Team/Enterprise with GitHub Code Security; **not** on a personal private repository | Code scanning: `https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning` |
| Dependabot alerts | Included on Free | Included on Free | Plans page (GitHub Free personal account features) |
| Deployment protection rules / required environment reviewers | Public repositories on Free | Not listed for Free; treat as unavailable and use a manual release sign-off | Plans page |
| GitHub Actions log as lasting audit record | Runs are re-runnable, logs are prunable, and repo deletion removes them | Same, and usage is metered | Billing + Actions docs; conclusion: **the committed run record is the primary evidence, Actions logs are supporting evidence** |
| Organization audit-log streaming | Not available on Free | Not available on Free | Plans page (Enterprise feature) |
| Ruleset state export | Export the JSON via *Settings → Rules → Export* or the REST API and commit it | No ruleset to export; commit the manual check record instead | This pack's compensating control in skill 07 |
| Memory service / vector database | Not provided by GitHub; vendor-dependent | Vendor-dependent | Verify licence, free-tier limits, self-host cost, and whether it needs a paid model key **before** recommending |
<!-- FREE-TIER-TABLE:END -->

## Rules that follow from the table

1. **A control you cannot enforce does not exist.** Replace it with a compensating control that produces a committed artifact and names the human who checks it.
2. **"The human remembers to check" is not a compensating control.** The compensating control must leave a file in the repository.
3. **Do not recommend a paid upgrade first.** Show the limitation, show the compensating control, then let the owner decide.
4. **A budget is a gate, not a preference.** On a private repository, a runaway matrix can consume the $12 monthly allowance and stop every future check. Cap matrix size and job count in the workflow itself.
5. **Public repositories are the cheap configuration.** If the code is publishable, a public repository on Free gives enforced rulesets, secret scanning, and unmetered standard runners. Choose repository visibility deliberately and record the reason in `docs/decisions/`.

## Why the earlier draft's numbers are corrected here

The earlier prompt revision stated "2,000 minutes/month, then blocked" for private repositories. The current official billing documentation prices GitHub Free at **$12 USD of included compute usage per month** and describes usage in US dollars, not in a minutes allowance. The pack uses the verified figure and keeps the *policy* (hard budget cap, staggered jobs, no runaway matrices) unchanged, because the policy survives a change in the number.
