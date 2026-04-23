from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


@dataclass
class QueueItem:
    project_id: str
    source_path: str
    state: str = "pending"  # pending/running/done/failed/skipped
    priority: str = "P2"  # P0/P1/P2
    auto_score: float = 0.0
    updated_at: str = ""
    last_error: str = ""

    @staticmethod
    def from_dict(d: dict[str, Any]) -> "QueueItem":
        return QueueItem(
            project_id=str(d.get("project_id", "")),
            source_path=str(d.get("source_path", "")),
            state=str(d.get("state", "pending")),
            priority=str(d.get("priority", "P2")),
            auto_score=float(d.get("auto_score", 0.0) or 0.0),
            updated_at=str(d.get("updated_at", "")),
            last_error=str(d.get("last_error", "")),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "project_id": self.project_id,
            "source_path": self.source_path,
            "state": self.state,
            "priority": self.priority,
            "auto_score": self.auto_score,
            "updated_at": self.updated_at,
            "last_error": self.last_error,
        }


def queue_path(vault: Path) -> Path:
    return vault / "99_System" / "queue.jsonl"


def load_queue(vault: Path) -> list[QueueItem]:
    p = queue_path(vault)
    if not p.is_file():
        return []
    items: list[QueueItem] = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        items.append(QueueItem.from_dict(json.loads(line)))
    return items


def save_queue(vault: Path, items: Iterable[QueueItem]) -> None:
    p = queue_path(vault)
    p.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(i.to_dict(), ensure_ascii=False) + "\n" for i in items)
    p.write_text(text, encoding="utf-8")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def priority_rank(p: str) -> int:
    # 小さいほど優先
    v = (p or "P2").upper().strip()
    if v == "P0":
        return 0
    if v == "P1":
        return 1
    return 2


def pick_next(items: list[QueueItem], *, limit: int) -> list[QueueItem]:
    pending = [i for i in items if i.state == "pending"]
    pending.sort(key=lambda x: (priority_rank(x.priority), -float(x.auto_score)))
    return pending[: max(0, int(limit))]
