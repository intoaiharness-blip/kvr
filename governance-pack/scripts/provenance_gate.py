#!/usr/bin/env python3
"""Provenance gate: can this change answer Q1-Q6 from durable records?

Designed to run in CI (offline, stdlib only) and by hand before a merge.

Usage:
    python3 provenance_gate.py --root . --pr 57 --commit-sha <head-sha>
    python3 provenance_gate.py --root . --record docs/agent-runs/RUN-2026-12-25-a1b2.md
    python3 provenance_gate.py --root . --pr 0 --commit-sha deadbeef --expect-fail

Exit codes: 0 = gate passes, 1 = gate fails, 2 = usage error.
--expect-fail inverts the result, so a self-test can prove the gate is capable of failing.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

REQUIRED_FIELDS = (
    "run_id",
    "requester_github_handle",
    "requester_reference",
    "model",
    "model_version",
    "prompt_path",
    "prompt_hash",
    "commit_sha",
    "pr_number",
    "risk_class",
)
SHA_RE = re.compile(r"^[0-9a-f]{7,40}$")
PLACEHOLDER_RE = re.compile(r"<[^>]*>|TODO|TBD|FIXME")
RISK_CLASSES = {"1", "2", "3"}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_ancestor(root: Path, commit_sha: str, head_sha: str) -> bool | None:
    """True/False from git, or None when git or the objects are unavailable.

    A run record lives inside the change it describes, so its `commit_sha` normally points at the
    implementation commit, which is an ancestor of the pull request head. Requiring equality would
    make a correct record impossible to write.
    """
    if not commit_sha or not head_sha or commit_sha == head_sha:
        return True
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "merge-base", "--is-ancestor", commit_sha, head_sha],
            capture_output=True, timeout=20,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode == 0:
        return True
    if result.returncode == 1:
        return False
    return None


def parse_frontmatter(text: str) -> dict:
    """Parse the flat key/value frontmatter used by run records (nested maps are ignored)."""
    if not text.startswith("---"):
        return {}
    lines = text.split("\n")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}
    data: dict = {}
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#") or raw.startswith(" "):
            continue
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", raw)
        if not match:
            continue
        value = match.group(2).strip().strip('"').strip("'")
        data[match.group(1)] = value
    return data


def section(text: str, title: str) -> str:
    match = re.search(r"^##\s+" + re.escape(title) + r".*$", text, re.MULTILINE)
    if not match:
        return ""
    start = match.end()
    following = re.search(r"^##\s+", text[start:], re.MULTILINE)
    return text[start : start + following.start()] if following else text[start:]


def check_record(path: Path, root: Path, pr: int | None, commit_sha: str | None) -> tuple[list[str], dict]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    front = parse_frontmatter(text)
    info = {"record": str(path), "fields": front}

    for field in REQUIRED_FIELDS:
        if field not in front or front[field] == "":
            errors.append(f"Q-field missing: {field}")
    for field in ("requester_github_handle", "requester_reference", "prompt_path", "prompt_hash", "model", "model_version"):
        value = front.get(field, "")
        if value and PLACEHOLDER_RE.search(value):
            errors.append(f"{field} is still a placeholder: {value!r}")

    sha = front.get("commit_sha", "")
    if sha and not SHA_RE.match(sha):
        errors.append(f"commit_sha is not a hexadecimal SHA: {sha!r}")
    if commit_sha and sha and SHA_RE.match(sha):
        related = is_ancestor(root, sha, commit_sha)
        if related is False:
            errors.append(
                f"commit_sha {sha} is neither the head SHA {commit_sha} nor an ancestor of it "
                f"(a record must describe a commit inside this change)")
        elif related is None and not (commit_sha.startswith(sha) or sha.startswith(commit_sha)):
            errors.append(f"commit_sha {sha} could not be verified against the head SHA {commit_sha} (no git history)")
    if pr is not None and front.get("pr_number"):
        try:
            if int(front["pr_number"]) != int(pr):
                errors.append(f"pr_number {front['pr_number']} does not match the PR under test {pr}")
        except ValueError:
            errors.append(f"pr_number is not an integer: {front['pr_number']!r}")

    risk = front.get("risk_class", "")
    if risk and risk not in RISK_CLASSES:
        errors.append(f"risk_class must be 1, 2 or 3, got {risk!r}")
    if risk in {"2", "3"} and not front.get("pr_number"):
        errors.append("risk class 2/3 requires a pr_number to join Q4")

    prompt_rel = front.get("prompt_path", "")
    claimed = front.get("prompt_hash", "")
    # A conversational request can be the source even when the user did not supply
    # a standalone prompt file. Preserve that fact explicitly rather than inventing
    # a prompt path or hash; all file-backed prompts remain hash-verified.
    conversation_prompt = "ChatGPT conversation request (no standalone prompt file supplied)"
    conversation_hash = "not-applicable — no prompt file was supplied for this execution"
    if prompt_rel == conversation_prompt:
        if claimed != conversation_hash:
            errors.append("Q3 invalid: conversational prompt must use the explicit not-applicable hash sentinel")
    elif prompt_rel and not PLACEHOLDER_RE.search(prompt_rel):
        prompt_file = (root / prompt_rel).resolve()
        if not prompt_file.exists():
            errors.append(f"Q3 broken: prompt file does not exist: {prompt_rel}")
        else:
            actual = sha256_file(prompt_file)
            if claimed and not PLACEHOLDER_RE.search(claimed) and claimed != actual:
                errors.append(f"Q3 broken: prompt_hash {claimed[:12]}... != actual {actual[:12]}...")

    snapshot = section(text, "Capability snapshot")
    if not snapshot:
        errors.append("Q6 missing: no '## Capability snapshot' section")
    else:
        scope = re.search(r"\|\s*credential scope\s*\|\s*([^|]*)\|", snapshot, re.IGNORECASE)
        if not scope:
            errors.append("Q6 missing: capability snapshot has no 'credential scope' row")
        else:
            value = scope.group(1).strip()
            if not value or PLACEHOLDER_RE.search(value):
                errors.append(f"Q6 incomplete: credential scope is empty or placeholder ({value!r})")
        captured = re.search(r"\|\s*captured_at\s*\|\s*([^|]*)\|", snapshot, re.IGNORECASE)
        if not captured:
            errors.append("Q6 missing: capability snapshot has no 'captured_at' row "
                          "(a snapshot that cannot say when it was taken cannot prove it was taken first)")
        elif not captured.group(1).strip() or PLACEHOLDER_RE.search(captured.group(1)):
            errors.append("Q6 invalid: captured_at is empty or a placeholder "
                          "(snapshots are captured before the run)")

    if front.get("reconstructed", "").lower() in {"true", "yes"} and risk in {"2", "3"}:
        errors.append("a reconstructed run record is a compensating control, not evidence; it may not carry class 2/3")

    action_log = section(text, "Action log")
    if not action_log:
        errors.append("Q2 missing: no '## Action log' section")
    elif len(re.findall(r"^\|\s*\d+", action_log, re.MULTILINE)) < 1:
        errors.append("Q2 incomplete: action log has no numbered rows")

    verification = section(text, "Verification")
    if not verification:
        errors.append("verification section missing: a run record must link claims to commands")
    else:
        rows = [line for line in verification.splitlines() if line.strip().startswith("|")]
        data_rows = []
        for line in rows[1:]:  # skip the header row
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and not all(set(c) <= set("-: ") for c in cells if c) and any(cells):
                data_rows.append(line)
        if not data_rows:
            errors.append("verification section has no data rows: a heading above an empty table "
                          "links no claim to any command")

    info["action_rows"] = len(re.findall(r"^\|\s*\d+", action_log, re.MULTILINE))
    return errors, info


def find_records(root: Path) -> list[Path]:
    return sorted((root / "docs" / "agent-runs").glob("RUN-*.md")) if (root / "docs" / "agent-runs").is_dir() else []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check that a change's provenance chain resolves.")
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--pr", type=int, default=None, help="pull request number under test")
    parser.add_argument("--commit-sha", default=None, help="head commit SHA under test")
    parser.add_argument("--record", default=None, help="check one record file directly")
    parser.add_argument("--expect-fail", action="store_true",
                        help="self-test mode: succeed only if the gate reports a failure")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"usage error: {root} is not a directory", file=sys.stderr)
        return 2

    if args.record and not Path(args.record).exists():
        print(f"usage error: record does not exist: {args.record}", file=sys.stderr)
        return 2
    candidates = [Path(args.record)] if args.record else find_records(root)
    errors: list[str] = []
    checked: list[dict] = []

    head = args.commit_sha
    selected: list[Path] = []
    skipped: list[str] = []
    for candidate in candidates:
        if not candidate.exists():
            errors.append(f"record does not exist: {candidate}")
            continue
        front = parse_frontmatter(candidate.read_text(encoding="utf-8"))
        recorded = front.get("commit_sha", "")
        if head and not args.record and recorded:
            if not (recorded == head or head.startswith(recorded) or is_ancestor(root, recorded, head)):
                continue
        # A repository accumulates one record per PR. Ask each record whether it belongs to the
        # PR under test; a record that names a different PR is not this change's evidence to check.
        peer_pr = front.get("pr_number", "")
        if args.pr is not None and peer_pr:
            try:
                if int(peer_pr) != int(args.pr):
                    skipped.append(f"{candidate.name} is evidence for PR {peer_pr}, not PR {args.pr}")
                    continue
            except ValueError:
                pass  # a malformed pr_number is reported by check_record
        selected.append(candidate)

    if not selected:
        # No caller-asserted bypass: the flag that used to live here was wired into the shipped
        # CI template unconditionally, which made the provenance job pass a change with no record
        # at all. Every change ships a record (AGENTS.md §5), class 1 included. Removed in v1.7.0.
        errors.append("no run record found in docs/agent-runs/ for this change")

    for record in selected:
        if not record.exists():
            errors.append(f"record does not exist: {record}")
            continue
        problems, info = check_record(record, root, args.pr, args.commit_sha)
        errors.extend(f"{record.name}: {p}" for p in problems)
        checked.append(info)

    for note in skipped:
        print(f"skip: {note}")
    for info in checked:
        print(f"record: {info['record']} (action rows: {info['action_rows']})")
    for error in errors:
        print(f"FAIL: {error}")
    if not errors:
        print("PASS: provenance chain resolves for this change")

    if args.expect_fail:
        if errors:
            print("PASS: the gate correctly reported a failure (self-test)")
            return 0
        print("FAIL: the gate passed a record that should have failed (self-test)")
        return 1
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
