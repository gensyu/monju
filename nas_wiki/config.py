from __future__ import annotations

import dataclasses
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG_NAME = "config.yaml"


@dataclasses.dataclass
class InventoryConfig:
    """プロジェクト候補の走査設定。"""

    # 走査ルートからの相対深さ（1=Sample/SJ000-099 の次の各フォルダが1プロジェクト）
    project_depth: int = 2
    # 無視するディレクトリ名（小文字比較）
    ignore_dir_names: tuple[str, ...] = (
        ".git",
        ".obsidian",
        "node_modules",
        "$recycle.bin",
        "system volume information",
    )
    # ヒントとしてカウントするパス名パターン（小文字、部分一致用）
    hint_substrings: tuple[str, ...] = (
        "readme",
        "proposal",
        "deliverable",
        "invoice",
        "source",
        "design",
        "minutes",
        "納品",
        "提案",
        "議事",
    )
    # 集計する拡張子（.なし、小文字）
    interesting_extensions: tuple[str, ...] = (
        "md",
        "txt",
        "pdf",
        "doc",
        "docx",
        "ppt",
        "pptx",
        "xls",
        "xlsx",
        "zip",
    )


@dataclasses.dataclass
class OllamaConfig:
    base_url: str = "http://127.0.0.1:11434"
    model: str = "llama3.2"
    # 1ファイル最大バイト（テキスト読み取り用）
    max_file_bytes: int = 512_000
    # サンプリングするファイル本数
    max_sample_files: int = 12
    # スキップするファイル名（小部分一致）
    skip_name_substrings: tuple[str, ...] = (
        "password",
        "credential",
        "secret",
        "salary",
        "給与",
        "パスワード",
    )


@dataclasses.dataclass
class AppConfig:
    inventory: InventoryConfig = dataclasses.field(default_factory=InventoryConfig)
    ollama: OllamaConfig = dataclasses.field(default_factory=OllamaConfig)


def load_config(path: Path | None) -> AppConfig:
    if path is None or not path.is_file():
        return AppConfig()
    data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    inv = data.get("inventory") or {}
    oll = data.get("ollama") or {}
    return AppConfig(
        inventory=InventoryConfig(
            project_depth=int(inv.get("project_depth", 2)),
            ignore_dir_names=tuple(
                str(x)
                for x in (
                    inv.get("ignore_dir_names") or InventoryConfig.ignore_dir_names
                )
            ),
            hint_substrings=tuple(
                str(x)
                for x in (inv.get("hint_substrings") or InventoryConfig.hint_substrings)
            ),
            interesting_extensions=tuple(
                str(x).lower().lstrip(".")
                for x in (
                    inv.get("interesting_extensions")
                    or InventoryConfig.interesting_extensions
                )
            ),
        ),
        ollama=OllamaConfig(
            base_url=str(oll.get("base_url", "http://127.0.0.1:11434")).rstrip("/"),
            model=str(oll.get("model", "llama3.2")),
            max_file_bytes=int(oll.get("max_file_bytes", 512_000)),
            max_sample_files=int(oll.get("max_sample_files", 12)),
            skip_name_substrings=tuple(
                str(x)
                for x in (
                    oll.get("skip_name_substrings") or OllamaConfig.skip_name_substrings
                )
            ),
        ),
    )


def default_config_path(vault: Path) -> Path:
    return vault / "99_System" / DEFAULT_CONFIG_NAME
