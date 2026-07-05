from __future__ import annotations

from agentic_parser.ir import DocumentIR, PolicyTrace
from agentic_parser.policies.memory import MemoryBank


def apply_memory_rules(document: DocumentIR, memory: MemoryBank) -> int:
    applied = 0

    for _, block, span in document.iter_spans():
        if block.dropped:
            continue

        for rule in memory.matching_rules(document, block, span):
            if rule.action == "drop_span":
                if not span.dropped:
                    span.dropped = True
                    applied += 1
                span.traces.append(
                    PolicyTrace(
                        rule_id=rule.id,
                        action=rule.action,
                        reason=rule.reason,
                    )
                )
                break
            if rule.action == "drop_block":
                if not block.dropped:
                    block.dropped = True
                    applied += 1
                trace = PolicyTrace(
                    rule_id=rule.id,
                    action=rule.action,
                    reason=rule.reason,
                )
                block.traces.append(trace)
                for block_span in block.spans:
                    if not block_span.dropped:
                        block_span.dropped = True
                    block_span.traces.append(trace)
                break

    document.metadata["policy_rules_applied"] = applied
    return applied
