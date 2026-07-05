from __future__ import annotations

import unittest
from pathlib import Path

from agentic_parser.pipeline import run_parse_pipeline


class BlockRulesTest(unittest.TestCase):
    def test_header_footer_watermark_and_comment_are_dropped(self) -> None:
        root = Path(__file__).resolve().parents[1]
        result = run_parse_pipeline(
            input_path=root / "datasets" / "synthetic" / "zh_rules_demo.md",
            memory_dir=root / "memory" / "rules",
        )

        self.assertEqual(result.applied_rules, 6)
        self.assertIn("Sample Revision Document", result.markdown)
        self.assertIn("ten days", result.markdown)
        self.assertIn("twelve months", result.markdown)
        self.assertNotIn("Example template header", result.markdown)
        self.assertNotIn("Page 1 of 1", result.markdown)
        self.assertNotIn("Internal draft marker", result.markdown)
        self.assertNotIn("Reviewer note", result.markdown)
        self.assertNotIn("five days", result.markdown)
        self.assertNotIn("six months", result.markdown)
        self.assertEqual(len(result.issues_before), 6)
        self.assertEqual(len(result.issues_after), 0)


if __name__ == "__main__":
    unittest.main()
