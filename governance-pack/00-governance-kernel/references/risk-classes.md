# Risk Classes (canonical copy)

Every gate in this pack is scaled by one thing: the risk class of the change. A change has exactly one class, assigned at intake (G1) and re-checked at merge (G5). The class decides which provenance questions are mandatory, which gates cannot be skipped, and who must sign.

| Class | Name | What it covers | Mandatory provenance | Merge authority | Minimum evidence level |
|---|---|---|---|---|---|
| **1** | Low | Documentation, comments, formatting, test-only changes, dependency **patch** with no API change, copy edits, internal scripts with no side effects | Q1, Q2, Q4 (Q3 and Q6 mandatory whenever an agent touched the change) | Owner may self-merge after CI is green | 2 (local execution) |
| **2** | Moderate | Application behaviour change, new dependency or licence, CI/workflow change, repository template, non-auth user-facing feature, backwards-compatible schema change, agent/skill/prompt change | Q1, Q2, Q3, Q4, Q6 | Owner or delegated maintainer, after a review that is not the author | 3 (CI verification) |
| **3** | High | Authentication, authorisation, secrets or credential handling, payments, personal or regulated data, destructive operations, data migration, release or deployment configuration, branch protection/ruleset changes, `AGENTS.md` / `GOVERNANCE.md` / prompt-charter changes, breaking public API | Q1–Q6 **including a release manifest join** | Owner, in writing, after two independent reviews where a second human exists | 4 (independent review + production-like verification) |

## Classification rules

1. **When in doubt, choose the higher class.** Downgrading needs a written reason in the PR, not a feeling.
2. **A class-3 change cannot be split into class-1 changes to avoid the gate.** If the parts only make sense together, the class travels with the intent.
3. **Any change that touches a prompt, a skill, or an agent instruction is class 2 minimum.** Those files are executable governance, not documentation.
4. **Any change that touches the evidence mechanism itself** (`docs/agent-runs/`, `prompts/`, `docs/blackboard/`, `docs/releases/`, the CI workflow that checks them) is **class 3**. Otherwise the control can be edited away by the party it controls.
5. **`HOTFIX` is a class, not a licence.** During an active outage or a leaked secret, containment comes first, but the full record is backfilled within 24 hours and the backfill is labelled as a compensating control (see skill 07).

## Continuity with the earlier pack

If you are migrating from the earlier scaffold, its `Risk Tier 0–1` maps to class 1, `Tier 2` to class 2, `Tier 3` to class 3, and `HOTFIX` stays `HOTFIX`. The names changed so that the class is a property of the change's blast radius, not of a template's size.
