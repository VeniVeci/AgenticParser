+++
id = "drop_watermark"
priority = 80
action = "drop_block"
reason = "Drop watermark blocks from final Markdown."

[scope]
doc_family = "*"

[trigger]
block_type = "watermark"
+++

Watermark blocks are layout/status markers and are excluded from final Markdown
by default.
