from __future__ import annotations

import hashlib
import re
import tomllib
from pathlib import Path

from agentic_parser.ir import BlockIR, DocumentIR, PageIR, SpanIR, StyleEvidence


FRONTMATTER_RE = re.compile(r"\A\+\+\+\s*\n(?P<body>.*?)\n\+\+\+\s*\n?", re.DOTALL)
STRIKE_RE = re.compile(r"~~(?P<tilde>.*?)~~|<s>(?P<html>.*?)</s>", re.IGNORECASE)


class PlainMarkdownBackend:
    name = "plain-markdown"

    def parse(self, path: Path, doc_family: str | None = None) -> DocumentIR:
        raw = path.read_text(encoding="utf-8")
        metadata, body = self._extract_frontmatter(raw)
        source_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
        resolved_family = doc_family or metadata.get("doc_family", "generic")
        template_cluster = metadata.get("template_cluster", "unknown")

        blocks = []
        for index, block_text in enumerate(self._split_blocks(body), start=1):
            block_type, clean_text, block_meta = self._classify_block(block_text)
            spans = self._parse_spans(clean_text, block_index=index)
            blocks.append(
                BlockIR(
                    id=f"p1-b{index}",
                    type=block_type,
                    reading_order=index,
                    spans=spans,
                    metadata=block_meta,
                )
            )

        return DocumentIR(
            doc_id=source_hash,
            source_path=str(path),
            doc_family=resolved_family,
            template_cluster=template_cluster,
            parser_backend=self.name,
            pages=[PageIR(page_no=1, blocks=blocks)],
            metadata=metadata,
        )

    def _extract_frontmatter(self, raw: str) -> tuple[dict[str, str], str]:
        match = FRONTMATTER_RE.match(raw)
        if not match:
            return {}, raw
        metadata = tomllib.loads(match.group("body"))
        return metadata, raw[match.end() :]

    def _split_blocks(self, body: str) -> list[str]:
        blocks = []
        current = []
        for line in body.splitlines():
            if line.strip() == "":
                if current:
                    blocks.append("\n".join(current).strip())
                    current = []
                continue
            if line.startswith("#") and current:
                blocks.append("\n".join(current).strip())
                current = [line]
            else:
                current.append(line)
        if current:
            blocks.append("\n".join(current).strip())
        return blocks

    def _classify_block(self, text: str) -> tuple[str, str, dict[str, int | str]]:
        stripped = text.strip()
        labeled_block = self._classify_labeled_block(stripped)
        if labeled_block:
            return labeled_block

        if text.startswith("#"):
            marker, _, title = text.partition(" ")
            if marker and set(marker) == {"#"}:
                level = len(marker)
                return "heading", title.strip(), {"level": level}
        return "paragraph", text.replace("\n", " "), {}

    def _classify_labeled_block(self, text: str) -> tuple[str, str, dict[str, str]] | None:
        labels = {
            "header": "header",
            "footer": "footer",
            "watermark": "watermark",
            "comment": "comment",
            "Header": "header",
            "Footer": "footer",
            "Watermark": "watermark",
            "Comment": "comment",
            "页眉": "header",
            "页脚": "footer",
            "水印": "watermark",
            "批注": "comment",
        }
        for label, block_type in labels.items():
            for prefix in (f"[{label}]", f"【{label}】", f"{label}:", f"{label}："):
                if text.startswith(prefix):
                    return block_type, text.removeprefix(prefix).strip(), {"label": label}
        return None

    def _parse_spans(self, text: str, block_index: int) -> list[SpanIR]:
        spans = []
        cursor = 0
        span_index = 1

        for match in STRIKE_RE.finditer(text):
            if match.start() > cursor:
                spans.append(
                    SpanIR(
                        id=f"p1-b{block_index}-s{span_index}",
                        text=text[cursor : match.start()],
                    )
                )
                span_index += 1

            struck_text = match.group("tilde") or match.group("html") or ""
            spans.append(
                SpanIR(
                    id=f"p1-b{block_index}-s{span_index}",
                    text=struck_text,
                    style_evidence=StyleEvidence(
                        strike=True,
                        sources=["markdown_strike_syntax"],
                    ),
                )
            )
            span_index += 1
            cursor = match.end()

        if cursor < len(text):
            spans.append(
                SpanIR(
                    id=f"p1-b{block_index}-s{span_index}",
                    text=text[cursor:],
                )
            )

        return spans
