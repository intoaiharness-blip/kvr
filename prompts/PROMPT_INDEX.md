# Prompt Index

A prompt is a change: editing one requires a new file and a new row. No prompt files are registered yet.

| Hash (sha256) | Path | Version | Purpose | Created | Supersedes |
|---|---|---|---|---|---|

## Rules

1. Never edit a prompt file that a merged run record references. Add a new version and note which one it supersedes.
2. The hash in this table must match the file's SHA-256 and the `prompt_hash` in every run record that cites it.
3. Changing the immutable prefix artifacts (`docs/prefix/*`) requires a new prompt version even if the prompt text is unchanged.
4. A prompt change is risk class 2 minimum; a change to the charter is class 3.
