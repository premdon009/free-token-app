"""Keep agent instructions and maintainer docs consistent (stdlib only).

    uv run python scripts/check_docs.py

Fails (exit 1) when:
- CLAUDE.md is not exactly `@AGENTS.md`, or GEMINI.md is not a symlink to AGENTS.md;
- AGENTS.md is longer than MAX_AGENTS_LINES;
- a `docs/<file>.md` pointer in AGENTS.md or ROADMAP.md names a missing file, or a `§N` after it
  names a section with no `## N.` heading in that file;
- a docs/design/*.md or docs/adr/*.md file (other than adr/README.md) is not linked from any
  other tracked markdown file.
Rules: docs/AI_WORKFLOW.md §1 and §8.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_AGENTS_LINES = 60
# `docs/X.md` optionally followed by § references: "§3", "§1–2", "§1, §7"
POINTER_RE = re.compile(r"`(docs/[\w./-]+\.md)`((?:\s*(?:§\d+(?:[–-]\d+)?)(?:,\s*)?)*)")
SECTION_RE = re.compile(r"§(\d+)(?:[–-](\d+))?")


def tracked_markdown() -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.split()
    return [ROOT / p for p in out if (ROOT / p).is_file()]


def check_pointers(errors: list[str]) -> None:
    claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").strip()
    if claude != "@AGENTS.md":
        errors.append("CLAUDE.md must contain only `@AGENTS.md`")
    gemini = ROOT / "GEMINI.md"
    if not gemini.is_symlink() or gemini.readlink() != Path("AGENTS.md"):
        errors.append("GEMINI.md must be a symlink to AGENTS.md (ln -sf AGENTS.md GEMINI.md)")
    n = len((ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines())
    if n > MAX_AGENTS_LINES:
        errors.append(f"AGENTS.md has {n} lines (max {MAX_AGENTS_LINES}); move detail to docs/AI_WORKFLOW.md")


def check_section_refs(errors: list[str]) -> None:
    for name in ("AGENTS.md", "ROADMAP.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        for m in POINTER_RE.finditer(text):
            target = ROOT / m.group(1)
            if not target.is_file():
                errors.append(f"{name}: `{m.group(1)}` does not exist")
                continue
            headings = set(re.findall(r"^## (\d+)\.", target.read_text(encoding="utf-8"), re.M))
            for a, b in SECTION_RE.findall(m.group(2)):
                for num in range(int(a), int(b or a) + 1):
                    if str(num) not in headings:
                        errors.append(f"{name}: `{m.group(1)}` §{num} has no `## {num}.` heading")


def check_linked(errors: list[str]) -> None:
    docs = tracked_markdown()
    texts = {p: p.read_text(encoding="utf-8") for p in docs}
    candidates = sorted((ROOT / "docs" / "design").glob("*.md")) + sorted((ROOT / "docs" / "adr").glob("*.md"))
    for path in candidates:
        if path.name == "README.md":
            continue
        if not any(path.name in text for other, text in texts.items() if other != path):
            errors.append(f"{path.relative_to(ROOT)} is not linked from any other markdown file")


def main() -> int:
    errors: list[str] = []
    check_pointers(errors)
    check_section_refs(errors)
    check_linked(errors)
    for e in errors:
        print(f"FAIL  {e}")
    if errors:
        return 1
    print("docs OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
