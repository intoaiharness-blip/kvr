# Universal GitHub Governance Skill Pack

**Version 1.7.1** · vendor-neutral · free-tier-first · evidence-bound
**Path covered:** zero → shipment-ready, including the parts most packs skip: provenance you can audit, and orchestration economics for multi-agent work.

This pack is not a book about governance. It is eighteen skill files, a kernel, and a set of copy-ready artifacts that make one sentence true:

> A merged change can be explained from the repository alone — who asked, what the agent did, which model and prompt, who approved, what shipped, and what the agent could reach — by someone who was not there, after the AI vendor's logs are gone.

---

## 1. Start here (60 seconds)

```bash
# 1. Check the pack is complete and internally consistent
python3 governance-pack/scripts/validate_pack.py --root governance-pack

# 2. Prove the validators can actually reject something
python3 -m unittest discover -s governance-pack/scripts -p 'test_*.py' -v

# 3. See a fully resolved provenance chain in miniature
python3 governance-pack/scripts/provenance_gate.py --root governance-pack/examples --pr 1 \
  --commit-sha a37d31f956abd28ce3803eccd11ab79cdd7fb68e
```

All three should end in `PASS` / `OK`. If one fails, the pack — not your project — is wrong.

Then read `00-governance-kernel/SKILL.md`, and follow `INSTALL.md` for your situation.

## 2. The eighteen skills

| # | Skill | Makes this true | Free tier |
|---|---|---|---|
| 00 | [Governance kernel](00-governance-kernel/SKILL.md) | one operating model: source of truth, owners, gates, evidence levels, stop conditions | full |
| 01 | [Agent-ready culture](01-agent-ready-engineering-culture/SKILL.md) | the repository explains itself; corrections become rules | full |
| 02 | [Repository setup](02-repository-setup-for-agents/SKILL.md) | a clone is enough to start | full |
| 03 | [Issues agents can solve](03-issues-agents-can-solve/SKILL.md) | the task is bounded and the requester is recorded (Q1) | full |
| 04 | [Branches and integration](04-branches-and-integration/SKILL.md) | trunk is always releasable; one change, one SHA | full |
| 05 | [Pull requests](05-pull-requests-as-collaboration/SKILL.md) | the PR is the evidence container | full |
| 06 | [Actions quality gate](06-github-actions-quality-gate/SKILL.md) | the same checks decide every change, and they fail closed | partial |
| 07 | [Branch protection](07-branch-protection-merge-gate/SKILL.md) | a change cannot merge without its evidence | partial |
| 08 | [Agents in the loop](08-ai-coding-agents-in-the-loop/SKILL.md) | agent work is attributable and honest by construction (Q1, Q2, Q3, Q6) | full |
| 09 | [Agentic workflows](09-github-agentic-workflows/SKILL.md) | automation has a scope, a cap, an owner, and a brake | partial |
| 10 | [Reviewing AI code](10-reviewing-ai-generated-code/SKILL.md) | plausible-but-wrong is caught, not shipped | full |
| 11 | [Human review](11-code-review-human-discipline/SKILL.md) | the approval means a named person looked (Q4) | full |
| 12 | [Security and secrets](12-security-secrets-and-guardrails/SKILL.md) | a credential never lands where it can be copied from | partial |
| 13 | [Day-to-day running](13-running-the-project-day-to-day/SKILL.md) | status comes from the repository, not memory | full |
| 14 | [Measuring the workflow](14-measuring-and-improving-the-workflow/SKILL.md) | five delivery metrics and three orchestration metrics that change decisions | full |
| 15 | [Free-tier adaptation](15-free-tier-and-sandbox-adaptation/SKILL.md) | the pack runs on the plan and sandbox you actually have | full |
| 16 | [Evidence and attribution](16-evidence-retention-and-attribution/SKILL.md) | the six-question test, prompts, releases, retention (Q1–Q6) | full |
| 17 | [Memory and orchestration](17-memory-and-orchestration/SKILL.md) | no rebuilt prefix, no duplicate work, no memory pretending to be authority | partial |

Each skill carries: foundation decisions, an executable procedure with plain-language checks, GitHub mechanics, verification, free-tier and sandbox fallbacks, ratchet rules, its provenance contribution (which of Q1–Q6 it produces), and its memory-and-orchestration contribution.

## 3. What is inside

```
governance-pack/
├── README.md · INSTALL.md · manifest.json · CHANGELOG.md
├── ANALYSIS-agents-proposed-v3.md   # what was taken from the earlier pack, and what was fixed
├── AUDIT.md                          # the 26-item self-audit, answered with evidence
├── PROVENANCE.md                     # prior art, what was inspected, what was not
├── 00-… 17-…                         # the eighteen skills (one directory each)
│   └── 00-governance-kernel/references/   # truth table, risk classes, state artifacts
├── templates/                        # copy into your repo: AGENTS.md, GOVERNANCE.md, PR/issue
│                                     # templates, CI workflow, ruleset, run record, delta, lease,
│                                     # release manifest, prompt register, checklist
├── memory/                           # memory contract, policy, JSON schema
├── scripts/                          # six check scripts (validate_pack, provenance_gate,
│                                     # check_blackboard, check_doc_paths, check_prompt_index,
│                                     # check_release_manifest) + negative-control tests
└── examples/                         # one merged change, every artifact, gates passing
```

## 4. The rules that do the work

- **Attribution rule.** Every merged change answers six questions from durable records, joined by the commit SHA. Evidence lives in the repository, not in a vendor sandbox. Prompts are versioned. The capability snapshot is captured before the run. For risk class 2 and 3, a missing link means no merge.
- **Orchestration rule.** The repository is the source of truth; memory is an index. The immutable prefix is never rewritten; shared state is append-only; the active role is injected at the tail. Concurrency follows the backend tier. Agents exchange compact deltas. Verification is deterministic. Parallel work requires a lease.
- **No implementation claim without evidence.** *Done, fixed, passing, ready, secure* appear only next to the command and exit code that prove them.

## 5. Honesty about the platform

The free-tier table in `00-governance-kernel/references/free-tier-truth-table.md` was verified against the official documentation on **2026-12-25**. It says plainly what GitHub Free does **not** enforce (rulesets and branch protection on private personal repositories, secret scanning and code scanning outside public repositories) and what the compensating control is. Where a fact could not be verified — for example the exact workflow-log retention default — the pack says so and names the settings page that settles it.

The earlier draft of this specification claimed "2,000 Actions minutes/month" on Free. The current documentation prices GitHub Free at **$12 USD of included compute usage per month**. The number changed; the policy (hard cap, staggered jobs, no runaway matrix) did not, which is why the pack states the policy and cites the number.

## 6. What this pack does not do

- It does not make GitHub enforce anything your plan does not include. It names the gap and the human who covers it.
- It does not verify your product's behaviour. It verifies that your claims have commands behind them.
- It does not pick your AI vendor, memory service, or model. It requires that you record which one ran.
- It does not replace judgement on a class-3 change. It makes the judgement attributable.

## 7. Licence and reuse

MIT — `LICENSE` at the repository root and `governance-pack/LICENSE`, byte-compared by the validator so the two copies cannot drift. Copy the artifacts into your repository, edit the placeholders, keep the rules you can enforce, and delete what you cannot maintain. A rule nobody follows is worse than no rule, because it teaches readers to ignore the file.
