from __future__ import annotations

import json
import re
from pathlib import Path

from agentic_parser.ir import DocumentIR


def export_markdown(document: DocumentIR) -> str:
    lines = []
    for page in document.pages:
        for block in page.blocks:
            if block.dropped:
                continue

            text = _normalize_export_text(block.text(include_dropped=False)).strip()
            if not text:
                continue

            if block.type == "heading":
                level = int(block.metadata.get("level", 1))
                lines.append(f"{'#' * level} {text}")
            else:
                lines.append(text)

            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _normalize_export_text(text: str) -> str:
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    return text


def write_json(path: Path, payload: dict) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
