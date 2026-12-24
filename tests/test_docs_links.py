"""Relative-link gate for tracked Markdown documentation.

Every relative Markdown link and image target in tracked documentation must
resolve in the checkout. The generated manuscript figures are the one
deliberate exception: the source sections link to ``../figures/<name>.png``,
which resolves to ``output/figures/<name>.png`` once
``scripts/z_generate_manuscript_variables.py`` runs (the generator test in
``test_manuscript_variables.py`` proves the generated links resolve to real
files).
"""

from __future__ import annotations

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

_SKIP_DIRS = {
    ".git",
    ".venv",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".benchmarks",
    "output",
}

_GENERATED_FIGURE_NAMES = {
    "op_diff_scores.png",
    "asset_distribution.png",
    "asset_allocation.png",
    "learning_curve.png",
    "sensitivity_sweep.png",
}

_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def _markdown_files() -> list[Path]:
    files: list[Path] = []
    for path in PROJECT_ROOT.rglob("*.md"):
        relative = path.relative_to(PROJECT_ROOT)
        if any(part in _SKIP_DIRS for part in relative.parts):
            continue
        files.append(path)
    return sorted(files)


def _strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    return re.sub(r"`[^`]*`", "", text)


def _relative_targets(path: Path) -> list[str]:
    text = _strip_code(path.read_text(encoding="utf-8"))
    targets: list[str] = []
    for match in _LINK_RE.finditer(text):
        target = match.group(1).strip().strip("<>")
        if not target:
            continue
        target = target.split()[0]
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        targets.append(target)
    return targets


def _resolves(path: Path, target: str) -> bool:
    target = target.split("#", 1)[0]
    if not target:
        return True
    candidate = (path.parent / target).resolve()
    if candidate.exists():
        return True
    manuscript_dir = PROJECT_ROOT / "docs" / "manuscript"
    return (
        path.is_relative_to(manuscript_dir)
        and candidate.name in _GENERATED_FIGURE_NAMES
        and "figures" in candidate.parts
    )


def test_markdown_relative_links_resolve():
    missing: list[str] = []
    for markdown in _markdown_files():
        for target in _relative_targets(markdown):
            if not _resolves(markdown, target):
                missing.append(f"{markdown.relative_to(PROJECT_ROOT)}: {target}")
    assert missing == [], f"missing relative markdown links: {missing}"
