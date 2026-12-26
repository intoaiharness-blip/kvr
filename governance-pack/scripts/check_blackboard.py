#!/usr/bin/env python3
"""Validate the blackboard: deltas must be resolvable, leases must not collide.

Usage: python3 check_blackboard.py --root .
Exit codes: 0 = pass, 1 = fail, 2 = usage error.
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

DELTA_REQUIRED = (
    "delta_id", "task_id", "agent_role", "hypothesis", "files_touched", "patch_ref",
    "verification_command", "verification_result", "evidence_link", "confidence",
    "created_at", "expires_at",
)
LEASE_REQUIRED = ("lease_id", "task_id", "dedupe_key", "owner", "agent", "started_at", "expires_at")
PLACEHOLDER_RE = re.compile(r"<[^>]*>|TODO|TBD|FIXME")
BANNED_CONTENT = re.compile(r"(chain[- ]of[- ]thought|here is my (full )?reasoning|thinking:|system prompt)", re.IGNORECASE)
MAX_DELTA_CHARS = 4000
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")


def parse_flat_yaml(text: str) -> dict:
    data: dict = {}
    key = None
    for raw in text.split("\n"):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        item = re.match(r"^\s+-\s+(.*)$", raw)
        if item and key:
            data.setdefault(key, [])
            if isinstance(data[key], list):
                data[key].append(item.group(1).strip().strip('"').strip("'"))
            continue
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", raw)
        if match:
            key = match.group(1)
            value = match.group(2).strip().strip('"').strip("'")
            data[key] = value if value else []
    return data


def check_deltas(root: Path) -> list[str]:
    errors: list[str] = []
    folder = root / "docs" / "blackboard" / "deltas"
    if not folder.is_dir():
        return [f"docs/blackboard/deltas/ is missing: the blackboard is not installed here, "
                "so 'no delta problems' would be vacuous (see INSTALL.md step 2)"]
    for path in sorted(folder.glob("*.y*ml")):
        text = path.read_text(encoding="utf-8")
        if len(text) > MAX_DELTA_CHARS:
            errors.append(f"{path.name}: delta is {len(text)} chars (max {MAX_DELTA_CHARS}); use a diff reference, not a dump")
        if BANNED_CONTENT.search(text):
            errors.append(f"{path.name}: delta contains raw reasoning; deltas carry results, not chain-of-thought")
        data = parse_flat_yaml(text)
        for field in DELTA_REQUIRED:
            if field not in data or data[field] in ("", [], None):
                errors.append(f"{path.name}: missing required field '{field}'")
        for field in ("verification_command", "verification_result", "evidence_link"):
            value = data.get(field)
            if isinstance(value, str) and PLACEHOLDER_RE.search(value):
                errors.append(f"{path.name}: '{field}' is still a placeholder")
        link = data.get("evidence_link")
        if isinstance(link, str) and link and not PLACEHOLDER_RE.search(link):
            if not (root / link).exists():
                errors.append(f"{path.name}: evidence_link does not resolve: {link}")
        expires = data.get("expires_at")
        if isinstance(expires, str) and expires and not PLACEHOLDER_RE.search(expires):
            if not DATE_RE.match(expires):
                errors.append(f"{path.name}: expires_at is not an ISO date: {expires}")
    return errors


def check_leases(root: Path) -> list[str]:
    errors: list[str] = []
    folder = root / "docs" / "blackboard" / "leases"
    if not folder.is_dir():
        return [f"docs/blackboard/leases/ is missing: the blackboard is not installed here, "
                "so 'no duplicate leases' would be vacuous (see INSTALL.md step 2)"]
    active: dict[str, str] = {}
    for path in sorted(folder.glob("*.y*ml")):
        data = parse_flat_yaml(path.read_text(encoding="utf-8"))
        for field in LEASE_REQUIRED:
            if field not in data or data[field] in ("", [], None):
                errors.append(f"{path.name}: missing required field '{field}'")
        key = data.get("dedupe_key")
        released = data.get("released_at")
        is_active = not (isinstance(released, str) and released not in ("", "null", "None"))
        if isinstance(key, str) and key and is_active and not PLACEHOLDER_RE.search(key):
            if key in active:
                errors.append(f"{path.name}: duplicate dedupe_key '{key}' also held by {active[key]} (duplicate work)")
            else:
                active[key] = path.name
        expires = data.get("expires_at")
        if isinstance(expires, str) and DATE_RE.match(expires or ""):
            if expires[:10] < date.today().isoformat() and is_active:
                errors.append(f"{path.name}: lease expired on {expires[:10]} but was never released")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate blackboard deltas and leases.")
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"usage error: {root} is not a directory", file=sys.stderr)
        return 2
    errors = check_deltas(root) + check_leases(root)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: blackboard deltas resolve and no duplicate leases are active")
    return 0


if __name__ == "__main__":
    sys.exit(main())
