from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agentic_parser.pipeline import run_parse_pipeline


class StrikeMemoryTest(unittest.TestCase):
    def test_contract_struck_text_is_dropped(self) -> None:
        root = Path(__file__).resolve().parents[1]
        result = run_parse_pipeline(
            input_path=root / "datasets" / "synthetic" / "revised_contract.md",
            memory_dir=root / "memory" / "rules",
        )

        self.assertEqual(result.applied_rules, 2)
        self.assertIn("ten days", result.markdown)
        self.assertIn("twelve months", result.markdown)
        self.assertNotIn("five days", result.markdown)
        self.assertNotIn("six months", result.markdown)
        self.assertNotIn("  ", result.markdown)
        self.assertEqual(len(result.issues_before), 2)
        self.assertEqual(len(result.issues_after), 0)

    def test_non_contract_struck_text_is_retained(self) -> None:
        root = Path(__file__).resolve().parents[1]
        result = run_parse_pipeline(
            input_path=root / "datasets" / "synthetic" / "review_record.md",
            memory_dir=root / "memory" / "rules",
        )

        self.assertEqual(result.applied_rules, 0)
        self.assertIn("old table trace", result.markdown)
        self.assertEqual(len(result.issues_before), 1)
        self.assertEqual(len(result.issues_after), 1)

    def test_doc_family_override_applies_rule(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            doc = tmp_path / "sample.md"
            doc.write_text("keep ~~drop me~~ keep\n", encoding="utf-8")

            root = Path(__file__).resolve().parents[1]
            result = run_parse_pipeline(
                input_path=doc,
                memory_dir=root / "memory" / "rules",
                doc_family="contract",
            )

            self.assertEqual(result.applied_rules, 1)
            self.assertNotIn("drop me", result.markdown)


if __name__ == "__main__":
    unittest.main()
