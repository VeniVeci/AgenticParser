from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any

from agentic_parser.critics.quality import QualityIssue
from agentic_parser.ir import DocumentIR


@dataclass
class QualityScore:
    completeness: float
    structure: float
    content: float
    tables: float
    review_risk: float
    metrics: dict[str, Any] = field(default_factory=dict)
    risk_pages: list[int] = field(default_factory=list)

    @property
    def total(self) -> float:
        return round(
            self.completeness
            + self.structure
            + self.content
            + self.tables
            + self.review_risk,
            1,
        )

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), "total": self.total}


def score_document_quality(
    document: DocumentIR,
    markdown: str,
    issues_after: list[QualityIssue],
) -> QualityScore:
    metrics = _collect_metrics(document, markdown)
    risk_pages = _risk_pages(document, markdown, issues_after)

    completeness = 10.0
    completeness += 10.0 if metrics["exported_chars"] > 0 else 0.0
    completeness += 5.0 if metrics["pages_with_blocks"] == metrics["page_count"] else 0.0
    completeness += 5.0 if not metrics["empty_pages"] else max(0.0, 5.0 - len(metrics["empty_pages"]))

    structure = 5.0
    structure += min(7.0, metrics["headings"] * 1.0)
    structure += min(5.0, metrics["paragraphs"] * 0.25)
    structure += 3.0 if metrics["page_count"] > 0 else 0.0

    content = 20.0
    content -= min(8.0, metrics["remaining_strike_markers"] * 1.0)
    content -= min(8.0, metrics["suspicious_unicode_ratio"] * 120)
    content -= min(4.0, len([issue for issue in issues_after if issue.severity == "warning"]) * 1.5)
    content = max(0.0, content)

    tables = 5.0 + min(15.0, metrics["tables"] * 5.0 + metrics["table_rows"] * 0.2)

    review_risk = 10.0
    review_risk -= min(5.0, len(risk_pages) * 0.8)
    review_risk -= min(4.0, len(issues_after) * 1.0)
    review_risk = max(0.0, review_risk)

    return QualityScore(
        completeness=round(min(30.0, completeness), 1),
        structure=round(min(20.0, structure), 1),
        content=round(min(20.0, content), 1),
        tables=round(min(20.0, tables), 1),
        review_risk=round(min(10.0, review_risk), 1),
        metrics=metrics,
        risk_pages=risk_pages,
    )


def _collect_metrics(document: DocumentIR, markdown: str) -> dict[str, Any]:
    page_count = len(document.pages)
    table_blocks = [
        block
        for page in document.pages
        for block in page.blocks
        if block.type == "table" and not block.dropped
    ]
    suspicious_unicode_count = len(
        re.findall(
            r"[\ufffd\u0500-\u052f\u0530-\u058f\u0d80-\u0dff\u0f00-\u0fff\u1400-\u167f\ua900-\ua92f]",
            markdown,
        )
    )
    return {
        "exported_chars": len(markdown.strip()),
        "page_count": page_count,
        "pages_with_blocks": sum(1 for page in document.pages if page.blocks),
        "empty_pages": [
            page.page_no
            for page in document.pages
            if not any(block.text().strip() for block in page.blocks)
        ],
        "headings": sum(
            1
            for page in document.pages
            for block in page.blocks
            if block.type == "heading" and not block.dropped
        ),
        "paragraphs": sum(
            1
            for page in document.pages
            for block in page.blocks
            if block.type == "paragraph" and not block.dropped
        ),
        "tables": len(table_blocks),
        "table_rows": sum(int(block.metadata.get("rows", 0)) for block in table_blocks),
        "remaining_strike_markers": markdown.count("~~"),
        "suspicious_unicode_count": suspicious_unicode_count,
        "suspicious_unicode_ratio": suspicious_unicode_count / max(1, len(markdown)),
    }


def _risk_pages(
    document: DocumentIR,
    markdown: str,
    issues_after: list[QualityIssue],
) -> list[int]:
    risk_pages = {issue.page_no for issue in issues_after}
    for page in document.pages:
        inspection = page.metadata.get("inspection", {})
        if inspection.get("confidence", 1.0) < 0.65:
            risk_pages.add(page.page_no)
        if inspection.get("warnings"):
            risk_pages.add(page.page_no)
        if inspection.get("garbled_ratio", 0.0) > 0.02:
            risk_pages.add(page.page_no)
    if "~~" in markdown:
        risk_pages.update(page.page_no for page in document.pages)
    return sorted(risk_pages)
