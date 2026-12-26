#!/usr/bin/env python3
"""Validate the governance pack (stdlib only, no network, no external packages).

Checks:
 1. manifest.json parses, its version matches, and its skill list matches the directories on disk.
 2. Every skill has frontmatter with the required fields and a name equal to its directory.
 3. Every skill has the nine required sections, including 8a (provenance) and 8b (memory/orchestration).
 4. Every 8a table answers all six provenance questions.
 5. The free-tier truth table is byte-identical in the canonical reference, skill 00 and skill 15.
 6. No skill, template, or memory policy names an AI vendor or a vector database.
 7. Every relative markdown link resolves.
 8. No secret-shaped strings are committed.
 9. memory/schema.json parses and the required guaranteed artifacts exist.

Exit codes: 0 = PASS, 1 = FAIL, 2 = usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REQUIRED_SKILL_FIELDS = ("name", "description", "triggers", "inputs", "outputs", "requires", "free_tier")
DESCRIPTION_WORD_BUDGET = 20   # a description is always loaded; see references/writing-for-agents.md
REQUIRED_SECTIONS = (
    "Purpose",
    "When to use",
    "Foundation decisions",
    "Procedure",
    "GitHub mechanics",
    "Verification",
    "Free-tier and sandbox fallback",
    "Failure modes and ratchet rules",
    "Provenance contributions",
    "Memory and orchestration contributions",
    "Handoff",
)
FREE_TIER_VALUES = {"full", "partial", "manual"}
TRUTH_MARKERS = ("<!-- FREE-TIER-TABLE:START -->", "<!-- FREE-TIER-TABLE:END -->")
TRUTH_FILES = (
    "00-governance-kernel/references/free-tier-truth-table.md",
    "00-governance-kernel/SKILL.md",
    "15-free-tier-and-sandbox-adaptation/SKILL.md",
)
# Prior-art notes and the changelog/analysis are allowed to name products; skills and policies are not.
VENDOR_SCAN_SKIP = {"PROVENANCE.md", "ANALYSIS-agents-proposed-v3.md", "CHANGELOG.md", "AUDIT.md"}
BANNED_VENDORS = re.compile(
    r"\b("
    r"openai|anthropic|claude|chatgpt|gemini|copilot|groq|mistral|cohere|ollama|"
    r"vllm|sglang|llama\.cpp|azure\s+openai|vertex\s+ai|bedrock|"
    r"pinecone|weaviate|qdrant|chroma|milvus|zilliz|faiss"
    r")\b",
    re.IGNORECASE,
)
SECRET_PATTERNS = [
    ("github token", re.compile("gh" + "p_[A-Za-z0-9]{20,}")),
    ("github fine-grained token", re.compile("github_" + "pat_[A-Za-z0-9_]{20,}")),
    ("aws access key", re.compile("AK" + "IA[0-9A-Z]{16}")),
    ("openai-style key", re.compile("sk-" + "[A-Za-z0-9]{20,}")),
    ("pem private key", re.compile("-----BEGIN " + r"(?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]
LINK_RE = re.compile(r"\]\((?!https?://|#|mailto:)([^)\s]+)\)")
SECTION_RE = re.compile(r"^##\s+(.*)$", re.MULTILINE)
NUMBER_PREFIX_RE = re.compile(r"^[0-9]+[a-z]?\.\s*")


# ---------------------------------------------------------------- helpers
def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parse_frontmatter(text: str) -> dict:
    """Parse a small YAML subset: scalars, quoted scalars, inline lists, block lists."""
    if not text.startswith("---"):
        return {}
    parts = text.split("\n")
    if parts[0].strip() != "---":
        return {}
    try:
        end = next(i for i in range(1, len(parts)) if parts[i].strip() == "---")
    except StopIteration:
        return {}
    data: dict = {}
    key = None
    for raw in parts[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if re.match(r"^\s+-\s+", raw):
            if key is not None:
                if not isinstance(data.get(key), list):
                    data[key] = []
                data[key].append(raw.split("-", 1)[1].strip().strip('"').strip("'"))
            continue
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", raw)
        if not match:
            continue
        key, value = match.group(1), match.group(2).strip()
        if value == "":
            data[key] = []
        elif value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            data[key] = [v.strip().strip('"').strip("'") for v in inner.split(",")] if inner else []
        else:
            data[key] = value.strip('"').strip("'")
    return data


def section_map(text: str) -> dict:
    """Map canonical section name -> body text (excluding the heading)."""
    matches = list(SECTION_RE.finditer(text))
    out = {}
    for index, match in enumerate(matches):
        title = NUMBER_PREFIX_RE.sub("", match.group(1).strip())
        body_start = match.end()
        body_end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        out.setdefault(title, text[body_start:body_end])
    return out


def truth_block(path: Path) -> str | None:
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    if TRUTH_MARKERS[0] not in text or TRUTH_MARKERS[1] not in text:
        return None
    return text.split(TRUTH_MARKERS[0], 1)[1].split(TRUTH_MARKERS[1], 1)[0].strip()


def validate_skill_text(name: str, text: str) -> list[str]:
    errors: list[str] = []
    front = parse_frontmatter(text)
    if not front:
        errors.append(f"{name}: missing or unparseable frontmatter")
        return errors
    for field in REQUIRED_SKILL_FIELDS:
        if field not in front:
            errors.append(f"{name}: frontmatter missing '{field}'")
    if front.get("name") != name:
        errors.append(f"{name}: frontmatter name '{front.get('name')}' must equal the directory name")
    description = front.get("description", "")
    if not isinstance(description, str) or not (10 <= len(description) <= 1024):
        errors.append(f"{name}: description must be a string of 10-1024 characters")
    elif len(description.split()) > DESCRIPTION_WORD_BUDGET:
        # The description is loaded on every turn for every skill; the body carries the detail.
        errors.append(f"{name}: description is {len(description.split())} words, over the "
                      f"{DESCRIPTION_WORD_BUDGET}-word pointer budget")
    if not isinstance(front.get("triggers"), list) or not front.get("triggers"):
        errors.append(f"{name}: triggers must be a non-empty list")
    if not isinstance(front.get("inputs"), list) or not front.get("inputs"):
        errors.append(f"{name}: inputs must be a non-empty list")
    if not isinstance(front.get("outputs"), list) or not front.get("outputs"):
        errors.append(f"{name}: outputs must be a non-empty list")
    if not isinstance(front.get("requires"), list):
        errors.append(f"{name}: requires must be a list (use [] when empty)")
    if front.get("free_tier") not in FREE_TIER_VALUES:
        errors.append(f"{name}: free_tier must be one of {sorted(FREE_TIER_VALUES)}")
    if "min_evidence_level" not in front:
        errors.append(f"{name}: frontmatter missing 'min_evidence_level'")

    sections = section_map(text)
    for required in REQUIRED_SECTIONS:
        if required not in sections:
            errors.append(f"{name}: missing section '{required}'")

    provenance_body = sections.get("Provenance contributions", "")
    if provenance_body:
        for q in ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6"):
            row = re.search(r"^\|\s*" + q + r"\b[^|]*\|([^|]*)\|", provenance_body, re.MULTILINE)
            if not row:
                errors.append(f"{name}: provenance table has no row for {q}")
            elif not row.group(1).strip():
                errors.append(f"{name}: provenance row {q} has an empty verdict")

    memory_body = sections.get("Memory and orchestration contributions", "")
    if memory_body and not re.search(r"scope|read|write|none", memory_body, re.IGNORECASE):
        errors.append(f"{name}: memory section must state scope or reads/writes")

    if BANNED_VENDORS.search(text):
        hits = sorted({m.group(0) for m in BANNED_VENDORS.finditer(text)})
        errors.append(f"{name}: names vendor/product(s) {hits} — keep skills vendor-neutral")
    return errors


def check_comparison(blocks: dict[str, str | None]) -> list[str]:
    """blocks maps label -> truth table block. All must exist and be identical."""
    errors = []
    missing = [label for label, block in blocks.items() if not block]
    if missing:
        errors.append(f"free-tier truth table missing or unmarked in: {missing}")
        return errors
    hashes = {label: sha256_text(block) for label, block in blocks.items() if block}
    if len(set(hashes.values())) != 1:
        detail = ", ".join(f"{label}={h[:12]}" for label, h in hashes.items())
        errors.append(f"free-tier truth table drifted between copies: {detail}")
    sample = next(block for block in blocks.values() if block)
    if not re.search(r"\b\d{4}-\d{2}-\d{2}\b", sample):
        errors.append("free-tier truth table is missing its verification date (an ISO date)")
    return errors


def scan_vendors(root: Path) -> list[str]:
    errors = []
    targets = [*root.glob("*/SKILL.md"), *root.glob("templates/*"), *root.glob("memory/*")]
    for path in targets:
        if path.name in VENDOR_SCAN_SKIP or not path.is_file():
            continue
        if path.suffix not in {".md", ".json", ".yaml", ".yml", ""}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if BANNED_VENDORS.search(text):
            hits = sorted({m.group(0) for m in BANNED_VENDORS.finditer(text)})
            errors.append(f"vendor/product name(s) {hits} in {path.relative_to(root)}")
    return errors


def scan_secrets(root: Path) -> list[str]:
    errors = []
    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".zip", ".pyc", ".pdf"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"possible {label} in {path.relative_to(root)}")
    return errors


def scan_links(root: Path) -> list[str]:
    errors = []
    for path in root.rglob("*.md"):
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in LINK_RE.finditer(text):
            target = match.group(1).split("#", 1)[0]
            if not target or "<" in target or target.startswith("$"):
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"broken link in {path.relative_to(root)} -> {target}")
    return errors


SWALLOW_RE = re.compile(r"\|\|\s*true\b|continue-on-error:\s*true", re.IGNORECASE)
USES_RE = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)", re.MULTILINE)
PINNED_RE = re.compile(r"@[0-9a-f]{40}$")


def scan_workflows(root: Path) -> list[str]:
    """A shipped workflow must not swallow failures, and an installed one must pin its actions.

    Templates carry `<40-char-sha>` placeholders by design, so pinning is enforced only on
    workflows actually installed at the repository root; failure-swallowing is banned everywhere,
    including templates — skill 06 has claimed this grep since long before it existed.
    """
    errors: list[str] = []
    targets: list[tuple[Path, str, bool]] = []
    for path in sorted((root / "templates").glob("*.y*ml")):
        targets.append((path, f"templates/{path.name}", False))
    parent = root.parent
    if root.name == "governance-pack" and (parent / "governance-pack").resolve() == root.resolve():
        for path in sorted((parent / ".github" / "workflows").glob("*.y*ml")):
            targets.append((path, f".github/workflows/{path.name}", True))
    for path, label, installed in targets:
        text = path.read_text(encoding="utf-8", errors="replace")
        if SWALLOW_RE.search(text):
            errors.append(f"{label} swallows failures (`|| true` or continue-on-error) — "
                          "a step that cannot fail turns a gate into decoration")
        if installed:
            for ref in USES_RE.findall(text):
                if not PINNED_RE.search(ref):
                    errors.append(f"{label}: action {ref} is not pinned to a full 40-char SHA")
    return errors


def validate(root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []

    manifest_path = root / "manifest.json"
    if not manifest_path.exists():
        return ["manifest.json is missing"], notes
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"manifest.json does not parse: {exc}"], notes

    skills = manifest.get("skills", [])
    if len(skills) != 18:
        errors.append(f"manifest lists {len(skills)} skills; the pack requires 18 (00-17)")
    declared = {s.get("id") for s in skills}
    on_disk = {p.name for p in root.iterdir() if p.is_dir() and re.match(r"^\d{2}-", p.name)}
    if declared != on_disk:
        errors.append(f"manifest/directory mismatch: only in manifest {sorted(declared - on_disk)}, only on disk {sorted(on_disk - declared)}")
    for entry in skills:
        sid = entry.get("id", "<no id>")
        rel = entry.get("path", "")
        if not (root / rel).exists():
            errors.append(f"manifest path for {sid} does not exist: {rel}")
        if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", sid or ""):
            errors.append(f"manifest skill id is not hyphen-case: {sid}")
        for req in entry.get("requires", []):
            if req not in declared:
                errors.append(f"{sid} requires unknown skill '{req}'")
        if entry.get("free_tier") not in FREE_TIER_VALUES:
            errors.append(f"{sid} manifest free_tier must be one of {sorted(FREE_TIER_VALUES)}")
    for key in ("provenance_questions", "join_key", "orchestration_controls", "free_tier_truth", "sandbox_matrix"):
        if key not in manifest:
            errors.append(f"manifest missing '{key}'")

    for name in sorted(on_disk):
        path = root / name / "SKILL.md"
        if not path.exists():
            errors.append(f"{name}: SKILL.md missing")
            continue
        skill_text = path.read_text(encoding="utf-8")
        errors.extend(validate_skill_text(name, skill_text))
        skill_version = parse_frontmatter(skill_text).get("version")
        if skill_version != manifest.get("version"):
            errors.append(f"{name}: frontmatter version {skill_version!r} does not match "
                          f"manifest version {manifest.get('version')!r}")

    errors.extend(check_comparison({rel: truth_block(root / rel) for rel in TRUTH_FILES}))

    schema = root / "memory/schema.json"
    if not schema.exists():
        errors.append("memory/schema.json is missing")
    else:
        try:
            json.loads(schema.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"memory/schema.json does not parse: {exc}")

    # Every artifact INSTALL.md copies into an adopter's repository, plus the pack's own documents.
    # (Skill 02 named README/CONTRIBUTING/SECURITY templates for years before they existed; the
    # required list must cover the install contract, not a subset of it.)
    for required in ("README.md", "INSTALL.md", "AUDIT.md", "PROVENANCE.md", "CHANGELOG.md",
                     "memory/CONTRACT.md", "memory/README.md", "memory/schema.json",
                     "scripts/README.md",
                     "templates/AGENTS.md", "templates/CODEOWNERS", "templates/CONTRIBUTING.md",
                     "templates/GOVERNANCE.md", "templates/PROBLEM_SPEC.md", "templates/PROMPT_INDEX.md",
                     "templates/README.md", "templates/SECURITY.md", "templates/SYSTEM_CHARTER.md",
                     "templates/TOOL_SCHEMA.json", "templates/adr-template.md",
                     "templates/blackboard-README.md", "templates/challenge-review.md",
                     "templates/ci-quality-gate.yml", "templates/evidence-INDEX.md",
                     "templates/prompt-template.md", "templates/pull-request-template.md",
                     "templates/release-manifest.md", "templates/review-checklist.md",
                     "templates/ruleset-main.json", "templates/ruleset-snapshot.md",
                     "templates/run-record.md", "templates/state-delta.yaml", "templates/task-lease.yaml"):
        if not (root / required).exists():
            errors.append(f"required artifact missing: {required}")
    for script in ("validate_pack.py", "provenance_gate.py", "check_blackboard.py", "check_doc_paths.py",
                   "check_prompt_index.py", "check_release_manifest.py", "test_validators.py"):
        if not (root / "scripts" / script).exists():
            errors.append(f"required artifact missing: scripts/{script}")
    for json_path in sorted((root / "templates").glob("*.json")):
        try:
            json.loads(json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"templates/{json_path.name} does not parse as JSON: {exc}")
    scripts_readme = root / "scripts" / "README.md"
    if scripts_readme.exists() and (root / "scripts").is_dir():
        readme_text = scripts_readme.read_text(encoding="utf-8")
        for module in sorted(p.stem for p in (root / "scripts").glob("*.py") if not p.name.startswith("test_")):
            if module not in readme_text:
                errors.append(f"scripts/README.md does not list scripts/{module}.py "
                                "(the document that lists the checks must not drift from them)")
    version_re = re.compile(r"\*\*Version (\d+\.\d+\.\d+)\*\*")
    for label, readme in (("README.md", root / "README.md"),
                          ("repository README.md", root.parent / "README.md")):
        if readme.exists():
            found = version_re.search(readme.read_text(encoding="utf-8"))
            if found and found.group(1) != manifest.get("version"):
                errors.append(f"{label} says version {found.group(1)} but manifest.json says "
                              f"{manifest.get('version')} (one version, everywhere it is stated)")

    scripts_dir = root / "scripts"
    suite = scripts_dir / "test_validators.py"
    if scripts_dir.is_dir() and suite.exists():
        suite_text = suite.read_text(encoding="utf-8")
        for module in sorted(c.stem for c in scripts_dir.glob("*.py") if not c.name.startswith("test_")):
            if f"import {module}" not in suite_text:
                errors.append(f"scripts/{module}.py is not imported by the test suite "
                              "(a rule without a test that can fail is a suggestion)")

    licence = root / "LICENSE"
    root_licence = root.parent / "LICENSE"
    if not licence.exists():
        errors.append("LICENSE is missing from the pack: the pack ships MIT files and must ship the licence")
    elif root_licence.exists():
        if licence.read_bytes() != root_licence.read_bytes():
            errors.append("governance-pack/LICENSE and the repository LICENSE differ; one text, two copies")
        notes.append("licence copies compared: 2")
    if manifest.get("license") and licence.exists() and "MIT" not in licence.read_text(encoding="utf-8"):
        errors.append(f"manifest declares license {manifest.get('license')!r} but LICENSE does not contain it")

    errors.extend(scan_vendors(root))
    errors.extend(scan_workflows(root))
    errors.extend(scan_links(root))
    errors.extend(scan_secrets(root))

    notes.append(f"skills on disk: {len(on_disk)}")
    notes.append(f"truth table copies compared: {len(TRUTH_FILES)}")
    return errors, notes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the governance pack.")
    parser.add_argument("--root", default=".", help="path to the governance-pack directory")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"FAIL: {root} is not a directory", file=sys.stderr)
        return 2
    errors, notes = validate(root)
    for note in notes:
        print(f"note: {note}")
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: pack is complete and internally consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
