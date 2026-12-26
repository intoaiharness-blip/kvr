# Writing the pack's own documents

This is the standard every file in this pack is written to: eighteen `SKILL.md` bodies, the templates, and the pointers that reach them. It exists because the pack is not a book for humans to skim — it is material an agent loads, follows, and is *changed by*, so the writing is the mechanism.

Read it before editing a skill, a template, or `AGENTS.md`.

## The two loads

- **Context load** — what is always in the agent's window: a skill's `description`, a line in `AGENTS.md`, a pointer. Paid on every turn, whether or not it fires.
- **Cognitive load** — the human's cost of remembering which document exists and when to reach for it. The human is the index. Spend this where human judgement matters; remove it elsewhere.

A `description` is the most expensive line in the pack. The validator enforces a **20-word budget**; the body carries the detail, one heading away. Write it front-loaded with the word that should trigger it, list the *branches* that should trigger it rather than the capabilities it contains, and cut anything the body already says.

## The disclosure ladder

1. **In-file step** — what the agent does, in order. The top of the ladder.
2. **In-file reference** — rules consulted on demand, beside the step that needs them.
3. **Disclosed reference** — pushed into another file behind a pointer, loaded only when it fires.

The test is the branch: inline what every branch needs, disclose what only some branches reach. Reference that should be disclosed buries the steps; steps that should be inlined get skipped.

## Completion criteria

Every step ends with something that tells the agent the step is done — the pack writes these as `*Check:*` lines. A criterion is only a lever if it is **checkable** (done is distinguishable from not-done) and **demanding** ("every modified file accounted for", not "produce a list"). A vague bound invites premature completion: the agent ends the step because ending feels like progress.

## Leading words

A compact word the model already thinks with — *ratchet*, *lease*, *door* — repeated as a token, never as a sentence. It accumulates a definition across the pack and recruits priors the model already holds. When a passage spells out a triad at three sites, look for the one word that retires it. Never coin a word when a pretrained one exists: you would pay in definition tokens what the pretrained word gives free.

## Framing

State the target behaviour, not the prohibition: a ban names the thing it forbids, which makes it *more* available, not less. One exception is deliberate and stays: each skill's **"Do not use this skill to"** line is a routing table, and every entry in it names where the reader should go instead. A ban with a redirect is a pointer; a bare ban is noise.

## Pruning

- **One source of truth per meaning.** Two copies of a rule drift; the validator only catches the copies it knows about (the truth table is the deliberate exception — three copies, byte-compared on every run, because an adopter needs the table inline).
- **The environment is a source too.** A document that restates `manifest.json`, the directory layout, or `--help` output is a cache. Cache only the expensive lookups: the reason behind a choice, the convention nobody wrote down, the gotcha no config confesses.
- **Hunt no-ops.** A sentence the model already obeys by default costs load to say nothing. When one fails, delete the sentence rather than trim its words.
- **Sediment is the default fate.** Lines settle because adding feels safe and removing feels risky, until someone must core down through them to find what is still live. Every version bump is an invitation to check what the last one left behind.

## What this pack does not do

- **Invocation control (`disable-model-invocation`) is not used.** It would let a skill stay out of the agent's reach until a human types its name, saving context load. The field is provider-specific today, and this pack is vendor-neutral by design. Revisit when the Agent Skills specification defines invocation control; until then, the budget above is the control.
- **Skills are not split for invocation.** The pack splits by lifecycle phase (00–17), because a phase is what the owner schedules. The README index is the router.

## Provenance

Derived from the levers in [`mattpocock/skills`](https://github.com/mattpocock/skills) — `skills/productivity/writing-for-agents/SKILL.md` and its `SKILL-MECHANICS.md` (MIT, read 2026-12-25). Patterns and vocabulary only: no text was copied, and the 20-word budget, the routing exception, and the rejection of invocation control are this pack's own positions.

*Check:* `python3 scripts/validate_pack.py --root .` reports no description over the budget and no skill version drifting from `manifest.json`.
