from pathlib import Path

from agentic_parser.backends.base import BackendError, ParserBackend
from agentic_parser.backends.docx import DocxBackend
from agentic_parser.backends.pdf import PdfBackend
from agentic_parser.backends.plain_markdown import PlainMarkdownBackend


def backend_for_path(path: Path, backend_name: str | None = None) -> ParserBackend:
    requested = (backend_name or "auto").lower()
    suffix = path.suffix.lower()
    if requested in {"auto", ""}:
        if suffix in {".md", ".markdown", ".txt"}:
            return PlainMarkdownBackend()
        if suffix == ".pdf":
            return PdfBackend()
        if suffix == ".docx":
            return DocxBackend()
        raise BackendError(f"Unsupported input type: {path.suffix}")
    if requested in {"markdown", "plain-markdown", "md"}:
        return PlainMarkdownBackend()
    if requested in {"pdf", "pymupdf"}:
        return PdfBackend()
    if requested in {"docx", "word"}:
        return DocxBackend()
    raise BackendError(f"Unknown backend: {backend_name}")


__all__ = [
    "BackendError",
    "DocxBackend",
    "ParserBackend",
    "PdfBackend",
    "PlainMarkdownBackend",
    "backend_for_path",
]
