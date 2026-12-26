#!/usr/bin/env python3
"""Negative-control tests for the pack's validators (stdlib unittest, no network).

A validator that has never rejected anything is a decoration. Each test below builds a
deliberately broken artifact and asserts that the validator refuses it.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
PACK = SCRIPTS.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import check_blackboard  # noqa: E402
import check_doc_paths  # noqa: E402
import check_prompt_index  # noqa: E402
import check_release_manifest  # noqa: E402
import provenance_gate  # noqa: E402
import validate_pack  # noqa: E402

FAKE_TOKEN = "gh" + "p_" + "A" * 24  # assembled so this file never trips the scanner


def skill_text(name: str = "00-example", *, free_tier: str = "full", vendor: bool = False,
               drop_section: str | None = None, empty_verdict: bool = False) -> str:
    q_rows = []
    for q, label in (("Q1", "Requester"), ("Q2", "Agent action log"), ("Q3", "Model and prompt version"),
                     ("Q4", "Merge approval"), ("Q5", "Release provenance"), ("Q6", "Capability snapshot")):
        verdict = "" if (empty_verdict and q == "Q3") else "yes"
        q_rows.append(f"| {q} {label} | {verdict} | artifact |")
    body = f"""---
name: {name}
description: "A test skill that exists only inside the test suite."
license: MIT
version: "1.2.0"
triggers:
  - testing
inputs:
  - nothing
outputs:
  - nothing
requires: []
free_tier: {free_tier}
min_evidence_level: 1
---

# Test skill

## 1. Purpose
Test.

## 2. When to use
Test.

## 3. Foundation decisions
Test.

## 4. Procedure
Test.

## 5. GitHub mechanics
Test.

## 6. Verification
Test.

## 7. Free-tier and sandbox fallback
Test.

## 8. Failure modes and ratchet rules
Test.

## 8a. Provenance contributions

| Question | Produced by this skill? | Artifact and location |
|---|---|---|
{chr(10).join(q_rows)}

## 8b. Memory and orchestration contributions
Reads nothing; writes nothing.

## 9. Handoff
Nothing.
"""
    if vendor:
        # Assembled so the pack's own vendor scan never trips on this test fixture.
        body = body + "\nBuilt for " + "co" + "pilot only.\n"
    if drop_section:
        body = body.replace(f"## 8a. Provenance contributions", "## 8a. Renamed away", 1) if drop_section == "8a" else body
    return body


class TestFrontmatter(unittest.TestCase):
    def test_parses_scalars_inline_and_block_lists(self):
        data = validate_pack.parse_frontmatter(skill_text("00-example"))
        self.assertEqual(data["name"], "00-example")
        self.assertEqual(data["triggers"], ["testing"])
        self.assertEqual(data["requires"], [])
        self.assertEqual(data["free_tier"], "full")

    def test_missing_frontmatter_is_reported(self):
        errors = validate_pack.validate_skill_text("00-example", "# no frontmatter\n")
        self.assertTrue(any("frontmatter" in e for e in errors))


class TestSkillValidation(unittest.TestCase):
    def test_valid_skill_passes(self):
        self.assertEqual(validate_pack.validate_skill_text("00-example", skill_text()), [])

    def test_missing_section_is_reported(self):
        errors = validate_pack.validate_skill_text("00-example", skill_text(drop_section="8a"))
        self.assertTrue(any("Provenance contributions" in e for e in errors))

    def test_empty_provenance_verdict_is_reported(self):
        errors = validate_pack.validate_skill_text("00-example", skill_text(empty_verdict=True))
        self.assertTrue(any("Q3" in e for e in errors))

    def test_invalid_free_tier_is_reported(self):
        errors = validate_pack.validate_skill_text("00-example", skill_text(free_tier="free-ish"))
        self.assertTrue(any("free_tier" in e for e in errors))

    def test_name_must_match_directory(self):
        errors = validate_pack.validate_skill_text("01-other", skill_text("00-example"))
        self.assertTrue(any("directory name" in e for e in errors))

    def test_over_long_description_is_reported(self):
        long_description = " ".join(["word"] * (validate_pack.DESCRIPTION_WORD_BUDGET + 5))
        text = skill_text().replace('description: "A test skill that exists only inside the test suite."',
                                    f'description: "{long_description}"', 1)
        errors = validate_pack.validate_skill_text("00-example", text)
        self.assertTrue(any("pointer budget" in e for e in errors), errors)

    def test_vendor_name_is_rejected(self):
        errors = validate_pack.validate_skill_text("00-example", skill_text(vendor=True))
        self.assertTrue(any("vendor" in e for e in errors))


class TestTruthTableDrift(unittest.TestCase):
    def test_identical_copies_pass(self):
        block = "| a | b |\n| 2026-12-25 | verified |"
        self.assertEqual(validate_pack.check_comparison({"a": block, "b": block}), [])

    def test_drift_is_reported(self):
        errors = validate_pack.check_comparison({"a": "| x | 2026-12-25 |", "b": "| x | 2026-12-26 |"})
        self.assertTrue(any("drifted" in e for e in errors))

    def test_missing_copy_is_reported(self):
        errors = validate_pack.check_comparison({"a": "| x | 2026-12-25 |", "b": None})
        self.assertTrue(any("missing" in e for e in errors))


class TestSecretScan(unittest.TestCase):
    def test_fake_token_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "leak.md").write_text(f"token: {FAKE_TOKEN}\n", encoding="utf-8")
            errors = validate_pack.scan_secrets(root)
            self.assertTrue(any("token" in e for e in errors))

    def test_clean_file_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "clean.md").write_text("no secrets here\n", encoding="utf-8")
            self.assertEqual(validate_pack.scan_secrets(root), [])


def make_repo(tmp: str, *, hash_override: str | None = None, credential_scope: str = "none",
              reconstructed: str = "false", risk: str = "2",
              commit_sha: str = "a37d31f956abd28ce3803eccd11ab79cdd7fb68e") -> Path:
    """Build a minimal repository containing a prompt and one run record."""
    root = Path(tmp)
    (root / "prompts").mkdir(parents=True, exist_ok=True)
    prompt = root / "prompts" / "p.md"
    prompt.write_text("# prompt\n", encoding="utf-8")
    actual = hashlib.sha256(prompt.read_bytes()).hexdigest()
    record = root / "docs" / "agent-runs"
    record.mkdir(parents=True, exist_ok=True)
    (record / "RUN-2026-12-25-a1b2.md").write_text(
        "---\n"
        "run_id: RUN-2026-12-25-a1b2\n"
        'requester_github_handle: "@owner"\n'
        'requester_reference: "issue #1"\n'
        'model: "m"\n'
        'model_version: "v1"\n'
        'prompt_path: "prompts/p.md"\n'
        f'prompt_hash: "{hash_override or actual}"\n'
        f'commit_sha: "{commit_sha}"\n'
        "pr_number: 7\n"
        f"risk_class: {risk}\n"
        f"reconstructed: {reconstructed}\n"
        "---\n\n"
        "## Capability snapshot\n\n"
        "| Field | Value |\n|---|---|\n"
        f"| credential scope | {credential_scope} |\n"
        "| captured_at | 2026-12-25T10:00:00Z |\n\n"
        "## Action log\n\n| # | Action | Command | Result |\n|---|---|---|---|\n| 1 | read | read_file | 10 lines |\n\n"
        "## Verification\n\n| claim | command | result |\n|---|---|---|\n| ok | pytest | exit 0 |\n",
        encoding="utf-8",
    )
    return root


class TestProvenanceGate(unittest.TestCase):
    def _repo(self, tmp: str, **kwargs) -> Path:
        return make_repo(tmp, **kwargs)

    def test_complete_record_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            errors, _ = provenance_gate.check_record(
                root / "docs/agent-runs/RUN-2026-12-25-a1b2.md", root, 7,
                "a37d31f956abd28ce3803eccd11ab79cdd7fb68e")
            self.assertEqual(errors, [])

    def test_conversation_prompt_without_standalone_file_is_explicitly_supported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            record = root / "docs/agent-runs/RUN-2026-12-25-a1b2.md"
            text = record.read_text(encoding="utf-8")
            text = text.replace("prompt_path: \"prompts/p.md\"",
                                "prompt_path: \"ChatGPT conversation request (no standalone prompt file supplied)\"")
            text = text.replace(hashlib.sha256(b"# prompt\n").hexdigest(),
                                "not-applicable — no prompt file was supplied for this execution")
            record.write_text(text, encoding="utf-8")
            errors, _ = provenance_gate.check_record(record, root, 7,
                "a37d31f956abd28ce3803eccd11ab79cdd7fb68e")
            self.assertEqual(errors, [], errors)

    def test_conversation_prompt_rejects_missing_not_applicable_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            record = root / "docs/agent-runs/RUN-2026-12-25-a1b2.md"
            text = record.read_text(encoding="utf-8")
            text = text.replace("prompt_path: \"prompts/p.md\"",
                                "prompt_path: \"ChatGPT conversation request (no standalone prompt file supplied)\"")
            record.write_text(text, encoding="utf-8")
            errors, _ = provenance_gate.check_record(record, root, 7, None)
            self.assertTrue(any("not-applicable hash sentinel" in e for e in errors), errors)

    def test_wrong_prompt_hash_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp, hash_override="0" * 64)
            errors, _ = provenance_gate.check_record(
                root / "docs/agent-runs/RUN-2026-12-25-a1b2.md", root, 7, None)
            self.assertTrue(any("prompt_hash" in e for e in errors))

    def test_missing_credential_scope_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp, credential_scope="")
            errors, _ = provenance_gate.check_record(
                root / "docs/agent-runs/RUN-2026-12-25-a1b2.md", root, 7, None)
            self.assertTrue(any("credential scope" in e for e in errors))

    def test_reconstructed_record_cannot_claim_class_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp, reconstructed="true")
            errors, _ = provenance_gate.check_record(
                root / "docs/agent-runs/RUN-2026-12-25-a1b2.md", root, 7, None)
            self.assertTrue(any("reconstructed" in e for e in errors))

    def test_wrong_pr_number_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp)
            errors, _ = provenance_gate.check_record(
                root / "docs/agent-runs/RUN-2026-12-25-a1b2.md", root, 99, None)
            self.assertTrue(any("pr_number" in e for e in errors))

    def test_expect_fail_self_test_exits_zero_on_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp, hash_override="0" * 64)
            code = provenance_gate.main(["--root", str(root), "--pr", "7", "--expect-fail"])
            self.assertEqual(code, 0)


class TestCommitJoin(unittest.TestCase):
    """A run record travels inside the change it describes, so it can never contain the head's own hash."""

    def _git(self, root: Path, *args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
            capture_output=True, text=True, check=True).stdout.strip()

    def _commits(self, root: Path) -> tuple[str, str]:
        self._git(root, "init", "-q")
        (root / "a.txt").write_text("a\n", encoding="utf-8")
        self._git(root, "add", "a.txt")
        self._git(root, "commit", "-qm", "first")
        first = self._git(root, "rev-parse", "HEAD")
        (root / "b.txt").write_text("b\n", encoding="utf-8")
        self._git(root, "add", "b.txt")
        self._git(root, "commit", "-qm", "second")
        second = self._git(root, "rev-parse", "HEAD")
        return first, second

    def test_ancestor_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = self._commits(root)
            self.assertIs(provenance_gate.is_ancestor(root, first, second), True)
            self.assertIs(provenance_gate.is_ancestor(root, second, first), False)
            self.assertIs(provenance_gate.is_ancestor(root, "0" * 40, second), None)

    def test_record_committed_inside_the_change_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = self._commits(root)
            root = make_repo(tmp, commit_sha=first)
            errors, _ = provenance_gate.check_record(
                root / "docs/agent-runs/RUN-2026-12-25-a1b2.md", root, 7, second)
            self.assertEqual(errors, [])

    def _record_for(self, root: Path, pr_number: int, run_id: str) -> Path:
        src = root / "docs/agent-runs/RUN-2026-12-25-a1b2.md"
        text = src.read_text(encoding="utf-8")
        text = text.replace("pr_number: 7", f"pr_number: {pr_number}", 1)
        text = text.replace("RUN-2026-12-25-a1b2", run_id, 1)
        dst = root / "docs/agent-runs" / f"{run_id}.md"
        dst.write_text(text, encoding="utf-8")
        return dst

    def test_record_for_another_pr_is_skipped_not_failed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = self._commits(root)
            root = make_repo(tmp, commit_sha=first)
            self._record_for(root, 8, "RUN-2026-12-25-c3d4")   # a later PR's evidence
            code = provenance_gate.main(["--root", str(root), "--pr", "7", "--commit-sha", second])
            self.assertEqual(code, 0, "another PR's record must be skipped, not blamed on this one")

    def test_no_record_for_this_pr_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = self._commits(root)
            root = make_repo(tmp, commit_sha=first)
            self._record_for(root, 8, "RUN-2026-12-25-c3d4")
            (root / "docs/agent-runs/RUN-2026-12-25-a1b2.md").unlink()
            code = provenance_gate.main(["--root", str(root), "--pr", "7", "--commit-sha", second])
            self.assertNotEqual(code, 0, "with no record for PR 7 the gate must fail")

    def test_record_pointing_outside_the_change_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, second = self._commits(root)
            root = make_repo(tmp, commit_sha="b" * 40)
            errors, _ = provenance_gate.check_record(
                root / "docs/agent-runs/RUN-2026-12-25-a1b2.md", root, 7, second)
            self.assertTrue(any("commit_sha" in e for e in errors))


class TestBlackboard(unittest.TestCase):
    def _lease(self, root: Path, name: str, key: str, released: str = "null") -> None:
        folder = root / "docs" / "blackboard" / "leases"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(
            f"lease_id: L-{name}\ntask_id: ISSUE-1\ndedupe_key: \"{key}\"\nowner: \"@o\"\n"
            f"agent: \"s\"\nstarted_at: 2026-12-25T09:00:00Z\nexpires_at: 2026-12-30T09:00:00Z\n"
            f"released_at: {released}\n", encoding="utf-8")

    def test_duplicate_active_lease_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._lease(root, "a.yaml", "1:abc:task")
            self._lease(root, "b.yaml", "1:abc:task")
            errors = check_blackboard.check_leases(root)
            self.assertTrue(any("duplicate" in e for e in errors))

    def test_released_leases_do_not_collide(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._lease(root, "a.yaml", "1:abc:task", released="2026-12-25T10:00:00Z")
            self._lease(root, "b.yaml", "1:abc:task")
            self.assertEqual(check_blackboard.check_leases(root), [])

    def test_delta_without_result_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "docs" / "blackboard" / "deltas"
            folder.mkdir(parents=True)
            (folder / "d.yaml").write_text(
                "delta_id: D-1\ntask_id: ISSUE-1\nagent_role: builder\nhypothesis: h\n"
                "files_touched:\n  - a.py\npatch_ref: \"commit abc\"\n"
                "verification_command: \"<the command>\"\nverification_result: \"\"\n"
                "evidence_link: docs/nope.md\nconfidence: high\n"
                "created_at: 2026-12-25T10:00:00Z\nexpires_at: 2027-01-01\n", encoding="utf-8")
            errors = check_blackboard.check_deltas(root)
            self.assertTrue(any("verification_result" in e for e in errors))
            self.assertTrue(any("evidence_link" in e for e in errors))


class TestWholePack(unittest.TestCase):
    def test_the_installed_pack_passes_its_own_validator(self):
        errors, _ = validate_pack.validate(PACK)
        self.assertEqual(errors, [], msg="\n".join(errors))

    def test_skill_version_must_match_the_manifest(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "pack"
            shutil.copytree(PACK, copy, ignore=shutil.ignore_patterns("__pycache__", "examples"))
            target = copy / "03-issues-agents-can-solve" / "SKILL.md"
            target.write_text(target.read_text(encoding="utf-8").replace(
                f'version: "{json.loads((copy / "manifest.json").read_text())["version"]}"',
                'version: "9.9.9"', 1), encoding="utf-8")
            errors, _ = validate_pack.validate(copy)
        self.assertTrue(any("does not match manifest version" in e for e in errors), errors)

    def test_untested_validator_module_is_reported(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "pack"
            shutil.copytree(PACK, copy, ignore=shutil.ignore_patterns("__pycache__", "examples"))
            (copy / "scripts" / "untested_rule.py").write_text("print('rule')\n", encoding="utf-8")
            errors, _ = validate_pack.validate(copy)
        self.assertTrue(any("untested_rule.py is not imported by the test suite" in e for e in errors), errors)

    def test_missing_licence_is_reported(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "pack"
            shutil.copytree(PACK, copy, ignore=shutil.ignore_patterns("__pycache__", "examples"))
            (copy / "LICENSE").unlink()
            errors, _ = validate_pack.validate(copy)
        self.assertTrue(any("LICENSE is missing from the pack" in e for e in errors), errors)

    def test_prompt_index_catches_an_unregistered_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prompts").mkdir()
            (root / "prompts" / "PROMPT_INDEX.md").write_text(
                "# register\n\n| hash | path |\n|---|---|\n", encoding="utf-8")
            prompt = root / "prompts" / "p.md"
            prompt.write_text("# prompt\n", encoding="utf-8")
            errors, _ = check_prompt_index.check(root)
        self.assertTrue(any("is not in the prompt register" in e for e in errors), errors)

    def test_prompt_index_catches_a_stale_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prompts").mkdir()
            prompt = root / "prompts" / "p.md"
            prompt.write_text("# prompt\n", encoding="utf-8")
            (root / "prompts" / "PROMPT_INDEX.md").write_text(
                "# register\n\n| hash | path |\n|---|---|\n| `" + "0" * 64 + "` | `prompts/p.md` |\n",
                encoding="utf-8")
            errors, _ = check_prompt_index.check(root)
        self.assertTrue(any("!= actual" in e for e in errors), errors)

    def test_dangling_template_reference_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "templates").mkdir()
            (root / "00-example").mkdir()
            (root / "00-example" / "SKILL.md").write_text(
                "# skill\n\nUse `templates/never-written.md` for this.\n", encoding="utf-8")
            errors, _ = check_doc_paths.check(root)
        self.assertTrue(any("never-written.md" in e for e in errors), errors)

    def test_copy_list_naming_a_missing_template_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "templates").mkdir()
            (root / "templates" / "AGENTS.md").write_text("x\n", encoding="utf-8")
            (root / "00-example").mkdir()
            (root / "00-example" / "SKILL.md").write_text(
                "# skill\n\nCopy from `templates/`: `AGENTS.md`, `SECURITY.md`.\n", encoding="utf-8")
            errors, _ = check_doc_paths.check(root)
        self.assertTrue(any("SECURITY.md" in e for e in errors), errors)

    def _release_repo(self, tmp: str, *, tag: str | None) -> Path:
        root = Path(tmp)
        git = lambda *a: subprocess.run(["git", "-C", str(root), "-c", "user.name=t",
                                        "-c", "user.email=t@example.invalid", *a],
                                        capture_output=True, text=True, check=True).stdout.strip()
        git("init", "-q")
        (root / "governance-pack").mkdir()
        (root / "governance-pack" / "a.md").write_text("a\n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", "pack")
        sha = git("rev-parse", "HEAD")
        if tag:
            git("tag", tag)
        tree = subprocess.run(["git", "-C", str(root), "ls-tree", "-r", "HEAD:governance-pack"],
                              capture_output=True, text=True).stdout
        digest = hashlib.sha256(tree.encode()).hexdigest()
        (root / "docs" / "releases").mkdir(parents=True)
        tag_commit_row = f"| `tag_commit` (exact tag target) | `{sha}` |\n" if tag else "| `tag_commit` (exact tag target) | `PENDING` |\n"
        (root / "docs" / "releases" / "v1.0.0.md").write_text(
            f"| Tag | `v1.0.0` — merge commit |\n| `source_commit` (what the digest covers) | `{sha}` |\n"
            f"{tag_commit_row}| Artifact digest (sha256) | `{digest}` |\n", encoding="utf-8")
        return root

    def test_tag_explanatory_suffix_is_accepted_and_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = manifest.read_text(encoding="utf-8")
            text = text.replace("| Tag | `v1.0.0` — merge commit |",
                                "| Tag | `v1.0.0` — merge commit |", 1)
            manifest.write_text(text, encoding="utf-8")
            errors, notes = check_release_manifest.check(root)
        self.assertEqual(errors, [], errors)
        self.assertTrue(any("verified source commit" in n for n in notes), notes)

    def test_tag_explanatory_suffix_cannot_hide_second_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = manifest.read_text(encoding="utf-8")
            text = text.replace("`v1.0.0` — merge commit",
                                "`v1.0.0` — supersedes `v0.9.0`", 1)
            manifest.write_text(text, encoding="utf-8")
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("optional plain note" in e for e in errors), errors)

    def test_release_manifest_matching_its_tag_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            errors, _ = check_release_manifest.check(root)
        self.assertEqual(errors, [], msg="\n".join(errors))

    def test_release_manifest_that_does_not_reproduce_from_the_tag_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            (root / "governance-pack" / "a.md").write_text("changed after the digest\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                            "commit", "-qam", "later edit"], check=True, capture_output=True)
            # The real-world shape: the tag is applied to a later commit whose pack tree differs.
            subprocess.run(["git", "-C", str(root), "tag", "-f", "v1.0.0"], check=True, capture_output=True)
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("does not reproduce from tag" in e for e in errors), errors)

    def test_release_manifest_requires_full_source_commit_sha(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = manifest.read_text(encoding="utf-8")
            full = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                                  capture_output=True, text=True, check=True).stdout.strip()
            source_row = f"| `source_commit` (what the digest covers) | `{full}` |"
            manifest.write_text(text.replace(source_row, source_row.replace(full, full[:7], 1), 1), encoding="utf-8")
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("full 40-character" in e for e in errors), errors)

    def test_release_tag_moved_to_same_tree_descendant_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            git = lambda *a: subprocess.run(
                ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a],
                capture_output=True, text=True, check=True).stdout.strip()
            (root / "docs" / "later.md").write_text("later docs only\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-qm", "docs-only descendant")
            git("tag", "-f", "v1.0.0")
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("tag_commit" in e and "does not match" in e for e in errors), errors)

    def test_release_tag_moved_to_unrelated_history_with_same_tree_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            git = lambda *a: subprocess.run(
                ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a],
                capture_output=True, text=True, check=True).stdout.strip()
            git("checkout", "--orphan", "other-history")
            git("rm", "-rf", ".")
            (root / "governance-pack").mkdir()
            (root / "governance-pack" / "a.md").write_text("a\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-qm", "unrelated history with identical subtree")
            git("tag", "-f", "v1.0.0")
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("tag_commit" in e for e in errors), errors)
        self.assertTrue(any("not an ancestor" in e for e in errors), errors)

    def test_git_tag_lookup_failure_is_not_misreported_as_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag=None)
            original_git = check_release_manifest._git

            def fail_tag_lookup(git_root, *args):
                if args and args[0] == "show-ref":
                    return 127, ""
                return original_git(git_root, *args)

            with mock.patch("check_release_manifest._git", side_effect=fail_tag_lookup):
                errors, notes = check_release_manifest.check(root, allow_pending_tags=True)
        self.assertTrue(any("Git could not determine" in e for e in errors), errors)
        self.assertFalse(any(n.startswith("PENDING:") for n in notes), notes)

    def test_pending_tag_note_does_not_claim_tag_was_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag=None)
            errors, notes = check_release_manifest.check(root, allow_pending_tags=True)
        self.assertEqual(errors, [], errors)
        self.assertTrue(any(n.startswith("PENDING:") for n in notes), notes)
        self.assertFalse(any("checked against" in n and "tag" in n for n in notes), notes)

    def test_existing_tag_rejects_pending_tag_commit_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = manifest.read_text(encoding="utf-8")
            full = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                                  capture_output=True, text=True, check=True).stdout.strip()
            tag_row = f"| `tag_commit` (exact tag target) | `{full}` |"
            manifest.write_text(text.replace(tag_row, tag_row.replace(full, "PENDING", 1), 1), encoding="utf-8")
            errors, _ = check_release_manifest.check(root, allow_pending_tags=True)
        self.assertTrue(any("exact tag_commit is required" in e for e in errors), errors)

    def test_pending_tag_requires_literal_pending_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag=None)
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = manifest.read_text(encoding="utf-8").replace("`PENDING`", "`not-a-sha`", 1)
            manifest.write_text(text, encoding="utf-8")
            errors, notes = check_release_manifest.check(root, allow_pending_tags=True)
        self.assertTrue(any("tag_commit" in e for e in errors), errors)
        self.assertFalse(any(n.startswith("PENDING:") for n in notes), notes)

    def test_pending_tag_must_include_explicit_binding_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag=None)
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = "\n".join(line for line in manifest.read_text(encoding="utf-8").splitlines()
                               if "`tag_commit`" not in line) + "\n"
            manifest.write_text(text, encoding="utf-8")
            errors, notes = check_release_manifest.check(root, allow_pending_tags=True)
        self.assertTrue(any("tag_commit" in e for e in errors), errors)
        self.assertFalse(any(n.startswith("PENDING:") for n in notes), notes)

    def test_duplicate_tag_commit_row_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = manifest.read_text(encoding="utf-8")
            tag_row = next(line for line in text.splitlines() if "`tag_commit`" in line)
            manifest.write_text(text + tag_row + "\n", encoding="utf-8")
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("exactly one" in e and "tag_commit" in e for e in errors), errors)

    def test_malformed_duplicate_tag_commit_row_is_not_hidden_by_valid_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = manifest.read_text(encoding="utf-8")
            text += "| `tag_commit` (duplicate malformed row) | not-a-sha |\n"
            manifest.write_text(text, encoding="utf-8")
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("tag_commit" in e and ("exactly one" in e or "malformed" in e or "well-formed" in e or "at most one" in e) for e in errors), errors)

    def test_malformed_duplicate_source_row_is_not_hidden_by_valid_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = manifest.read_text(encoding="utf-8")
            text += "| `source_commit` (duplicate malformed row) | shortsha |\n"
            manifest.write_text(text, encoding="utf-8")
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("source_commit" in e and ("exactly one" in e or "malformed" in e) for e in errors), errors)

    def test_git_timeout_is_a_named_failure_not_a_traceback(self):
        with mock.patch("check_release_manifest.subprocess.run",
                        side_effect=subprocess.TimeoutExpired("git", 20)):
            code, output = check_release_manifest._git(Path("."), "rev-parse", "HEAD")
        self.assertNotEqual(code, 0)
        self.assertEqual(output, "")

    def test_release_manifest_rejects_unbackticked_alternate_identity_labels(self):
        attacks = [
            "| source_commit (conflicting) | `" + "0" * 40 + "` |",
            "| Artifact digest (SHA256) | `" + "0" * 64 + "` |",
            "  |Tag| `v9.9.9` |",
            "| tag_commit (conflicting) | `" + "0" * 40 + "` |",
        ]
        for attack in attacks:
            with self.subTest(attack=attack), tempfile.TemporaryDirectory() as tmp:
                root = self._release_repo(tmp, tag="v1.0.0")
                manifest = root / "docs" / "releases" / "v1.0.0.md"
                manifest.write_text(manifest.read_text(encoding="utf-8") + attack + "\n", encoding="utf-8")
                errors, _ = check_release_manifest.check(root)
                self.assertTrue(errors, attack)

    def test_release_manifest_rejects_extra_tag_value_in_description(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = manifest.read_text(encoding="utf-8").replace("| Tag | `v1.0.0` — merge commit |", "| Tag | `v1.0.0` `v9.9.9` |", 1)
            manifest.write_text(text, encoding="utf-8")
            errors, _ = check_release_manifest.check(root)
            self.assertTrue(errors)

    def test_release_manifest_rejects_sha_in_identity_description(self):
        for field in ("source_commit", "tag_commit"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                root = self._release_repo(tmp, tag="v1.0.0")
                manifest = root / "docs" / "releases" / "v1.0.0.md"
                lines = manifest.read_text(encoding="utf-8").splitlines()
                if field == "source_commit":
                    lines = [line.replace("`source_commit`", "`source_commit` " + "0" * 40, 1) if "`source_commit`" in line else line for line in lines]
                else:
                    lines = [line.replace("`tag_commit`", "`tag_commit` " + "0" * 40, 1) if "`tag_commit`" in line else line for line in lines]
                manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
                errors, _ = check_release_manifest.check(root)
                self.assertTrue(errors)

    def test_pending_mode_rejects_tree_object_as_source_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag=None)
            tree_sha = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD^{tree}"], capture_output=True, text=True, check=True).stdout.strip()
            source_sha = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            manifest_text = manifest.read_text(encoding="utf-8")
            source_row = f"| `source_commit` (what the digest covers) | `{source_sha}` |"
            manifest.write_text(manifest_text.replace(source_row, source_row.replace(source_sha, tree_sha, 1), 1), encoding="utf-8")
            errors, notes = check_release_manifest.check(root, allow_pending_tags=True)
            self.assertTrue(any("does not resolve to a Git commit object" in e for e in errors), errors)
            self.assertFalse(any(n.startswith("PENDING:") for n in notes), notes)

    def test_cli_does_not_emit_verified_note_after_tag_pin_failure(self):
        from contextlib import redirect_stdout
        from io import StringIO
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            old_sha = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
            lines = manifest.read_text(encoding="utf-8").splitlines()
            lines = [line.replace(old_sha, "0" * 40, 1) if "tag_commit" in line else line for line in lines]
            manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                code = check_release_manifest.main(["--root", str(root)])
            self.assertNotEqual(code, 0)
            self.assertNotIn("verified", output.getvalue())

    def test_tag_event_verifies_tree_before_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            text = manifest.read_text(encoding="utf-8")
            source = next(line for line in text.splitlines() if "`source_commit`" in line)
            source_sha = source.split("`")[-2]
            tag_commit = next(line for line in text.splitlines() if "`tag_commit`" in line)
            manifest.write_text(text.replace(tag_commit, tag_commit.replace(source_sha, "PENDING")), encoding="utf-8")
            errors, notes = check_release_manifest.check(root, allow_tag_event="v1.0.0")
        self.assertEqual(errors, [], errors)
        self.assertTrue(any(n.startswith("TAG-EVENT:") for n in notes), notes)
        self.assertFalse(any("verified source commit, exact tag target" in n for n in notes), notes)

    def test_tag_event_rejects_unknown_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag=None)
            errors, notes = check_release_manifest.check(root, allow_tag_event="v9.9.9")
        self.assertTrue(any("no matching release manifest" in e for e in errors), errors)
        self.assertFalse(notes)

    def test_pending_timeout_emits_no_pending_note(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._release_repo(tmp, tag=None)
            with mock.patch("check_release_manifest.subprocess.run", side_effect=subprocess.TimeoutExpired("git", 20)):
                errors, notes = check_release_manifest.check(root, allow_pending_tags=True)
            self.assertTrue(errors)
            self.assertFalse(notes)


    def test_manifest_lists_eighteen_skills(self):
        manifest = json.loads((PACK / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["skills"]), 18)
        self.assertEqual(manifest["join_key"], "commit_sha")


class TestFailClosedV17(unittest.TestCase):
    """v1.7.0: checks that previously passed vacuously now fail closed. Each test names the
    attack that motivated it (see docs/reviews/CHALLENGE-2026-12-25-pr9.md after merge)."""

    # -- check_release_manifest: a missing tag must not read as verified --
    def test_missing_tag_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = TestWholePack._release_repo(self, tmp, tag=None)
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("tag v1.0.0" in e and "fetch" in e for e in errors), errors)

    def test_missing_tag_may_be_pending_only_when_asked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = TestWholePack._release_repo(self, tmp, tag=None)
            errors, notes = check_release_manifest.check(root, allow_pending_tags=True)
        self.assertEqual(errors, [], errors)
        self.assertTrue(any("PENDING" in n for n in notes), notes)

    def test_tag_must_match_the_manifest_filename(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = TestWholePack._release_repo(self, tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            manifest.rename(root / "docs" / "releases" / "v9.9.9.md")
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("but the file is" in e for e in errors), errors)

    def test_manifest_without_a_tag_row_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = TestWholePack._release_repo(self, tmp, tag="v1.0.0")
            manifest = root / "docs" / "releases" / "v1.0.0.md"
            lines = [l for l in manifest.read_text(encoding="utf-8").splitlines()
                     if not l.startswith("| Tag |")]
            manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
            errors, _ = check_release_manifest.check(root)
        self.assertTrue(any("Tag row" in e and "exactly one" in e for e in errors), errors)

    # -- check_blackboard / check_doc_paths: absence is not success --
    def test_missing_blackboard_folders_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertTrue(any("missing" in e for e in check_blackboard.check_deltas(root)))
            self.assertTrue(any("missing" in e for e in check_blackboard.check_leases(root)))

    def test_doc_paths_empty_root_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            errors, _ = check_doc_paths.check(Path(tmp))
        self.assertTrue(any("no markdown" in e for e in errors), errors)

    def test_unbackticked_install_path_is_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "templates").mkdir()
            (root / "templates" / "AGENTS.md").write_text("x\n", encoding="utf-8")
            (root / "INSTALL.md").write_text(
                "```bash\ncp governance-pack/templates/AGENTS.md ./AGENTS.md\n"
                "cp governance-pack/templates/DELETED.md ./DELETED.md\n```\n", encoding="utf-8")
            errors, _ = check_doc_paths.check(root)
        self.assertTrue(any("DELETED.md" in e for e in errors), errors)
        self.assertFalse(any("AGENTS.md` does not exist" in e for e in errors), errors)

    # -- check_prompt_index: a duplicate row cannot hide a stale hash --
    def test_duplicate_prompt_register_row_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prompts").mkdir()
            prompt = root / "prompts" / "p.md"
            prompt.write_text("# prompt\n", encoding="utf-8")
            actual = hashlib.sha256(prompt.read_bytes()).hexdigest()
            (root / "prompts" / "PROMPT_INDEX.md").write_text(
                "# register\n\n| hash | path |\n|---|---|\n"
                "| `" + "0" * 64 + "` | `prompts/p.md` |\n"
                f"| `{actual}` | `prompts/p.md` |\n", encoding="utf-8")
            errors, _ = check_prompt_index.check(root)
        self.assertTrue(any("duplicate" in e for e in errors), errors)

    # -- provenance_gate: required rows, strict PR numbers, usage errors --
    def test_missing_captured_at_row_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(tmp)
            record = root / "docs/agent-runs/RUN-2026-12-25-a1b2.md"
            record.write_text(record.read_text(encoding="utf-8").replace(
                "| captured_at | 2026-12-25T10:00:00Z |\n", ""), encoding="utf-8")
            errors, _ = provenance_gate.check_record(record, root, 7, None)
        self.assertTrue(any("captured_at" in e for e in errors), errors)

    def test_empty_verification_section_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(tmp)
            record = root / "docs/agent-runs/RUN-2026-12-25-a1b2.md"
            record.write_text(record.read_text(encoding="utf-8").replace(
                "| ok | pytest | exit 0 |\n", ""), encoding="utf-8")
            errors, _ = provenance_gate.check_record(record, root, 7, None)
        self.assertTrue(any("verification" in e.lower() for e in errors), errors)

    def test_fractional_pr_number_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(tmp)
            record = root / "docs/agent-runs/RUN-2026-12-25-a1b2.md"
            record.write_text(record.read_text(encoding="utf-8").replace(
                "pr_number: 7", "pr_number: 7.5"), encoding="utf-8")
            errors, _ = provenance_gate.check_record(record, root, 7, None)
        self.assertTrue(any("pr_number" in e for e in errors), errors)

    def test_docs_only_bypass_flag_no_longer_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit):
                provenance_gate.main(["--root", tmp, "--pr", "7",
                                      "--allow-missing-record-if-docs-only"])

    def test_missing_record_file_is_a_usage_error_not_a_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = provenance_gate.main(
                ["--root", tmp, "--record", str(Path(tmp) / "nope.md"), "--pr", "7"])
        self.assertEqual(code, 2)

    # -- validate_pack: fresh dates, install templates, docs that list checks --
    def test_truth_table_accepts_a_fresh_verification_date(self):
        block = "| x | 2027-06-23 | verified |"
        self.assertEqual(validate_pack.check_comparison({"a": block, "b": block}), [])

    def test_missing_install_template_is_reported(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "pack"
            shutil.copytree(PACK, copy, ignore=shutil.ignore_patterns("__pycache__", "examples"))
            (copy / "templates" / "SECURITY.md").unlink()
            errors, _ = validate_pack.validate(copy)
        self.assertTrue(any("templates/SECURITY.md" in e for e in errors), errors)

    def test_scripts_readme_must_list_every_script(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "pack"
            shutil.copytree(PACK, copy, ignore=shutil.ignore_patterns("__pycache__", "examples"))
            readme = copy / "scripts" / "README.md"
            readme.write_text(readme.read_text(encoding="utf-8").replace(
                "check_doc_paths", "check_gone_paths"), encoding="utf-8")
            errors, _ = validate_pack.validate(copy)
        self.assertTrue(any("scripts/README.md" in e and "check_doc_paths" in e for e in errors), errors)

    def test_readme_version_must_match_the_manifest(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            copy = repo / "governance-pack"
            shutil.copytree(PACK, copy, ignore=shutil.ignore_patterns("__pycache__", "examples"))
            (repo / "README.md").write_text("**Version 0.0.0** · stale\n", encoding="utf-8")
            (copy / "README.md").write_text("**Version 0.0.0** · stale\n", encoding="utf-8")
            errors, _ = validate_pack.validate(copy)
        self.assertTrue(any("version" in e.lower() and "0.0.0" in e for e in errors), errors)

    def test_workflow_template_cannot_swallow_failures(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "pack"
            shutil.copytree(PACK, copy, ignore=shutil.ignore_patterns("__pycache__", "examples"))
            workflow = copy / "templates" / "ci-quality-gate.yml"
            workflow.write_text(workflow.read_text(encoding="utf-8")
                                + "\n      - name: lax\n        run: make test || true\n", encoding="utf-8")
            errors, _ = validate_pack.validate(copy)
        self.assertTrue(any("swallows" in e or "|| true" in e for e in errors), errors)

    def test_broken_link_is_reported_by_the_link_scan(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("# a\n\n[missing](nope.md)\n", encoding="utf-8")
            errors = validate_pack.scan_links(root)
        self.assertTrue(any("nope.md" in e for e in errors), errors)

    def test_repository_documents_links_resolve(self):
        repo = PACK.parent
        outside = [p for p in repo.rglob("*.md")
                   if ".git" not in p.parts and "governance-pack" not in p.relative_to(repo).parts]
        if not outside:
            self.skipTest("pack is not installed in a repository root here")
        errors = [e for e in validate_pack.scan_links(repo) if "governance-pack" not in e]
        # scan_links reports paths relative to the scanned root; keep only this repo's own docs.
        errors = [e for e in errors if not e.startswith("FAIL")]
        self.assertEqual(errors, [], "\n".join(errors))


if __name__ == "__main__":
    unittest.main(verbosity=2)
