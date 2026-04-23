from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class ExtractedText:
    path: str
    kind: str  # md/txt/pdf/docx/pptx/xlsx/unknown
    text: str


def _read_text_file(path: Path, *, max_bytes: int) -> str:
    b = path.read_bytes()
    if len(b) > max_bytes:
        b = b[:max_bytes]
    # まず utf-8、ダメなら cp932 を試す（NASにありがち）
    for enc in ("utf-8", "utf-8-sig", "cp932"):
        try:
            return b.decode(enc, errors="replace")
        except Exception:
            continue
    return b.decode("utf-8", errors="replace")


def extract_text(path: Path, *, max_bytes: int) -> ExtractedText | None:
    if not path.is_file():
        return None

    ext = path.suffix.lower().lstrip(".")
    kind = ext or "unknown"

    try:
        if ext in {"md", "txt", "log"}:
            return ExtractedText(
                str(path), kind, _read_text_file(path, max_bytes=max_bytes)
            )

        if ext == "pdf":
            from pypdf import PdfReader

            reader = PdfReader(str(path))
            out: list[str] = []
            for page in reader.pages[:20]:
                t = page.extract_text() or ""
                if t.strip():
                    out.append(t)
                if sum(len(x) for x in out) > max_bytes:
                    break
            return ExtractedText(str(path), kind, "\n\n".join(out)[:max_bytes])

        if ext == "docx":
            import docx

            d = docx.Document(str(path))
            out = "\n".join(p.text for p in d.paragraphs if p.text)
            return ExtractedText(str(path), kind, out[:max_bytes])

        if ext == "pptx":
            from pptx import Presentation

            prs = Presentation(str(path))
            texts: list[str] = []
            for slide in prs.slides[:30]:
                for shape in slide.shapes:
                    if hasattr(shape, "text") and getattr(shape, "text"):
                        t = str(getattr(shape, "text")).strip()
                        if t:
                            texts.append(t)
                if sum(len(x) for x in texts) > max_bytes:
                    break
            return ExtractedText(str(path), kind, "\n\n".join(texts)[:max_bytes])

        if ext in {"xlsx", "xlsm", "xltx", "xltm"}:
            from openpyxl import load_workbook

            wb = load_workbook(str(path), read_only=True, data_only=True)
            out: list[str] = []
            for ws in wb.worksheets[:5]:
                out.append(f"[Sheet] {ws.title}")
                for row in ws.iter_rows(values_only=True):
                    # 先頭数列だけ
                    vals = [v for v in row[:20] if v not in (None, "")]
                    if not vals:
                        continue
                    out.append(" | ".join(str(v) for v in vals))
                    if sum(len(x) for x in out) > max_bytes:
                        break
                if sum(len(x) for x in out) > max_bytes:
                    break
            return ExtractedText(str(path), kind, "\n".join(out)[:max_bytes])
    except Exception:
        # 抽出失敗はスキップ（全体は止めない）
        return None

    return None
