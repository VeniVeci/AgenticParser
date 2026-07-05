from __future__ import annotations

from dataclasses import asdict, dataclass

from agentic_parser.ir import DocumentIR


@dataclass
class QualityIssue:
    code: str
    severity: str
    page_no: int
    block_id: str
    span_id: str
    message: str

    def to_dict(self) -> dict[str, str | int]:
        return asdict(self)


def inspect_document(document: DocumentIR) -> list[QualityIssue]:
    issues = []
    for page, block, span in document.iter_spans():
        if block.type in {"header", "footer", "watermark", "comment"} and not block.dropped:
            issues.append(
                QualityIssue(
                    code=f"{block.type}_retained",
                    severity="warning",
                    page_no=page.page_no,
                    block_id=block.id,
                    span_id=span.id,
                    message=f"类型为 '{block.type}' 的 block 仍保留在导出内容中。",
                )
            )
            continue

        if span.style_evidence.strike and not span.dropped:
            issues.append(
                QualityIssue(
                    code="strike_text_retained",
                    severity="warning",
                    page_no=page.page_no,
                    block_id=block.id,
                    span_id=span.id,
                    message="删除线文字仍保留在导出内容中。",
                )
            )
    return issues
