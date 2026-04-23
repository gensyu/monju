from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from nas_wiki.note_ops import iter_project_notes


def _obsidian_link(note_path: Path) -> str:
    # Obsidian は拡張子なしでリンクできる
    return f"[[{note_path.stem}]]"


def write_by_priority(vault: Path) -> None:
    notes = iter_project_notes(vault)
    groups: dict[str, list[Path]] = defaultdict(list)
    for n in notes:
        groups[(n.priority or "P2").upper()].append(n.path)

    out = vault / "20_Taxonomy" / "By_Priority.md"
    out.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    lines.append("---\n")
    lines.append("title: 優先度別\n")
    lines.append("---\n\n")
    lines.append("# 優先度別\n\n")
    for p in ("P0", "P1", "P2"):
        lines.append(f"## {p}\n\n")
        items = sorted(groups.get(p, []), key=lambda x: x.name.lower())
        if not items:
            lines.append("- （なし）\n\n")
            continue
        for path in items:
            lines.append(f"- {_obsidian_link(path)}\n")
        lines.append("\n")

    out.write_text("".join(lines), encoding="utf-8")


def write_by_year(vault: Path) -> None:
    notes = iter_project_notes(vault)
    groups: dict[int, list[Path]] = defaultdict(list)
    for n in notes:
        for y in n.years:
            groups[int(y)].append(n.path)

    out = vault / "20_Taxonomy" / "By_Year.md"
    out.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    lines.append("---\n")
    lines.append("title: 年度別\n")
    lines.append("---\n\n")
    lines.append("# 年度別\n\n")

    if not groups:
        lines.append(
            "`years` が未設定です。各プロジェクトノートの frontmatter に年度を入れてください。\n"
        )
        out.write_text("".join(lines), encoding="utf-8")
        return

    for y in sorted(groups.keys()):
        lines.append(f"## {y}\n\n")
        for path in sorted(groups[y], key=lambda x: x.name.lower()):
            lines.append(f"- {_obsidian_link(path)}\n")
        lines.append("\n")

    out.write_text("".join(lines), encoding="utf-8")


def write_taxonomy(vault: Path) -> None:
    write_by_priority(vault)
    write_by_year(vault)
