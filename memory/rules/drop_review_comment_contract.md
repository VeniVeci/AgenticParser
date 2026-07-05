+++
id = "drop_review_comment_contract"
priority = 70
action = "drop_block"
reason = "Drop review comments from finalized document output."

[scope]
doc_family = "contract"

[trigger]
block_type = "comment"
+++

Comment blocks are treated as review annotations and excluded from final
Markdown for the `contract` document family.
