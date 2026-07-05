+++
id = "drop_strike_text_contract"
priority = 100
action = "drop_span"
reason = "Drop strikethrough text for finalized document output."

[scope]
doc_family = "contract"

[trigger]
style = "strike"
+++

When a document uses the `contract` family, strikethrough spans are treated as
obsolete revision text and are excluded from final Markdown.
