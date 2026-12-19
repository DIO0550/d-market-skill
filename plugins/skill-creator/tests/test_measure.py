"""Run with python3 -m unittest discover -s plugins/skill-creator/tests."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

METER = Path(__file__).resolve().parents[1] / "skills/refactor-skill/scripts/measure.py"


class MeasureTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.entry = self.root / "SKILL.md"
        self.entry.write_text("必須\n重複\n", encoding="utf-8")

    def run_meter(self, *args):
        return subprocess.run(
            [sys.executable, str(METER), str(self.root), *args],
            capture_output=True, text=True,
        )

    def test_counts_unicode_characters_and_untracked_markdown(self):
        (self.root / "例.MD").write_text("例\n", encoding="utf-8")
        (self.root / "image.png").write_bytes(b"\xff")
        result = self.run_meter()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "SKILL.md=6 total=8 nonspace=5")

    def test_moving_text_to_new_reference_is_not_a_reduction(self):
        self.entry.write_text("必須\n", encoding="utf-8")
        refs = self.root / "references"
        refs.mkdir()
        (refs / "detail.markdown").write_text("重複\n", encoding="utf-8")
        self.assertEqual(self.run_meter("--before", "6", "4").returncode, 1)

    def test_whitespace_only_is_not_a_reduction(self):
        self.entry.write_text("必須重複", encoding="utf-8")
        self.assertEqual(self.run_meter("--before", "6", "4").returncode, 1)

    def test_both_counts_must_drop(self):
        self.entry.write_text("必須    \n", encoding="utf-8")
        self.assertEqual(self.run_meter("--before", "6", "4").returncode, 1)
        self.entry.write_text("必須\n", encoding="utf-8")
        result = self.run_meter("--before", "6", "4")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("removed=3 nonspace_removed=2", result.stdout)

    def test_missing_entry_is_a_measurement_error(self):
        self.entry.unlink()
        self.assertEqual(self.run_meter("--before", "6", "4").returncode, 2)
