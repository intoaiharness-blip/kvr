# Worked example — one change, every artifact

This folder is a miniature repository containing the exact artifacts one merged change produces. Run the gate against it to see what "the chain resolves" looks like before you install the pack in a real repository.

```bash
# 1. Provenance: does this change answer Q1-Q6?
python3 ../scripts/provenance_gate.py --root . --pr 1 --commit-sha a37d31f956abd28ce3803eccd11ab79cdd7fb68e

# 2. Blackboard: do deltas resolve, and is any lease duplicated?
python3 ../scripts/check_blackboard.py --root .

# 3. The hash in the record must equal the real prompt file
sha256sum prompts/2026-12/impl-0001.md
```

Then break something on purpose — change one character in the prompt file, or blank the `credential scope` row — and run the gate again. A gate you have never seen fail is not a gate.

| File | Answers |
|---|---|
| `prompts/2026-12/impl-0001.md` | Q3 |
| `docs/agent-runs/RUN-2026-12-25-a1b2.md` | Q1, Q2, Q3, Q6 |
| `docs/blackboard/deltas/DELTA-2026-12-25-0007.yaml` | Q2 |
| `docs/blackboard/leases/LEASE-ISSUE-42-1.yaml` | duplicate-work control |
| `docs/releases/v0.1.0.md` | Q5 |

Q4 is the GitHub review record; it cannot exist outside GitHub, which is exactly why the run record carries `pr_number`.
