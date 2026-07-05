# Data Safety

Use synthetic or sanitized documents for examples, tests, and public fixtures.

Development guidance:

1. Keep examples generic.
2. Store generated outputs outside source control unless they are explicit fixtures.
3. Treat parsed IR, Markdown, and reports with the same sensitivity as their source documents.
4. Keep environment-specific paths and service settings out of committed files.
