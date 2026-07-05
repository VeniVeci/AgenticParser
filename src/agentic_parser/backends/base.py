from __future__ import annotations

from pathlib import Path
from typing import Protocol

from agentic_parser.ir import DocumentIR


class BackendError(RuntimeError):
    """Raised when a backend cannot parse a supported-looking file."""


class ParserBackend(Protocol):
    name: str

    def parse(self, path: Path, doc_family: str | None = None) -> DocumentIR:
        ...
