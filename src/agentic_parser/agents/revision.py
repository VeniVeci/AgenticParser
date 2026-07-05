from __future__ import annotations

import re
from typing import Any

from agentic_parser.ir import DocumentIR


def apply_revision_repair(document: DocumentIR, kind: str = "none") -> list[dict[str, Any]]:
    """Run narrow local repairs before policy deletion without external services."""

    if kind == "none":
        document.metadata.setdefault("revision_agent", {"name": "none", "event_count": 0, "events": []})
        return []
    if kind != "heuristic":
        raise ValueError(f"Unknown revision repair agent: {kind}")

    events: list[dict[str, Any]] = []
    for page, block, span in document.iter_spans():
        original = span.text
        repaired = _strip_insert_markup(original)
        if repaired != original:
            span.text = repaired
            events.append(
                {
                    "page": page.page_no,
                    "block_id": block.id,
                    "span_id": span.id,
                    "agent": kind,
                    "status": "repaired",
                    "original": original,
                    "resolved": repaired,
                    "reason": "removed underline/insert markup without changing text",
                }
            )
    document.metadata["revision_agent"] = {
        "name": kind,
        "event_count": len(events),
        "events": events,
    }
    return events


def _strip_insert_markup(text: str) -> str:
    text = re.sub(r"</?u>", "", text, flags=re.IGNORECASE)
    text = re.sub(r"</?ins>", "", text, flags=re.IGNORECASE)
    return text
