from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import frontmatter


@dataclass
class NoteRef:
    path: Path
    project_id: str
    priority: str
    years: list[int]


def find_note_by_project_id(vault: Path, project_id: str) -> Path | None:
    notes_dir = vault / "10_Projects"
    if not notes_dir.is_dir():
        return None
    matches = list(notes_dir.glob(f"P-{project_id}_*.md"))
    if matches:
        return matches[0]
    return None


def load_note(path: Path) -> frontmatter.Post:
    # BOM が混ざるケースがあるので utf-8-sig を優先
    try:
        return frontmatter.load(path, encoding="utf-8-sig")
    except Exception:
        return frontmatter.load(path, encoding="utf-8")


def save_note(path: Path, post: frontmatter.Post) -> None:
    path.write_text(frontmatter.dumps(post), encoding="utf-8")


def replace_llm_section(content: str, new_body_md: str) -> str:
    """
    `## LLM要約` から EOF までを差し替える（ノート末尾に要約がある前提）。
    """
    marker = "## LLM要約"
    idx = content.find(marker)
    if idx < 0:
        # ない場合は末尾に追加
        return content.rstrip() + "\n\n## LLM要約\n\n" + new_body_md.rstrip() + "\n"

    head = content[: idx + len(marker)]
    return head.rstrip() + "\n\n" + new_body_md.rstrip() + "\n"


def compute_inputs_fingerprint(paths: list[Path]) -> str:
    """
    入力（ファイルパス + size + mtime）から fingerprint を作る。
    """
    h = hashlib.sha256()
    for p in sorted(paths, key=lambda x: str(x)):
        try:
            st = p.stat()
            s = f"{p}|{st.st_size}|{st.st_mtime}\n"
        except OSError:
            s = f"{p}|missing\n"
        h.update(s.encode("utf-8", errors="replace"))
    return h.hexdigest()[:24]


def iter_project_notes(vault: Path) -> list[NoteRef]:
    out: list[NoteRef] = []
    notes_dir = vault / "10_Projects"
    for p in sorted(notes_dir.glob("*.md"), key=lambda x: x.name.lower()):
        try:
            post = load_note(p)
        except Exception:
            continue
        years_raw = post.get("years") or []
        years: list[int] = []
        for y in years_raw:
            try:
                years.append(int(y))
            except Exception:
                continue
        out.append(
            NoteRef(
                path=p,
                project_id=str(post.get("project_id", "")),
                priority=str(post.get("priority", "P2")),
                years=years,
            )
        )
    return out
