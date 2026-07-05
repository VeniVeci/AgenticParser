from __future__ import annotations

import json
import unittest
from pathlib import Path

from agentic_parser.pipeline import run_parse_pipeline


class SanitizedExamplesTest(unittest.TestCase):
    def test_manifest_contains_examples(self) -> None:
        root = Path(__file__).resolve().parents[1]
        manifest_path = root / "datasets" / "sanitized" / "manifest.json"
        self.assertTrue(manifest_path.exists())

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        formats = {item["format"] for item in manifest["examples"]}
        self.assertGreaterEqual({"md", "docx", "pdf"}, formats)

        for item in manifest["examples"]:
            self.assertTrue((root / item["path"]).exists(), item["path"])

    def test_sanitized_markdown_example_is_parsed(self) -> None:
        root = Path(__file__).resolve().parents[1]
        result = run_parse_pipeline(
            input_path=root / "datasets" / "sanitized" / "sample_contract.md",
            memory_dir=root / "memory" / "rules",
            doc_family="contract",
        )

        self.assertGreaterEqual(result.applied_rules, 1)
        self.assertIn("ten business days", result.markdown)
        self.assertNotIn("five business days", result.markdown)


if __name__ == "__main__":
    unittest.main()
