from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from agentic_parser.ir import BlockIR, DocumentIR, SpanIR


FRONTMATTER_RE = re.compile(r"\A\+\+\+\s*\n(?P<body>.*?)\n\+\+\+\s*\n?", re.DOTALL)


@dataclass(frozen=True)
class MemoryRule:
    id: str
    action: str
    reason: str
    priority: int
    scope: dict[str, str]
    trigger: dict[str, str]
    body: str
    path: Path

    def matches(self, document: DocumentIR, block: BlockIR, span: SpanIR) -> bool:
        doc_family = self.scope.get("doc_family", "*")
        if doc_family not in ("*", document.doc_family):
            return False

        template_cluster = self.scope.get("template_cluster", "*")
        if template_cluster not in ("*", document.template_cluster):
            return False

        trigger_block_type = self.trigger.get("block_type")
        if trigger_block_type and trigger_block_type != block.type:
            return False

        trigger_style = self.trigger.get("style")
        if trigger_style == "strike" and not span.style_evidence.strike:
            return False

        text_contains = self.trigger.get("text_contains")
        if text_contains and text_contains not in span.text and text_contains not in block.text(
            include_dropped=True
        ):
            return False

        return True


class MemoryBank:
    def __init__(self, rules: list[MemoryRule]):
        self.rules = sorted(rules, key=lambda rule: rule.priority, reverse=True)

    @classmethod
    def load(cls, directory: Path) -> "MemoryBank":
        rules = []
        if not directory.exists():
            return cls(rules)
        for path in sorted(directory.glob("*.md")):
            rules.append(load_rule(path))
        return cls(rules)

    def matching_rules(
        self, document: DocumentIR, block: BlockIR, span: SpanIR
    ) -> list[MemoryRule]:
        return [rule for rule in self.rules if rule.matches(document, block, span)]


def load_rule(path: Path) -> MemoryRule:
    raw = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(raw)
    if not match:
        raise ValueError(f"Memory rule {path} is missing TOML frontmatter.")

    data = tomllib.loads(match.group("body"))
    return MemoryRule(
        id=str(data["id"]),
        action=str(data["action"]),
        reason=str(data.get("reason", "")),
        priority=int(data.get("priority", 0)),
        scope=dict(data.get("scope", {})),
        trigger=dict(data.get("trigger", {})),
        body=raw[match.end() :].strip(),
        path=path,
    )
