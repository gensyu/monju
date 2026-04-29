from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from nas_wiki.note_ops import iter_project_notes, load_note


def _obsidian_link(note_path: Path) -> str:
    # Obsidian は拡張子なしでリンクできる
    return f"[[{note_path.stem}]]"


def _obsidian_path_link(note_path: Path, vault: Path) -> str:
    """Vault ルートからのパスでリンク（サブフォルダ間の名前衝突を避ける）。"""
    rel = note_path.relative_to(vault.resolve()).with_suffix("")
    return f"[[{rel.as_posix()}]]"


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


def _normalize_domain(raw: object) -> str:
    if raw is None:
        return "unset"
    s = str(raw).strip().lower()
    if s in ("mech", "elec", "soft", "cross"):
        return s
    return "unset"


def _gather_knowledge_note_paths(vault: Path) -> list[Path]:
    """30_Decisions / 40_Learnings 直下の .md を対象にする。"""
    out: list[Path] = []
    for sub in ("30_Decisions", "40_Learnings"):
        d = vault / sub
        if not d.is_dir():
            continue
        out.extend(sorted(d.glob("*.md"), key=lambda x: x.name.lower()))
    return out


def write_by_domain(vault: Path) -> None:
    """
    知識ノート（30_Decisions, 40_Learnings）の frontmatter `domain` で分類した一覧を書く。
    """
    vault_resolved = vault.resolve()
    groups: dict[str, list[Path]] = defaultdict(list)
    for p in _gather_knowledge_note_paths(vault):
        try:
            post = load_note(p)
        except Exception:
            continue
        dom = _normalize_domain(post.get("domain"))
        groups[dom].append(p)

    out = vault / "20_Taxonomy" / "By_Domain.md"
    out.parent.mkdir(parents=True, exist_ok=True)

    order = ("mech", "elec", "soft", "cross", "unset")
    labels = {
        "mech": "メカ (mech)",
        "elec": "エレキ (elec)",
        "soft": "ソフト (soft)",
        "cross": "横断 (cross)",
        "unset": "未設定（`domain` を frontmatter に）",
    }

    lines: list[str] = []
    lines.append("---\n")
    lines.append("title: ドメイン別\n")
    lines.append("---\n\n")
    lines.append("# ドメイン別\n\n")
    lines.append(
        "`30_Decisions` / `40_Learnings` のノートを、frontmatter の `domain` で分類しています。\n"
        "`nas_wiki taxonomy` のたびに再生成されます。\n\n"
        "運用ルールは [[99_System/VAULT_CONVENTIONS]]（またはリポジトリの `docs/VAULT_CONVENTIONS.md`）を参照。\n\n"
    )
    for key in order:
        items = sorted(groups.get(key, []), key=lambda x: x.name.lower())
        lines.append(f"## {labels[key]}\n\n")
        if not items:
            lines.append("- （なし）\n\n")
            continue
        for path in items:
            lines.append(f"- {_obsidian_path_link(path.resolve(), vault_resolved)}\n")
        lines.append("\n")

    out.write_text("".join(lines), encoding="utf-8")


def write_taxonomy(vault: Path) -> None:
    write_by_priority(vault)
    write_by_year(vault)
    write_by_domain(vault)
