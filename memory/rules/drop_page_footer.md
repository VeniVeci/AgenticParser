+++
id = "drop_page_footer"
priority = 90
action = "drop_block"
reason = "Drop repeated page footers from final Markdown."

[scope]
doc_family = "*"

[trigger]
block_type = "footer"
+++

Footer blocks usually contain repeated page information and are excluded from
final Markdown by default.
