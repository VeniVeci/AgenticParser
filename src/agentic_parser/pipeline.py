from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from agentic_parser.agents import apply_revision_repair
from agentic_parser.backends import backend_for_path
from agentic_parser.critics import QualityIssue, inspect_document
from agentic_parser.critics.scoring import QualityScore, score_document_quality
from agentic_parser.exporters import export_markdown
from agentic_parser.ir import DocumentIR
from agentic_parser.policies import MemoryBank, apply_memory_rules


@dataclass
class ParseResult:
    document: DocumentIR
    markdown: str
    issues_before: list[QualityIssue]
    issues_after: list[QualityIssue]
    applied_rules: int
    quality_score: QualityScore
    revision_events: list[dict]

    def report(self) -> dict:
        return {
            "doc_id": self.document.doc_id,
            "source_path": self.document.source_path,
            "doc_family": self.document.doc_family,
            "template_cluster": self.document.template_cluster,
            "parser_backend": self.document.parser_backend,
            "applied_rules": self.applied_rules,
            "revision_events": self.revision_events,
            "issues_before": [issue.to_dict() for issue in self.issues_before],
            "issues_after": [issue.to_dict() for issue in self.issues_after],
            "quality": self.quality_score.to_dict(),
            "backend_report": self.document.metadata.get("backend_report", {}),
        }


def run_parse_pipeline(
    input_path: Path,
    memory_dir: Path,
    doc_family: str | None = None,
    backend_name: str | None = None,
    revision_agent: str = "none",
) -> ParseResult:
    backend = backend_for_path(input_path, backend_name)
    document = backend.parse(input_path, doc_family=doc_family)
    revision_events = apply_revision_repair(document, revision_agent)
    issues_before = inspect_document(document)
    memory = MemoryBank.load(memory_dir)
    applied_rules = apply_memory_rules(document, memory)
    issues_after = inspect_document(document)
    markdown = export_markdown(document)
    quality_score = score_document_quality(document, markdown, issues_after)

    return ParseResult(
        document=document,
        markdown=markdown,
        issues_before=issues_before,
        issues_after=issues_after,
        applied_rules=applied_rules,
        quality_score=quality_score,
        revision_events=revision_events,
    )
