from __future__ import annotations

import argparse
from pathlib import Path

from agentic_parser.batch import run_batch
from agentic_parser.exporters import write_json
from agentic_parser.pipeline import run_parse_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agentic-parser",
        description="Memory-enhanced document parsing pipeline.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    parse_cmd = subparsers.add_parser("parse", help="Parse one document.")
    parse_cmd.add_argument("input", type=Path)
    parse_cmd.add_argument("--memory", type=Path, default=Path("memory/rules"))
    parse_cmd.add_argument("--out", type=Path, default=Path("outputs/latest"))
    parse_cmd.add_argument("--doc-family", type=str, default=None)
    parse_cmd.add_argument("--backend", type=str, default=None)
    parse_cmd.add_argument("--revision-agent", choices=["none", "heuristic"], default="none")

    batch_cmd = subparsers.add_parser("parse-batch", help="Parse a directory.")
    batch_cmd.add_argument("input_dir", type=Path)
    batch_cmd.add_argument("--memory", type=Path, default=Path("memory/rules"))
    batch_cmd.add_argument("--out", type=Path, default=Path("outputs/batch"))
    batch_cmd.add_argument("--doc-family", type=str, default=None)
    batch_cmd.add_argument("--backend", type=str, default=None)
    batch_cmd.add_argument("--revision-agent", choices=["none", "heuristic"], default="none")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "parse":
        result = run_parse_pipeline(
            input_path=args.input,
            memory_dir=args.memory,
            doc_family=args.doc_family,
            backend_name=args.backend,
            revision_agent=args.revision_agent,
        )
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "parsed.md").write_text(result.markdown, encoding="utf-8")
        write_json(args.out / "parsed.ir.json", result.document.to_dict())
        write_json(args.out / "report.json", result.report())

        print(f"Markdown={args.out / 'parsed.md'}")
        print(f"IR={args.out / 'parsed.ir.json'}")
        print(f"Report={args.out / 'report.json'}")
        print(f"Applied rules={result.applied_rules}")
        print(f"Issues before={len(result.issues_before)}")
        print(f"Issues after={len(result.issues_after)}")
        print(f"Quality score={result.quality_score.total}")
        return 0

    if args.command == "parse-batch":
        results = run_batch(
            input_dir=args.input_dir,
            output_dir=args.out,
            memory_dir=args.memory,
            doc_family=args.doc_family,
            backend_name=args.backend,
            revision_agent=args.revision_agent,
        )
        ok = sum(1 for item in results if item.status == "ok")
        print(f"Batch summary={args.out / 'batch_summary.json'}")
        print(f"Parsed={ok}/{len(results)}")
        return 0 if ok == len(results) else 1

    parser.error(f"Unknown command: {args.command}")
    return 2
