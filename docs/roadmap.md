# Roadmap

## Phase 1

- Plain Markdown backend.
- Unified IR.
- Rule memory loader.
- Cleanup rules for strikethrough, headers, footers, watermarks, and comments.
- Pre-rule and post-rule quality checks.
- CLI and unit tests.

## Phase 2

- PDF backend.
- Page inspection metadata.
- OCR fallback hooks.
- Backend-specific details kept out of the rule layer.

## Phase 3

- DOCX backend.
- Table and list preservation.
- Revision evidence extraction.

## Phase 4

- Rule validation command.
- Positive and negative examples for rules.
- Rule-to-fixture regression mapping.
- Conflict checks for overlapping rules.

## Phase 5

- Additional backends.
- Backend routing by document family and confidence.
- Specialized critics for tables, reading order, headers, and footers.
