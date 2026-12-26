# Provenance and prior art

Verified 2026-12-25 through the GitHub API and direct reading of each repository's README or skill files. **No upstream code is vendored in this pack.** Patterns were read, understood, and rewritten; attribution is recorded here so a reader can check the borrowing.

| Repository | Licence (verified) | What was inspected | Mechanism borrowed | Mechanism deliberately not adopted |
|---|---|---|---|---|
| `github/spec-kit` | MIT | README, process overview | separating a written specification from implementation phases, with templates per phase | its command surface and file layout are tied to one agent workflow |
| `RinDig/icm-architect` | MIT | README | **the "walk test"**: an agent with no memory must orient, act, and report status from the files alone — this became the cold-reader test in skill 01 and the two-minute provenance drill in skill 13 | numbered-folder-as-architecture (too rigid for a governance pack) |
| `rtk-ai/rtk` | Apache-2.0 (mixed BUSL editions noted) | README | token cost as a first-class engineering constraint → task budgets and the "chatty loop is a defect" rule in skill 17 | the tool itself; the pack must stay tool-free |
| `JuliusBrussee/caveman` | Apache-2.0 | README | "say less, read less" as a measurable discipline → compact State Deltas instead of transcripts | its benchmark claims are vendor-specific and were not reproduced |
| `headroomlabs-ai/headroom` | Apache-2.0 | README | context compression as an explicit layer → prefix stability and rolling compaction in skill 17 | any claim about compression ratios; the pack marks reuse `unverified` unless measured |
| `obra/superpowers` | MIT | `verification-before-completion`, `systematic-debugging`, `test-driven-development` (read 2026-12-25) | the three disciplines in 1.4.0: fresh-evidence gate, root-cause-before-fix loop, rule-with-a-failing-test | the plugin, its hooks, its subagent harness and its session tooling — none of it is adopted; the pack states the disciplines in its own words and checks them with its own scripts |
| `mattpocock/skills` | MIT | skill files and `writing-for-agents/SKILL.md` (read 2026-12-25) | two-axis review (standards vs spec), the `blocking:` / `question:` / `nit:` convention, handoff discipline; and the agent-document levers in `00-governance-kernel/references/writing-for-agents.md` (pointer budget, disclosure ladder, completion criteria, leading words) plus the PR merge-danger call in `templates/pull-request-template.md` | verbatim vendoring; the pack rewrote these as skills 10, 11 and 13, and wrote the writing standard in its own words — no text copied |
| `affaan-m/ecc` | MIT | README | the idea of an agent harness "operating system" with declared capabilities → `TOOL_SCHEMA.json` and the capability snapshot | the harness implementation |
| `PrimeIntellect-ai/prime-agent` (esp. `skills/skill-creator/SKILL.md`) | NOASSERTION — **no root licence detected by the API**, so nothing was copied | `skills/skill-creator/SKILL.md` | the Agent Skills layout and frontmatter rules: `name` must match the directory, lowercase/hyphen, `description` ≤1024 chars and required or the skill is silently not loaded | any of its code or Python-skill extension |
| `multica-ai/andrej-karpathy-skills` | NONE detected — nothing copied | — | the general "small, surgical, evidence-first" posture, which is already standard | everything else; no licence means no reuse |
| `dietrichgebert/ponytail` | MIT | README | minimal-diff discipline → the smallest complete change rule and the small-PR budget | tone and persona |
| `Graphify-Labs/graphify` | Apache-2.0 | README | code-graph retrieval as a possible memory backend | not adopted: no free-tier path verified for a zero-budget owner |
| `addyosmani/agent-skills` | MIT (verified from its `LICENSE` in a clone at `702dac3bb2282d8c88c003acb15070e21331cd08`, 2026-12-25) | `shipping-and-launch`, `security-and-hardening`, `constraint-driven-development`, `code-review-and-quality`, `documentation-and-adrs`, `doubt-driven-development`, `test-driven-development`, `debugging-and-error-recovery`, `ci-cd-and-automation`, `deprecation-and-migration` (read 2026-12-25) | the v1.7.0 production-readiness disciplines, in this pack's own words: threat-model before controls, constraints enforced by scripts with failing tests, dead-code and vacuous-gate hygiene, fail-closed CI templates, loud deprecation with a recovery path | its plugin/command/subagent machinery and all upstream text — nothing vendored; the mechanisms are already native to this pack's scripts |
| `mem0ai/mem0` | Apache-2.0 | README (multi-level user/session/agent memory; 2026 single-pass ADD-only extraction; library, self-hosted server, managed platform) | the memory-contract vocabulary: scopes, add/search/update/delete, retrieval budget, history for audit | the dependency. Skill 17 treats it as optional prior art and requires a licence/cost/self-host check before adoption |

## Standards and documentation consulted

| Source | Used for | Verified |
|---|---|---|
| GitHub Docs — Actions billing, plans, Actions limits | free-tier truth table | 2026-12-25 |
| GitHub Docs — about rulesets, about protected branches | what is enforceable per plan and visibility | 2026-12-25 |
| GitHub Docs — secret scanning, code scanning | availability by repository type | 2026-12-25 |
| GitHub Docs — workflow run logs | retention is configurable; exact default **not verified** | 2026-12-25 |
| Agent Skills specification (as described in `prime-agent`'s skill-creator) | frontmatter fields and naming rules | 2026-12-25 (secondary source) |
| JSON Schema Draft 2020-12 | `memory/schema.json` | standard, applied |

## The earlier scaffold's own provenance

The `.agents-proposed/` pack claimed verbatim MIT skills from `obra/superpowers` and `mattpocock/skills`, plus a clean-room rewrite of Karpathy's principles because that repository had no detectable licence. That bookkeeping was accurate and is preserved here as a record. This pack does not include those files, so it carries no downstream licence obligation from them; the pack itself is MIT.

## What was not inspected

- The internals of any AI provider's harness, cache implementation, or rate-limit policy. The pack describes tiers and fallbacks rather than asserting provider behaviour.
- Any paid plan's feature set beyond what the public documentation states.
- `mem0`'s source code. Only its README and API surface were read, which is why skill 17 says to verify version-specific behaviour before adopting it.
