from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def build_queue(vault: Path, projects: list[dict[str, Any]]) -> None:
    """
    99_System/queue.jsonl を上書き。
    各行: project_id, source_path, state, priority, auto_score, updated_at
    """
    out = vault / "99_System" / "queue.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()
    lines: list[str] = []
    for p in projects:
        row = {
            "project_id": p.get("project_id", ""),
            "source_path": p.get("source_path", ""),
            "state": "pending",
            "priority": p.get("priority", "P2"),
            "auto_score": p.get("auto_score", 0.0),
            "updated_at": now,
        }
        lines.append(json.dumps(row, ensure_ascii=False) + "\n")
    out.write_text("".join(lines), encoding="utf-8")
