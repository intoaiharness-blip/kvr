#!/usr/bin/env python3
"""Check that the prompt register matches the prompt files.

A run record is only evidence if the prompt it cites can still be resolved. That needs two
things: every prompt file listed, and every listed hash equal to the file's real hash.
Both are cheap to check and easy to drift, so they are checked here rather than promised.

Usage:
    python3 scripts/check_prompt_index.py --root .
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

ROW = re.compile(r"^\|\s*`([0-9a-f]{64})`\s*\|\s*`([^`]+)`\s*\|", re.MULTILINE)


def check(root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []
    index = root / "prompts" / "PROMPT_INDEX.md"
    if not index.exists():
        return ["prompts/PROMPT_INDEX.md is missing: nothing resolves a cited prompt hash"], notes

    found = ROW.findall(index.read_text(encoding="utf-8"))
    rows: dict[str, str] = {}
    for digest, path in found:
        if path in rows:
            errors.append(f"the prompt register lists {path} more than once (duplicate row); "
                          "a later correct row must not hide an earlier stale one")
        rows[path] = digest
    files = {str(p.relative_to(root)) for p in (root / "prompts").rglob("*.md")
             if p.name != "PROMPT_INDEX.md"}

    for path in sorted(files - set(rows)):
        errors.append(f"{path} is not in the prompt register (add a row with its sha256)")
    for path in sorted(set(rows) - files):
        errors.append(f"the prompt register lists {path}, which does not exist")
    for path in sorted(files & set(rows)):
        actual = hashlib.sha256((root / path).read_bytes()).hexdigest()
        if rows[path] != actual:
            errors.append(f"{path}: registered hash {rows[path][:12]}… != actual {actual[:12]}… "
                          "(a prompt file is immutable; add a new version instead of editing it)")
    notes.append(f"prompt rows checked: {len(files)}")
    return errors, notes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the prompt register against the prompt files.")
    parser.add_argument("--root", default=".", help="repository root")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    errors, notes = check(root)
    for note in notes:
        print(f"note: {note}")
    for error in errors:
        print(f"FAIL: {error}")
    if errors:
        return 1
    if "prompt rows checked: 0" in notes:
        print("PASS: no prompt files yet; the register exists and the first prompt must add a row")
    else:
        print("PASS: every prompt file is registered and every registered hash matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
