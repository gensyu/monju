from __future__ import annotations

import hashlib
import re
import unicodedata
from pathlib import Path


def stable_project_id(path: str | Path) -> str:
    """Path を正規化し、安定した project_id（16 hex）を返す。"""
    p = Path(path).resolve()
    norm = str(p).replace("\\", "/").rstrip("/")
    h = hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]
    return f"p{h}"


def source_key_for_path(path: str | Path) -> str:
    return stable_project_id(path)


def sanitize_file_stem(name: str, max_len: int = 80) -> str:
    """ノートファイル名用に安全な stem を作る（日本語等は保持）。"""
    n = unicodedata.normalize("NFC", name.strip())
    n = re.sub(r'[<>:"/\\|?*]', "_", n)
    n = re.sub(r"\s+", " ", n)
    if not n or n in (".", ".."):
        n = "untitled"
    if len(n) > max_len:
        n = n[: max_len - 1] + "…"
    return n


def note_filename(project_id: str, display_name: str) -> str:
    stem = sanitize_file_stem(display_name)
    return f"P-{project_id}_{stem}.md"
