+++
id = "drop_page_header"
priority = 90
action = "drop_block"
reason = "Drop repeated page headers from final Markdown."

[scope]
doc_family = "*"

[trigger]
block_type = "header"
+++

Header blocks usually contain repeated layout text and are excluded from final
Markdown by default.
