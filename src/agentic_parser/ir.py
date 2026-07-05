from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class StyleEvidence:
    strike: bool = False
    underline: bool = False
    highlight: bool = False
    sources: list[str] = field(default_factory=list)
    confidence: float | None = None


@dataclass
class PolicyTrace:
    rule_id: str
    action: str
    reason: str


@dataclass
class SpanIR:
    id: str
    text: str
    style_evidence: StyleEvidence = field(default_factory=StyleEvidence)
    dropped: bool = False
    traces: list[PolicyTrace] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class BlockIR:
    id: str
    type: str
    reading_order: int
    spans: list[SpanIR] = field(default_factory=list)
    dropped: bool = False
    traces: list[PolicyTrace] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def text(self, include_dropped: bool = False) -> str:
        if self.dropped and not include_dropped:
            return ""
        return "".join(
            span.text for span in self.spans if include_dropped or not span.dropped
        )


@dataclass
class PageIR:
    page_no: int
    blocks: list[BlockIR] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class DocumentIR:
    doc_id: str
    source_path: str
    doc_family: str = "generic"
    template_cluster: str = "unknown"
    parser_backend: str = "unknown"
    pages: list[PageIR] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def iter_spans(self):
        for page in self.pages:
            for block in page.blocks:
                for span in block.spans:
                    yield page, block, span

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
