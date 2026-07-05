from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from agentic_parser.pipeline import run_parse_pipeline


SUPPORTED_SUFFIXES = {".md", ".markdown", ".txt", ".pdf", ".docx"}


@dataclass
class BatchItem:
    source: str
    output_dir: str
    seconds: float
    status: str
    error: str | None = None
    quality_total: float | None = None
    applied_rules: int | None = None


def run_batch(
    input_dir: Path,
    output_dir: Path,
    memory_dir: Path,
    doc_family: str | None = None,
    backend_name: str | None = None,
    revision_agent: str = "none",
) -> list[BatchItem]:
    output_dir.mkdir(parents=True, exist_ok=True)
    results: list[BatchItem] = []
    sources = sorted(
        path for path in input_dir.rglob("*") if path.suffix.lower() in SUPPORTED_SUFFIXES
    )
    for source in sources:
        item_dir = output_dir / _safe_stem(source)
        item_dir.mkdir(parents=True, exist_ok=True)
        start = time.perf_counter()
        try:
            result = run_parse_pipeline(
                input_path=source,
                memory_dir=memory_dir,
                doc_family=doc_family,
                backend_name=backend_name,
                revision_agent=revision_agent,
            )
            (item_dir / "parsed.md").write_text(result.markdown, encoding="utf-8")
            (item_dir / "parsed.ir.json").write_text(
                json.dumps(result.document.to_dict(), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            (item_dir / "report.json").write_text(
                json.dumps(result.report(), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            item = BatchItem(
                source=str(source),
                output_dir=str(item_dir),
                seconds=round(time.perf_counter() - start, 3),
                status="ok",
                quality_total=result.quality_score.total,
                applied_rules=result.applied_rules,
            )
        except Exception as exc:
            item = BatchItem(
                source=str(source),
                output_dir=str(item_dir),
                seconds=round(time.perf_counter() - start, 3),
                status="failed",
                error=str(exc),
            )
        results.append(item)
        (output_dir / "batch_summary.json").write_text(
            json.dumps([asdict(result) for result in results], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return results


def _safe_stem(path: Path) -> str:
    value = "".join(char if char.isalnum() or char in "._-" else "_" for char in path.stem)
    return value[:100] or "document"
