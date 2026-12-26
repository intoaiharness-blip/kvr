#!/usr/bin/env python3
"""Verify release-manifest source, tag identity, and artifact digest.

For each docs/releases/v<semver>.md, this check requires one unambiguous identity
row for the digest, source commit, release tag, and tag commit (or PENDING before
the tag exists). Identity labels and values are parsed from Markdown table cells,
not matched by a narrow whole-line regular expression.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

SHA40 = re.compile(r"^[0-9a-f]{40}$")
SHA64 = re.compile(r"^[0-9a-f]{64}$")
SEMVER_TAG = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")
VERSION_TOKEN = re.compile(r"(?<![A-Za-z0-9])v[0-9]+\.[0-9]+\.[0-9]+(?![A-Za-z0-9])")


def _git(root: Path, *args: str) -> tuple[int, str]:
    try:
        proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                              text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return 127, ""
    return proc.returncode, proc.stdout


def _cells(line: str) -> list[str] | None:
    """Split a simple Markdown table row into cells, respecting escaped pipes."""
    stripped = line.strip()
    if not stripped.startswith("|"):
        return None
    parts: list[str] = []
    current: list[str] = []
    escaped = False
    for char in stripped:
        if char == "|" and not escaped:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(char)
        if char == "\\" and not escaped:
            escaped = True
        else:
            escaped = False
    if current:
        parts.append("".join(current).strip())
    if parts and parts[0] == "":
        parts = parts[1:]
    if parts and parts[-1] == "":
        parts = parts[:-1]
    return parts


def _normalise_label(value: str) -> str:
    value = value.replace("`", "").strip().lower()
    return re.sub(r"[^a-z0-9]+", "_", value).strip("_")


def _identity_rows(text: str, field: str) -> list[tuple[str, str]]:
    """Return every row whose label cell denotes the requested identity field.

    Labels are normalized so backticks, case, spacing, punctuation, and explanatory
    suffixes cannot hide a second identity row.
    """
    aliases = {
        "digest": ("artifact_digest", "artifact_digest_sha256", "artifact_digest", "artifact_digest_sha256"),
        "source_commit": ("source_commit",),
        "tag": ("tag",),
        "tag_commit": ("tag_commit",),
    }[field]
    # "Artifact digest (sha256)" is a legacy display label without an underscore
    # between "artifact" and "digest". Recognize it explicitly, not by fuzzy value matching.
    digest_legacy_label = re.compile(r"^artifact\s+digest(?:\s*\(sha256\))?$", re.IGNORECASE)
    found: list[tuple[str, str]] = []
    for line in text.splitlines():
        cells = _cells(line)
        if not cells or len(cells) < 2:
            continue
        raw_label = cells[0].replace("`", "").strip().lower()
        if field == "digest" and digest_legacy_label.fullmatch(raw_label):
            found.append((cells[0], " | ".join(cells[1:])))
            continue
        # A canonical identity key must be the complete backticked token. A SHA or
        # second code token in that same label cell is malformed, not a description.
        if any(alias in raw_label for alias in aliases) and (
            re.search(r"[0-9a-f]{40}", raw_label) or raw_label.count("`") >= 2
        ):
            found.append((cells[0], ""))
            continue
        # Compare against the original label, before punctuation normalization:
        # parentheses/space/colon may introduce an explanatory suffix, but "_"
        # is part of a different identifier and must not shadow the canonical key.
        is_identity = any(
            raw_label == alias or (
                raw_label.startswith(alias)
                and len(raw_label) > len(alias)
                and not raw_label[len(alias)].isalnum()
                and raw_label[len(alias)] != "_"
            )
            for alias in aliases
        )
        if is_identity:
            found.append((cells[0], " | ".join(cells[1:])))
    return found


def _single_backticked_value(value: str) -> str | None:
    value = value.strip()
    match = re.fullmatch(r"`([^`]+)`", value)
    return match.group(1).strip() if match else None


def tree_digest(root: Path, rev: str, subtree: str = "governance-pack") -> str | None:
    code, out = _git(root, "ls-tree", "-r", f"{rev}:{subtree}")
    if code != 0:
        return None
    return hashlib.sha256(out.encode()).hexdigest()


def _commit_object_exists(root: Path, sha: str) -> bool:
    code, out = _git(root, "cat-file", "-t", sha)
    return code == 0 and out.strip() == "commit"


def check(root: Path, *, allow_pending_tags: bool = False, allow_tag_event: str | None = None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []
    releases_dir = root / "docs" / "releases"
    releases = sorted(releases_dir.glob("v*.md")) if releases_dir.is_dir() else []
    if not releases:
        return ["no release manifests found in docs/releases; refusing vacuous success"], notes
    if allow_tag_event and not (releases_dir / f"{allow_tag_event}.md").is_file():
        return [f"tag-event {allow_tag_event} has no matching release manifest; refusing unrelated tag push"], notes

    for manifest in releases:
        text = manifest.read_text(encoding="utf-8")
        before_errors = len(errors)
        rows = {field: _identity_rows(text, field) for field in
                ("digest", "source_commit", "tag", "tag_commit")}
        values: dict[str, str] = {}
        for field, identity_rows in rows.items():
            display_field = "Tag row (tag identity row)" if field == "tag" else f"{field} identity row"
            if len(identity_rows) != 1:
                errors.append(f"{manifest.name}: expected exactly one {display_field}; found {len(identity_rows)}")
                continue
            raw_value = identity_rows[0][1].strip()
            if field == "tag":
                # Tag rows permit one backticked semver followed by optional plain explanatory text.
                # Keep the full value for the dedicated filename/suffix validation below.
                candidate = re.match(r"^\x60(v[0-9]+\.[0-9]+\.[0-9]+)\x60(?:\s+[^\x60]*?)?$", raw_value)
                value = raw_value if candidate and len(VERSION_TOKEN.findall(raw_value)) == 1 else None
            else:
                value = _single_backticked_value(raw_value)
            if value is None:
                detail = "one backticked version token and optional plain note" if field == "tag" else "one backticked token with no extra cells or values"
                errors.append(f"{manifest.name}: {field} value must be {detail}")
            else:
                values[field] = value

        digest = values.get("digest", "")
        source_sha = values.get("source_commit", "")
        tag_name = values.get("tag", "")
        tag_binding = values.get("tag_commit", "")
        if digest and not SHA64.fullmatch(digest):
            errors.append(f"{manifest.name}: Artifact digest must be exactly 64 lowercase hexadecimal characters")
        if source_sha and not SHA40.fullmatch(source_sha):
            errors.append(f"{manifest.name}: source_commit must be a full 40-character lowercase hexadecimal SHA")
        # The documented grammar permits one backticked version followed by plain explanatory text.
        tag_match = re.match(r"^`(v[0-9]+\.[0-9]+\.[0-9]+)`(?:\s+[^`]*?)?$", tag_name) if tag_name else None
        tag_version = tag_match.group(1) if tag_match else ""
        if tag_name and (not tag_match or len(VERSION_TOKEN.findall(tag_name)) != 1):
            errors.append(f"{manifest.name}: Tag value must contain exactly one backticked vMAJOR.MINOR.PATCH token and optional plain note")
        if tag_version and tag_version != manifest.stem:
            errors.append(f"{manifest.name}: Tag row names {tag_version}, but the file is {manifest.stem}")
        if tag_binding != "PENDING" and tag_binding and not SHA40.fullmatch(tag_binding):
            errors.append(f"{manifest.name}: tag_commit must be a full 40-character lowercase SHA or literal PENDING")

        if len(errors) != before_errors:
            continue

        if not _commit_object_exists(root, source_sha):
            errors.append(f"{manifest.name}: source_commit {source_sha} does not resolve to a Git commit object")
            continue
        actual = tree_digest(root, source_sha)
        if actual is None:
            errors.append(f"{manifest.name}: source_commit {source_sha} has no governance-pack tree or Git history is incomplete")
            continue
        if actual != digest:
            errors.append(f"{manifest.name}: digest {digest[:12]}… does not match source tree at {source_sha} ({actual[:12]}…)")
            continue

        ref_code, _ = _git(root, "show-ref", "--verify", "--quiet", f"refs/tags/{tag_version}")
        if ref_code == 1:
            if allow_tag_event == tag_version:
                errors.append(f"{manifest.name}: tag-event verification expected tag {tag_version}, but the tag ref is absent")
            elif allow_pending_tags and tag_binding == "PENDING":
                notes.append(f"PENDING: {manifest.name}: source commit and source-tree digest checked; tag {tag_version}, tag target, and tagged-tree digest remain unverified")
            elif allow_pending_tags:
                errors.append(f"{manifest.name}: tag {tag_version} is absent but tag_commit is not literal PENDING")
            else:
                errors.append(f"{manifest.name}: tag {tag_version} is absent; strict verification requires the tag. Fetch all tags (for example, git fetch --unshallow --tags) and rerun")
            continue
        if ref_code not in (0, 1):
            errors.append(f"{manifest.name}: Git could not determine whether tag {tag_version} exists (exit {ref_code}); verification failed closed")
            continue

        tag_code, tag_output = _git(root, "rev-parse", "--verify", f"refs/tags/{tag_version}^{{commit}}")
        tag_sha = tag_output.strip()
        if tag_code != 0 or not SHA40.fullmatch(tag_sha):
            errors.append(f"{manifest.name}: tag {tag_version} exists but does not resolve to a commit (exit {tag_code})")
            continue
        pending_tag_event = allow_tag_event == tag_version and tag_binding == "PENDING"
        if pending_tag_event:
            notes.append(f"TAG-EVENT: {manifest.name}: tag {tag_name} resolves to {tag_sha}; validating tree and ancestry before post-tag binding")
        elif tag_binding == "PENDING":
            errors.append(f"{manifest.name}: exact tag_commit is required once tag {tag_name} exists")
        elif tag_binding != tag_sha:
            errors.append(f"{manifest.name}: tag_commit {tag_binding} does not match actual tag {tag_name} target {tag_sha}")

        tagged = tree_digest(root, f"{tag_version}^{{commit}}")
        if tagged is None:
            errors.append(f"{manifest.name}: tag {tag_version} has no governance-pack tree")
        elif tagged != digest:
            errors.append(f"{manifest.name}: digest does not reproduce from tag {tag_version} ({tagged[:12]}…)")

        ancestry_code, ancestry_output = _git(root, "merge-base", "--is-ancestor", source_sha, tag_sha)
        if ancestry_code != 0:
            errors.append(f"{manifest.name}: source_commit {source_sha} is not an ancestor of tag {tag_version} target {tag_sha} (exit {ancestry_code})")

        if len(errors) == before_errors and not pending_tag_event:
            notes.append(f"{manifest.name}: verified source commit, exact tag target, tagged tree digest, and ancestry")
        elif len(errors) == before_errors and pending_tag_event:
            notes.append(f"{manifest.name}: tag-event tree digest and source ancestry verified; exact tag_commit binding remains outstanding")

    if allow_tag_event and not any(note.startswith("TAG-EVENT:") for note in notes):
        errors.append(f"tag-event {allow_tag_event} was not matched to an explicitly pending manifest")
    return errors, notes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify release manifests against exact tagged commits.")
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--allow-pending-tags", action="store_true",
                        help="allow a missing, not-yet-created tag in pull-request validation")
    parser.add_argument("--allow-tag-event", metavar="TAG",
                        help="validate a just-pushed tag before the docs-only tag_commit binding commit")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    errors, notes = check(root, allow_pending_tags=args.allow_pending_tags, allow_tag_event=args.allow_tag_event)
    for note in notes:
        print(f"note: {note}")
    for error in errors:
        print(f"FAIL: {error}")
    if errors:
        return 1
    if any(note.startswith("PENDING:") for note in notes):
        print("PASS-WITH-PENDING: source commits and source-tree digests verified; tag identity and tagged-tree verification remain pending")
    elif any(note.startswith("TAG-EVENT:") for note in notes):
        print("PASS-TAG-EVENT: tag target resolves; tagged-tree digest and ancestry verified; commit binding must be completed by a docs-only follow-up push")
    else:
        print("PASS: every release manifest's source commit, exact tag target, digest, and ancestry verify")
    return 0


if __name__ == "__main__":
    sys.exit(main())