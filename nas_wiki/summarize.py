from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from nas_wiki.config import OllamaConfig
from nas_wiki.extract import ExtractedText, extract_text
from nas_wiki.note_ops import (
    compute_inputs_fingerprint,
    find_note_by_project_id,
    load_note,
    replace_llm_section,
    save_note,
)
from nas_wiki.ollama_client import OllamaClient
from nas_wiki.queue import load_queue, now_iso, pick_next, save_queue


@dataclass
class SummarizeResult:
    project_id: str
    state: str
    fingerprint: str
    used_files: list[str]
    error: str = ""


def _cache_path(vault: Path) -> Path:
    return vault / "99_System" / "summarize_cache.json"


def _load_cache(vault: Path) -> dict[str, str]:
    p = _cache_path(vault)
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_cache(vault: Path, cache: dict[str, str]) -> None:
    p = _cache_path(vault)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")


def _choose_sample_files(root: Path, cfg: OllamaConfig) -> list[Path]:
    """
    まず md/txt、次に pdf/docx/pptx/xlsx を少数サンプルする。
    """
    if not root.is_dir():
        return []

    skip_subs = [s.lower() for s in cfg.skip_name_substrings]

    def is_skippable(p: Path) -> bool:
        low = (p.name or "").lower()
        return any(s in low for s in skip_subs)

    texts: list[Path] = []
    docs: list[Path] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if is_skippable(p):
            continue
        ext = p.suffix.lower().lstrip(".")
        if ext in {"md", "txt", "log"}:
            texts.append(p)
        elif ext in {"pdf", "docx", "pptx", "xlsx", "xlsm", "xltx", "xltm"}:
            docs.append(p)

    # 小さいファイル優先（読み取り軽量化）
    def by_size(p: Path) -> int:
        try:
            return p.stat().st_size
        except OSError:
            return 10**18

    texts.sort(key=by_size)
    docs.sort(key=by_size)

    picked: list[Path] = []
    picked.extend(texts[: max(0, cfg.max_sample_files // 2)])
    if len(picked) < cfg.max_sample_files:
        picked.extend(docs[: cfg.max_sample_files - len(picked)])
    return picked[: cfg.max_sample_files]


def _build_prompt(
    *,
    project_name: str,
    source_path: str,
    extracts: list[ExtractedText],
) -> tuple[str, str]:
    system = (
        "あなたは社内ナレッジ整備のための要約アシスタントです。"
        "機密に配慮し、与えられた抜粋の範囲だけで推測しすぎずに要約してください。"
        "日本語で、Obsidian に貼れる Markdown を出力してください。"
    )

    parts: list[str] = []
    parts.append(f"プロジェクト名: {project_name}")
    parts.append(f"原本パス: {source_path}")
    parts.append("")
    parts.append("以下はプロジェクト配下から抽出したテキスト（サンプル）です。")
    parts.append("この情報だけを根拠に、次のセクション構成でまとめてください。")
    parts.append("")
    parts.append("## 概要（3行）")
    parts.append("## 目的 / 背景")
    parts.append("## 成果物")
    parts.append("## 技術 / 構成（分かる範囲）")
    parts.append("## 重要な学び・再利用できる資産")
    parts.append("## 不明点（追加で読むべきもの）")
    parts.append("")
    parts.append("---")
    parts.append("### 抽出テキスト")
    for ex in extracts:
        parts.append(f"\n[File] {ex.path} ({ex.kind})\n")
        parts.append(ex.text.strip()[:8000])
        parts.append("\n---")

    user = "\n".join(parts)
    return system, user


def summarize_next(
    *,
    vault: Path,
    limit: int,
    config: OllamaConfig,
    dry_run: bool = False,
) -> list[SummarizeResult]:
    queue = load_queue(vault)
    targets = pick_next(queue, limit=limit)
    cache = _load_cache(vault)

    results: list[SummarizeResult] = []

    for item in targets:
        item.state = "running"
        item.updated_at = now_iso()
        item.last_error = ""
        if not dry_run:
            save_queue(vault, queue)

        note_path = find_note_by_project_id(vault, item.project_id)
        if note_path is None:
            item.state = "failed"
            item.updated_at = now_iso()
            item.last_error = "note not found"
            results.append(
                SummarizeResult(
                    project_id=item.project_id,
                    state=item.state,
                    fingerprint="",
                    used_files=[],
                    error=item.last_error,
                )
            )
            if not dry_run:
                save_queue(vault, queue)
            continue

        post = load_note(note_path)
        project_name = str(post.get("display_name") or note_path.stem)
        source_path = str(post.get("source_path") or item.source_path)
        root = Path(source_path)

        sample_files = _choose_sample_files(root, config)
        fingerprint = compute_inputs_fingerprint(sample_files)
        if cache.get(item.project_id) == fingerprint:
            item.state = "skipped"
            item.updated_at = now_iso()
            results.append(
                SummarizeResult(
                    project_id=item.project_id,
                    state=item.state,
                    fingerprint=fingerprint,
                    used_files=[str(p) for p in sample_files],
                )
            )
            if not dry_run:
                save_queue(vault, queue)
            continue

        extracts: list[ExtractedText] = []
        for p in sample_files:
            ex = extract_text(p, max_bytes=config.max_file_bytes)
            if ex is not None and ex.text.strip():
                extracts.append(ex)

        if not extracts:
            # サンプルが空（サンプルディレクトリのようなケース）
            summary_md = (
                "（要約対象となるテキストが見つかりませんでした。"
                "README や議事録、提案書などのファイルがある場合は、"
                "それらが優先サンプルされます。）"
            )
            used_files = [str(p) for p in sample_files]
            if not dry_run:
                post.content = replace_llm_section(post.content, summary_md)
                save_note(note_path, post)
                cache[item.project_id] = fingerprint
                _save_cache(vault, cache)

            item.state = "done"
            item.updated_at = now_iso()
            if not dry_run:
                save_queue(vault, queue)
            results.append(
                SummarizeResult(
                    project_id=item.project_id,
                    state=item.state,
                    fingerprint=fingerprint,
                    used_files=used_files,
                )
            )
            continue

        system, user = _build_prompt(
            project_name=project_name,
            source_path=source_path,
            extracts=extracts,
        )

        client = OllamaClient(base_url=config.base_url, model=config.model)
        try:
            summary_md = client.chat(system=system, user=user)
        except Exception as e:
            item.state = "failed"
            item.updated_at = now_iso()
            item.last_error = f"{type(e).__name__}: {e}"
            if not dry_run:
                save_queue(vault, queue)
            results.append(
                SummarizeResult(
                    project_id=item.project_id,
                    state=item.state,
                    fingerprint=fingerprint,
                    used_files=[str(p) for p in sample_files],
                    error=item.last_error,
                )
            )
            continue

        used_files = [str(p.path) for p in extracts]
        summary_with_evidence = (
            summary_md.rstrip()
            + "\n\n---\n\n"
            + "## 参照したファイル（証跡）\n"
            + "\n".join(f"- `{p}`" for p in used_files)
            + "\n"
        )

        if not dry_run:
            post.content = replace_llm_section(post.content, summary_with_evidence)
            save_note(note_path, post)
            cache[item.project_id] = fingerprint
            _save_cache(vault, cache)

        item.state = "done"
        item.updated_at = now_iso()
        if not dry_run:
            save_queue(vault, queue)

        results.append(
            SummarizeResult(
                project_id=item.project_id,
                state=item.state,
                fingerprint=fingerprint,
                used_files=used_files,
            )
        )

    return results
