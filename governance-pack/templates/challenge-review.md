<!-- Place at docs/reviews/CHALLENGE-<yyyy-mm-dd>-<id>.md. Used when no second human exists. -->

# Challenge review — <change id>

**What this is.** A second pass over a change, briefed to break it rather than confirm it. It is not a second opinion: the same author can be wrong twice, and one context cannot see its own blind spot. It raises the cost of shipping a wrong change; it does not restore a second human.

**What it is not.** Approval. The owner still decides, and the risk stays with the owner.

## The change under attack

- PR: `#<n>` · risk class: `<1|2|3>`
- Claim under test: `<the one sentence the change asserts is now true>`

## Attacks run, in order, worst first

| # | Attack | Result | What it proves or leaves open |
|---|---|---|---|
| 1 | Break the rule and check the check fails (negative control) | `<command> → exit <code>` | `<the rule can fail>` |
| 2 | Feed the check the artifact it should reject (a placeholder, a wrong hash, a stale tag) | `<command> → exit <code>` | |
| 3 | Re-run the author's own reproduction command from a clean clone | `<command> → exit <code>` | |
| 4 | Read the claim and look for the word the claim cannot survive ("reproducible", "enforced", "audited") | `<finding>` | |
| 5 | Ask what a hostile adopter does with the instruction as written | `<finding>` | |

## What survived

<The claims that held, and the command that shows it.>

## What broke

<The defect found, the fix, and whether the fix itself has a check. "Nothing broke" is an answer, and a rare one — if it is your answer, say what you would have expected to break.>

## Blind spots of this review

<What this pass could not see: the same author's assumptions, the untested runtime, the human factors. Naming them is the difference between a review and a ritual.>

## Verdict

`<holds | holds with the noted fix | does not hold>` — and the owner's decision, recorded in the PR body.
