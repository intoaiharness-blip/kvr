# Review Checklist

<!-- Place at .github/review-checklist.md. Versioned on purpose: the ratchet edits this file, not someone's memory. -->

## Order (do not reorder — behaviour before style)

1. Acceptance criteria: every `AC-n` has a verdict with `file:line`.
2. Reviewer ran at least one check; the command and result are in the review.
3. Plausible-but-wrong traps (below).
4. Boundaries and data flow: what new data does this read, write, or send?
5. Failure handling: dependency down, malformed input, missing credential.
6. Provenance join resolves from files.
7. Tests prove the requirement, not the implementation (one test must fail without the change).
8. Style and naming — last, and always labelled `nit:`.

## Plausible-but-wrong traps

| Trap | Cleared by |
|---|---|
| Invented API or parameter | the official doc line, or local type / `--help` output, pasted |
| Silent fallback (`except: pass`, default masking failure) | an explicit error path plus a test |
| Over-broad permission (`write-all`, admin scope, disabled check) | the minimum scope and a one-line justification |
| Missing negative test | a failing-input test with its expected error |
| Scope creep (unrequested refactors) | removed, or a separate issue |
| Hallucinated dependency | registry page + lockfile diff |
| Fabricated verification ("tested manually") | a command and its output, or the claim is deleted |
| Comment describes intent, not behaviour | comment matches the code, or is removed |

## Human accountability (class 2 and 3)

- [ ] Security boundary: does this change who can do what, or what leaves the system?
- [ ] Data migration: does stored shape or meaning change, and can it be rolled back?
- [ ] User-visible behaviour: did the reviewer observe the effect, not only the tests?
- [ ] Release risk: blast radius and recovery time if this is wrong.
- [ ] Every blocking comment names the evidence that would clear it.
- [ ] `Not checked: …` stated at the end.

## Ratchet

When a defect escapes, add one line to this file or one check to CI. A defect that escapes twice is a process failure, not bad luck.
