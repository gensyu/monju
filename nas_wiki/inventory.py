from __future__ import annotations

import json
import os
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from nas_wiki.config import InventoryConfig
from nas_wiki.util import (
    note_filename,
    sanitize_file_stem,
    source_key_for_path,
    stable_project_id,
)


@dataclass
class ProjectScan:
    project_id: str
    source_key: str
    source_path: str
    display_name: str
    file_count: int
    total_bytes: int
    mtime_max: str  # ISO
    mtime_min: str
    ext_counts: dict[str, int] = field(default_factory=dict)
    hint_hits: list[str] = field(default_factory=list)  # relative paths that matched
    rel_depth: int = 0
    # 一覧スコア用（queue の自動推定に利用）
    auto_score: float = 0.0

    def to_frontmatter_dict(self) -> dict:
        return {
            "project_id": self.project_id,
            "source_key": self.source_key,
            "source_path": self.source_path,
            "display_name": self.display_name,
            "status": "closed",
            "priority": "P2",
            "sensitivity": "internal",
            "customer": "",
            "owner": "",
            "years": [],
            "tags": ["project", "imported"],
            "artifacts": {
                "file_count": self.file_count,
                "total_bytes": self.total_bytes,
                "ext_counts": dict(sorted(self.ext_counts.items())),
            },
        }


def _should_ignore_dir(name: str, cfg: InventoryConfig) -> bool:
    n = name.lower()
    return n in {x.lower() for x in cfg.ignore_dir_names}


def _iter_files(root: Path) -> Iterator[Path]:
    for dirpath, dirnames, filenames in os.walk(root, topdown=True):
        p = Path(dirpath)
        # filter dirs in-place
        dirnames[:] = [
            d for d in dirnames if not _should_ignore_dir(d, InventoryConfig())
        ]
        for f in filenames:
            yield p / f


def _collect_under(project_root: Path, cfg: InventoryConfig) -> ProjectScan:
    exts: Counter[str] = Counter()
    total_bytes = 0
    file_count = 0
    mtimes: list[float] = []
    hint_hits: list[str] = []
    pr = project_root.resolve()
    try:
        for fp in _iter_files_with_cfg(pr, cfg):
            try:
                st = fp.stat()
            except OSError:
                continue
            if not fp.is_file():
                continue
            total_bytes += st.st_size
            file_count += 1
            mtimes.append(st.st_mtime)
            ext = fp.suffix.lower().lstrip(".")
            if ext:
                exts[ext] += 1
            else:
                exts[""] += 1
            name_low = fp.name.lower()
            rel = str(fp.relative_to(pr)).replace("\\", "/")
            for sub in cfg.hint_substrings:
                if sub.lower() in name_low or sub.lower() in rel.lower():
                    if rel not in hint_hits and len(hint_hits) < 50:
                        hint_hits.append(rel)
                    break
    except OSError:
        pass

    mtime_max = mtime_min = "1970-01-01T00:00:00+00:00"
    if mtimes:
        mtime_max = datetime.fromtimestamp(max(mtimes), tz=timezone.utc).isoformat()
        mtime_min = datetime.fromtimestamp(min(mtimes), tz=timezone.utc).isoformat()

    sid = stable_project_id(pr)
    sk = source_key_for_path(pr)
    display = pr.name
    return ProjectScan(
        project_id=sid,
        source_key=sk,
        source_path=str(pr),
        display_name=display,
        file_count=file_count,
        total_bytes=total_bytes,
        mtime_max=mtime_max,
        mtime_min=mtime_min,
        ext_counts=dict(exts.most_common()),
        hint_hits=sorted(hint_hits)[:20],
    )


def _iter_files_with_cfg(root: Path, cfg: InventoryConfig) -> Iterator[Path]:
    for dirpath, dirnames, filenames in os.walk(root, topdown=True):
        p = Path(dirpath)
        dirnames[:] = [d for d in dirnames if not _should_ignore_dir(d, cfg)]
        for f in filenames:
            yield p / f


def _auto_score(s: ProjectScan) -> float:
    """README 等のヒント・文書拡張子・ボリュームから粗いスコア。"""
    score = 0.0
    score += min(len(s.hint_hits), 10) * 2.0
    for ext in ("docx", "pptx", "pdf", "md", "xlsx", "xls"):
        score += s.ext_counts.get(ext, 0) * 0.5
    # 大きすぎるフォルダは重いのでわずかに下げる（任意）
    if s.total_bytes > 10_000_000_000:
        score -= 5.0
    if s.ext_counts.get("md", 0) + s.ext_counts.get("txt", 0) > 0:
        score += 3.0
    return round(score, 2)


def discover_project_roots(scan_root: Path, cfg: InventoryConfig) -> list[Path]:
    """
    scan_root から、相対パス深さ project_depth のディレクトリをプロジェクトとみなす。
    例: depth=2 → Sample/SJ000-099/ProjA (relative = SJ000-099/ProjA)
    """
    root = scan_root.resolve()
    depth = max(1, cfg.project_depth)
    out: list[Path] = []
    root_len = len(root.parts)

    for dirpath, dirnames, _ in os.walk(root, topdown=True):
        p = Path(dirpath)
        parts = p.parts[root_len:]
        if len(parts) < depth:
            continue
        if len(parts) == depth and p.is_dir():
            out.append(p)
        # それより深い階層は「プロジェクト内」なので、子孫の walk では
        # プロジェクトルート配下のサブディレクトリ名は除外しない
        if len(parts) == depth:
            dirnames[:] = []

    return sorted(out, key=lambda x: str(x).lower())


def scan_projects(scan_root: Path, cfg: InventoryConfig) -> list[ProjectScan]:
    roots = discover_project_roots(scan_root, cfg)
    result: list[ProjectScan] = []
    for pr in roots:
        s = _collect_under(pr, cfg)
        s.rel_depth = len(Path(pr).relative_to(scan_root.resolve()).parts)
        s.auto_score = _auto_score(s)
        result.append(s)
    return result


def write_project_note(vault: Path, scan: ProjectScan) -> Path:
    """10_Projects に frontmatter 付きノートを書く。"""
    out_dir = vault / "10_Projects"
    out_dir.mkdir(parents=True, exist_ok=True)
    fname = note_filename(scan.project_id, scan.display_name)
    out = out_dir / fname
    fm = scan.to_frontmatter_dict()
    lines: list[str] = []
    lines.append("---\n")
    lines.append(_yamlish_frontmatter(fm) + "\n")
    lines.append("---\n\n")
    lines.append(f"# {scan.display_name}\n\n")
    lines.append("## 原本パス\n")
    lines.append(f"- `{scan.source_path}`\n")
    lines.append("## インベントリ（軽量スキャン）\n")
    lines.append(f"- ファイル数: {scan.file_count}\n")
    lines.append(f"- 合計サイズ: {scan.total_bytes} bytes\n")
    lines.append(f"- 更新（最新）: {scan.mtime_max}\n")
    lines.append(f"- 更新（最古）: {scan.mtime_min}\n")
    lines.append("### 拡張子\n")
    for e, c in sorted(scan.ext_counts.items(), key=lambda x: -x[1])[:30]:
        lines.append(f"- `.{e or '(なし)'}`: {c}\n")
    if scan.hint_hits:
        lines.append("### ヒントに該当したパス\n")
        for h in scan.hint_hits[:20]:
            lines.append(f"- `{h}`\n")
    else:
        lines.append("### ヒントに該当したパス\n- （なし）\n")
    lines.append("\n## LLM要約\n\n（未生成）\n")
    out.write_text("".join(lines), encoding="utf-8")
    return out


def _yamlish_frontmatter(d: dict) -> str:
    """PyYAML 全体ではなく、シンプルに YAML 風のブロックを生成。"""
    import yaml

    return yaml.safe_dump(
        d,
        allow_unicode=True,
        default_flow_style=False,
        sort_keys=False,
    ).strip()


def write_projects_index(
    vault: Path,
    scans: list[ProjectScan],
) -> None:
    idx = vault / "00_Index" / "Projects.md"
    idx.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    lines.append("---\n")
    lines.append("title: プロジェクト一覧\n")
    lines.append("---\n\n")
    lines.append("# プロジェクト一覧\n\n")
    lines.append(
        "自動生成。`priority` や要約は各ノートの frontmatter / 本文を編集してください。\n\n"
    )
    lines.append("| 優先度 | プロジェクト | ファイル数 | サイズ(概算) | 自動スコア |\n")
    lines.append("| --- | --- | --- | --- | --- |\n")
    for s in sorted(scans, key=lambda x: -x.auto_score):
        fname = note_filename(s.project_id, s.display_name)
        link = f"[[P-{s.project_id}_{sanitize_file_stem(s.display_name)}|{s.display_name}]]"
        # Obsidian: filename without .md
        base = fname[:-3] if fname.endswith(".md") else fname
        link = f"[[{base}]]"
        size_mb = s.total_bytes / (1024 * 1024)
        lines.append(
            f"| {s.to_frontmatter_dict()['priority']} | {link} | {s.file_count} | {size_mb:.1f} MB | {s.auto_score} |\n"
        )
    lines.append("\n## 分類\n\n")
    lines.append("- [[20_Taxonomy/By_Priority|優先度別]]\n")
    lines.append("- [[20_Taxonomy/By_Year|年度別]]（`years` 入力後）\n")
    lines.append("- [[20_Taxonomy/Dashboard|分類トップ]]\n")
    idx.write_text("".join(lines), encoding="utf-8")


def write_inventory_state(
    vault: Path, scans: list[ProjectScan], scan_root: str
) -> None:
    p = vault / "99_System" / "last_inventory.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "scan_root": scan_root,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(scans),
        "projects": [asdict(s) for s in scans],
    }
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
