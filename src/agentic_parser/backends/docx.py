from __future__ import annotations

import hashlib
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from agentic_parser.backends.base import BackendError
from agentic_parser.backends.inspection import classify_page
from agentic_parser.ir import BlockIR, DocumentIR, PageIR, SpanIR, StyleEvidence


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
}


class DocxBackend:
    name = "docx-ooxml"

    def parse(self, path: Path, doc_family: str | None = None) -> DocumentIR:
        path = path.resolve()
        if not zipfile.is_zipfile(path):
            raise BackendError(f"Invalid DOCX file: {path}")
        source_hash = hashlib.sha256(path.read_bytes()).hexdigest()[:16]

        with zipfile.ZipFile(path) as archive:
            try:
                document_xml = archive.read("word/document.xml")
            except KeyError as exc:
                raise BackendError("DOCX is missing word/document.xml.") from exc

        root = ET.fromstring(document_xml)
        blocks: list[BlockIR] = []
        stats = {"paragraphs": 0, "headings": 0, "tables": 0, "table_rows": 0}
        for child in root.findall(".//w:body/*", NS):
            tag = _local_name(child.tag)
            if tag == "p":
                block = self._paragraph_block(child, len(blocks) + 1)
                if block and block.text(include_dropped=True).strip():
                    blocks.append(block)
                    stats["paragraphs"] += 1
                    if block.type == "heading":
                        stats["headings"] += 1
            elif tag == "tbl":
                block = self._table_block(child, len(blocks) + 1)
                if block:
                    blocks.append(block)
                    stats["tables"] += 1
                    stats["table_rows"] += int(block.metadata.get("rows", 0))

        text = "\n".join(block.text(include_dropped=True) for block in blocks)
        inspection = classify_page(1, text, image_count=0, table_count=stats["tables"])
        page = PageIR(page_no=1, blocks=blocks, metadata={"inspection": inspection.to_dict()})

        return DocumentIR(
            doc_id=source_hash,
            source_path=str(path),
            doc_family=doc_family or "generic",
            parser_backend=self.name,
            pages=[page],
            metadata={
                "backend_report": {
                    "schema_version": 1,
                    "format": "docx",
                    "classification": {"blocks_by_type": stats},
                    "pages": [{**inspection.to_dict(), "blocks": len(blocks)}],
                }
            },
        )

    def _paragraph_block(self, paragraph: ET.Element, index: int) -> BlockIR | None:
        spans = self._paragraph_spans(paragraph, index)
        if not spans:
            return None
        style = paragraph.find("./w:pPr/w:pStyle", NS)
        style_value = style.get(f"{{{NS['w']}}}val", "") if style is not None else ""
        block_type = "heading" if re.search(r"heading|title", style_value, re.I) else "paragraph"
        metadata = {"style": style_value} if style_value else {}
        if block_type == "heading":
            match = re.search(r"(\d+)$", style_value)
            metadata["level"] = int(match.group(1)) if match else 1
        return BlockIR(
            id=f"p1-b{index}",
            type=block_type,
            reading_order=index,
            spans=spans,
            metadata=metadata,
        )

    def _paragraph_spans(self, paragraph: ET.Element, block_index: int) -> list[SpanIR]:
        spans: list[SpanIR] = []
        for run in paragraph.findall("./w:r", NS):
            text = "".join(node.text or "" for node in run.findall(".//w:t", NS))
            if not text:
                continue
            strike = run.find("./w:rPr/w:strike", NS) is not None or run.find("./w:rPr/w:dstrike", NS) is not None
            spans.append(
                SpanIR(
                    id=f"p1-b{block_index}-s{len(spans) + 1}",
                    text=text,
                    style_evidence=StyleEvidence(
                        strike=strike,
                        sources=["docx_run_property"] if strike else [],
                    ),
                )
            )
        return spans

    def _table_block(self, table: ET.Element, index: int) -> BlockIR | None:
        rows: list[list[str]] = []
        for row in table.findall("./w:tr", NS):
            values = []
            for cell in row.findall("./w:tc", NS):
                values.append(_cell_text(cell))
            if any(value.strip() for value in values):
                rows.append(values)
        if not rows:
            return None
        width = max(len(row) for row in rows)
        normalized = [row + [""] * (width - len(row)) for row in rows]
        lines = [
            "| " + " | ".join(_table_cell(value) for value in normalized[0]) + " |",
            "| " + " | ".join(["---"] * width) + " |",
        ]
        lines.extend(
            "| " + " | ".join(_table_cell(value) for value in row) + " |"
            for row in normalized[1:]
        )
        return BlockIR(
            id=f"p1-b{index}",
            type="table",
            reading_order=index,
            spans=[SpanIR(id=f"p1-b{index}-s1", text="\n".join(lines))],
            metadata={"rows": len(rows), "columns": width},
        )


def _cell_text(cell: ET.Element) -> str:
    paragraphs = []
    for paragraph in cell.findall("./w:p", NS):
        text = "".join(node.text or "" for node in paragraph.findall(".//w:t", NS))
        if text.strip():
            paragraphs.append(text.strip())
    return "<br>".join(paragraphs)


def _table_cell(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip().replace("|", "\\|")


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]
