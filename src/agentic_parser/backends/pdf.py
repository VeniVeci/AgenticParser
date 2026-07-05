from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from agentic_parser.backends.base import BackendError
from agentic_parser.backends.inspection import classify_page, should_use_ocr
from agentic_parser.ir import BlockIR, DocumentIR, PageIR, SpanIR, StyleEvidence


STRIKE_RE = re.compile(r"~~(?P<tilde>.*?)~~|<s>(?P<html>.*?)</s>", re.IGNORECASE)


class PdfBackend:
    name = "pdf-pymupdf"

    def __init__(
        self,
        ocr_mode: str = "off",
        ocr_min_garbled_ratio: float = 0.02,
    ) -> None:
        self.ocr_mode = ocr_mode
        self.ocr_min_garbled_ratio = ocr_min_garbled_ratio

    def parse(self, path: Path, doc_family: str | None = None) -> DocumentIR:
        try:
            import fitz
        except ImportError as exc:
            raise BackendError("PDF parsing requires PyMuPDF (`fitz`).") from exc

        path = path.resolve()
        source_hash = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
        pages: list[PageIR] = []
        page_reports: list[dict[str, Any]] = []
        ocr_events: list[dict[str, Any]] = []

        with fitz.open(path) as pdf:
            for page_index, page in enumerate(pdf):
                page_no = page_index + 1
                text = page.get_text("text") or ""
                image_count = len(page.get_image_info())
                table_count = self._table_count(page)
                inspection = classify_page(page_no, text, image_count, table_count)
                metadata = {"inspection": inspection.to_dict()}

                if should_use_ocr(inspection, self.ocr_mode, self.ocr_min_garbled_ratio):
                    event = {
                        "page": page_no,
                        "requested": True,
                        "used": False,
                        "reason": "ocr_engine_not_configured",
                        "trigger_page_type": inspection.page_type,
                        "trigger_garbled_ratio": inspection.garbled_ratio,
                    }
                    ocr_events.append(event)
                    metadata["ocr"] = event

                blocks = self._blocks_from_text(text, page_no)
                pages.append(PageIR(page_no=page_no, blocks=blocks, metadata=metadata))
                page_reports.append(
                    {
                        **inspection.to_dict(),
                        "blocks": len(blocks),
                        "ocr_requested": bool(metadata.get("ocr")),
                    }
                )

            pdf_metadata = dict(pdf.metadata or {})
            page_count = pdf.page_count

        return DocumentIR(
            doc_id=source_hash,
            source_path=str(path),
            doc_family=doc_family or "generic",
            parser_backend=self.name,
            pages=pages,
            metadata={
                "backend_report": {
                    "schema_version": 1,
                    "format": "pdf",
                    "page_count": page_count,
                    "pdf_metadata": _public_pdf_metadata(pdf_metadata),
                    "pages": page_reports,
                    "ocr": {
                        "mode": self.ocr_mode,
                        "event_count": len(ocr_events),
                        "events": ocr_events,
                    },
                }
            },
        )

    def _blocks_from_text(self, text: str, page_no: int) -> list[BlockIR]:
        chunks = [chunk.strip() for chunk in re.split(r"\n\s*\n", text) if chunk.strip()]
        if not chunks and text.strip():
            chunks = [line.strip() for line in text.splitlines() if line.strip()]
        blocks: list[BlockIR] = []
        for index, chunk in enumerate(chunks, start=1):
            block_type = self._classify_block(chunk)
            clean = chunk.replace("\n", " ")
            blocks.append(
                BlockIR(
                    id=f"p{page_no}-b{index}",
                    type=block_type,
                    reading_order=index,
                    spans=self._parse_spans(clean, page_no, index),
                    metadata={},
                )
            )
        return blocks

    def _classify_block(self, text: str) -> str:
        stripped = text.strip()
        if re.match(r"^\d+(?:\.\d+)*[.)]\s+", stripped):
            return "heading"
        if len(stripped) < 120 and stripped.endswith(":"):
            return "heading"
        return "paragraph"

    def _parse_spans(self, text: str, page_no: int, block_index: int) -> list[SpanIR]:
        spans: list[SpanIR] = []
        cursor = 0
        span_index = 1
        for match in STRIKE_RE.finditer(text):
            if match.start() > cursor:
                spans.append(
                    SpanIR(
                        id=f"p{page_no}-b{block_index}-s{span_index}",
                        text=text[cursor : match.start()],
                    )
                )
                span_index += 1
            struck_text = match.group("tilde") or match.group("html") or ""
            spans.append(
                SpanIR(
                    id=f"p{page_no}-b{block_index}-s{span_index}",
                    text=struck_text,
                    style_evidence=StyleEvidence(
                        strike=True,
                        sources=["pdf_text_revision_marker"],
                    ),
                )
            )
            span_index += 1
            cursor = match.end()
        if cursor < len(text):
            spans.append(
                SpanIR(id=f"p{page_no}-b{block_index}-s{span_index}", text=text[cursor:])
            )
        return spans

    def _table_count(self, page: Any) -> int:
        try:
            return len(page.find_tables().tables)
        except Exception:
            return 0


def _public_pdf_metadata(metadata: dict[str, Any]) -> dict[str, Any]:
    allowed = {"format", "encryption", "producer", "creator"}
    return {key: value for key, value in metadata.items() if key in allowed and value}
