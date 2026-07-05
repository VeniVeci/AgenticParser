# MVP Design

## Goal

Build a small parsing loop that:

- parses source documents into a unified IR,
- records style and block evidence,
- applies scoped rule memory,
- exports Markdown, IR JSON, and reports,
- uses synthetic fixtures for regression tests.

## Pipeline

```text
input document
  -> parser backend
  -> unified IR
  -> pre-rule inspection
  -> rule engine
  -> post-rule inspection
  -> Markdown / JSON / report exporters
```

## IR

- `DocumentIR`: document identity, family, template cluster, backend, pages.
- `PageIR`: page number, blocks, metadata.
- `BlockIR`: block type, reading order, spans, drop marker, traces.
- `SpanIR`: text, style evidence, drop marker, traces.
- `PolicyTrace`: rule id, action, and reason.

## Rule Format

Rules are Markdown files with TOML frontmatter:

```toml
id = "drop_struck_text"
priority = 100
action = "drop_span"
reason = "Drop obsolete revision text."

[scope]
doc_family = "contract"

[trigger]
style = "strike"
```

The frontmatter is executable configuration. The body is human-readable rule
documentation.

## Supported Actions

- `drop_span`: remove a matched span from exported Markdown.
- `drop_block`: remove a matched block from exported Markdown.

## Backend Principle

Backends should produce IR. Policy decisions should remain in the rule layer.
