from __future__ import annotations

import re
from dataclasses import asdict, dataclass


@dataclass
class PageInspection:
    page_number: int
    page_type: str
    confidence: float
    text_chars: int
    word_count: int
    image_count: int = 0
    table_count: int = 0
    has_text_layer: bool = True
    garbled_ratio: float = 0.0
    warnings: list[str] | None = None

    def to_dict(self) -> dict:
        data = asdict(self)
        data["warnings"] = data["warnings"] or []
        return data


def garbled_ratio(text: str) -> float:
    if not text:
        return 0.0
    suspicious = text.count("\ufffd")
    suspicious += len(
        re.findall(
            r"[\u0500-\u052f\u0530-\u058f\u0d80-\u0dff\u0f00-\u0fff\u1400-\u167f\ua900-\ua92f]",
            text,
        )
    )
    suspicious += sum(
        1
        for char in text
        if ord(char) < 32 and char not in {"\n", "\r", "\t"}
    )
    return suspicious / max(1, len(text))


def classify_page(
    page_number: int,
    text: str,
    image_count: int = 0,
    table_count: int = 0,
) -> PageInspection:
    stripped = text.strip()
    ratio = garbled_ratio(stripped)
    warnings: list[str] = []
    confidence = 0.85

    if ratio > 0.03:
        warnings.append("high_garbled_ratio")
        confidence -= 0.25

    if len(stripped) < 20 and image_count > 0:
        warnings.append("low_text_with_images")
        page_type = "image_or_scanned"
        confidence -= 0.35
    elif len(stripped) < 20:
        warnings.append("low_text")
        page_type = "empty_or_scanned"
        confidence -= 0.4
    elif "table of contents" in stripped[:800].lower() or re.search(r"\.{8,}\s*\d+", stripped):
        page_type = "toc"
    elif table_count > 0 or _looks_like_markdown_table(stripped):
        page_type = "table"
    elif re.search(r"^\s*\d+(?:\.\d+)*[.)]\s+", stripped, flags=re.MULTILINE):
        page_type = "section_body"
    else:
        page_type = "body"

    return PageInspection(
        page_number=page_number,
        page_type=page_type,
        confidence=max(0.0, min(1.0, confidence)),
        text_chars=len(stripped),
        word_count=len(re.findall(r"\S+", stripped)),
        image_count=image_count,
        table_count=table_count,
        has_text_layer=bool(stripped),
        garbled_ratio=ratio,
        warnings=warnings,
    )


def should_use_ocr(inspection: PageInspection, mode: str, min_garbled_ratio: float) -> bool:
    if mode == "force":
        return True
    if mode != "fallback":
        return False
    if inspection.garbled_ratio >= min_garbled_ratio:
        return True
    return inspection.page_type in {"empty_or_scanned", "image_or_scanned"}


def _looks_like_markdown_table(text: str) -> bool:
    return bool(re.search(r"(?m)^\|.*\|\s*$", text))
