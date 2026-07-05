from __future__ import annotations

import json
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets" / "sanitized"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    md_path = OUT / "sample_contract.md"
    pdf_path = OUT / "sample_spec.pdf"
    docx_path = OUT / "sample_notes.docx"

    md_path.write_text(
        """+++
doc_family = "contract"
template_cluster = "sanitized-demo"
+++

# Sanitized Service Agreement

[Watermark] Internal draft

The service window is ten business days, replacing ~~five business days~~.

[Comment] Reviewer note that should not enter the final body.
""",
        encoding="utf-8",
    )
    write_pdf(pdf_path)
    write_docx(docx_path)
    manifest = {
        "description": "Synthetic, sanitized examples generated locally.",
        "examples": [
            {"format": "md", "path": str(md_path.relative_to(ROOT)).replace("\\", "/")},
            {"format": "pdf", "path": str(pdf_path.relative_to(ROOT)).replace("\\", "/")},
            {"format": "docx", "path": str(docx_path.relative_to(ROOT)).replace("\\", "/")},
        ],
    }
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(OUT)
    return 0


def write_pdf(path: Path) -> None:
    try:
        import fitz
    except ImportError:
        return
    doc = fitz.open()
    page = doc.new_page()
    lines = [
        "1. Sanitized Product Specification",
        "This synthetic PDF contains no real project data.",
        "The current requirement is active and ~~obsolete text~~ is marked as deleted.",
        "Table:",
        "Field | Value",
        "Mode | Demo",
    ]
    y = 72
    for line in lines:
        page.insert_text((72, y), line, fontsize=11)
        y += 18
    doc.save(path)
    doc.close()


def write_docx(path: Path) -> None:
    document_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p>
      <w:pPr><w:pStyle w:val="Heading1"/></w:pPr>
      <w:r><w:t>Sanitized Meeting Notes</w:t></w:r>
    </w:p>
    <w:p>
      <w:r><w:t>The accepted value is twelve months; </w:t></w:r>
      <w:r><w:rPr><w:strike/></w:rPr><w:t>six months</w:t></w:r>
      <w:r><w:t> is obsolete.</w:t></w:r>
    </w:p>
    <w:tbl>
      <w:tr><w:tc><w:p><w:r><w:t>Item</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Status</w:t></w:r></w:p></w:tc></w:tr>
      <w:tr><w:tc><w:p><w:r><w:t>Example</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Open</w:t></w:r></w:p></w:tc></w:tr>
    </w:tbl>
    <w:sectPr/>
  </w:body>
</w:document>
"""
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>
"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
"""
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("word/document.xml", escape_xml_passthrough(document_xml))


def escape_xml_passthrough(value: str) -> str:
    return value.replace("&amp;", "&")


if __name__ == "__main__":
    raise SystemExit(main())
