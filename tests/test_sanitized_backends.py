from __future__ import annotations

import json
import unittest
from pathlib import Path

from agentic_parser.batch import run_batch
from agentic_parser.pipeline import run_parse_pipeline
from scripts.generate_sanitized_examples import main as generate_examples


class SanitizedBackendsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        root = Path(__file__).resolve().parents[1]
        required = [
            root / "datasets" / "sanitized" / "sample_contract.md",
            root / "datasets" / "sanitized" / "sample_spec.pdf",
            root / "datasets" / "sanitized" / "sample_notes.docx",
            root / "datasets" / "sanitized" / "manifest.json",
        ]
        if not all(path.exists() for path in required):
            generate_examples()

    def test_pdf_backend_emits_page_report_and_quality(self) -> None:
        root = Path(__file__).resolve().parents[1]
        result = run_parse_pipeline(
            input_path=root / "datasets" / "sanitized" / "sample_spec.pdf",
            memory_dir=root / "memory" / "rules",
            doc_family="contract",
        )

        self.assertEqual(result.document.parser_backend, "pdf-pymupdf")
        self.assertGreater(result.quality_score.total, 0)
        self.assertIn("backend_report", result.report())
        self.assertIn("Sanitized Product Specification", result.markdown)

    def test_docx_backend_preserves_table_and_drops_strike_for_contract(self) -> None:
        root = Path(__file__).resolve().parents[1]
        result = run_parse_pipeline(
            input_path=root / "datasets" / "sanitized" / "sample_notes.docx",
            memory_dir=root / "memory" / "rules",
            doc_family="contract",
        )

        self.assertEqual(result.document.parser_backend, "docx-ooxml")
        self.assertIn("Sanitized Meeting Notes", result.markdown)
        self.assertIn("| Item | Status |", result.markdown)
        self.assertNotIn("six months", result.markdown)
        self.assertGreaterEqual(result.applied_rules, 1)

    def test_batch_summary_is_written(self) -> None:
        root = Path(__file__).resolve().parents[1]
        out = root / "outputs" / "test_sanitized_batch"
        results = run_batch(
            input_dir=root / "datasets" / "sanitized",
            output_dir=out,
            memory_dir=root / "memory" / "rules",
            doc_family="contract",
        )
        self.assertGreaterEqual(len(results), 3)
        self.assertTrue((out / "batch_summary.json").exists())
        summary = json.loads((out / "batch_summary.json").read_text(encoding="utf-8"))
        self.assertTrue(all(item["status"] == "ok" for item in summary))


if __name__ == "__main__":
    unittest.main()
