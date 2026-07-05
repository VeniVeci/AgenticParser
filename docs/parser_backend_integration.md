# Parser Backend Integration Notes

This document summarizes the generic parsing mechanisms integrated into
AgenticParser.

## Integrated Mechanisms

1. Backend selection by input type:
   - Markdown: `plain-markdown`
   - PDF: `pdf-pymupdf`
   - DOCX: `docx-ooxml`

2. Page inspection and classification:
   - text character count
   - word count
   - image count
   - table count
   - garbled text ratio
   - page type
   - confidence and warnings

3. OCR fallback hook:
   - `off`, `fallback`, and `force` semantics are represented in code.
   - No external OCR endpoint is configured or stored.
   - When OCR would be requested, the report records an event with
     `reason = "ocr_engine_not_configured"`.

4. Revision repair hook:
   - `--revision-agent none` is the default.
   - `--revision-agent heuristic` performs only local markup cleanup.

5. Expanded parse report:
   - backend report
   - page-level inspection records
   - OCR events
   - revision events
   - quality score

6. Quality scoring:
   - completeness
   - structure
   - content
   - tables
   - review risk
   - risk pages

7. Batch parsing:
   - `parse-batch` parses a directory of `.md`, `.txt`, `.pdf`, and `.docx`
     files.
   - It writes a machine-readable `batch_summary.json`.

8. Generated fixtures:
   - `scripts/generate_sanitized_examples.py` creates generic sample files
     under `datasets/sanitized/`.
