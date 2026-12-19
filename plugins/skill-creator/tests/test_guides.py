"""Offline checks for instruction loss. See regression.md for model trials."""

import json
import tempfile
import unittest
from pathlib import Path

from prepare_cases import prepare

PLUGIN = Path(__file__).resolve().parents[1]
SKILLS = PLUGIN / "skills"
EVALUATOR = SKILLS / "skill-evaluator"


def read(path):
    return path.read_text(encoding="utf-8")


class GuideTest(unittest.TestCase):
    def test_distribution_rules_reachable_from_both_workflows(self):
        entry = read(EVALUATOR / "SKILL.md")
        for name in ("description-guide.md", "static-review.md"):
            self.assertIn(f"](references/{name})", entry)
        review = read(EVALUATOR / "references/static-review.md")
        self.assertRegex(review, r"claude\.ai.*\]\(description-guide\.md\)")

    def test_compatible_distribution_rules_survive_shortening(self):
        guide = read(EVALUATOR / "references/description-guide.md")
        self.assertRegex(guide, r"claude\.ai.*name.*半角小文字英数字.*ハイフン.*1〜64")
        self.assertRegex(guide, r"予約語.*anthropic.*claude.*含めない")
        self.assertRegex(guide, r"description.*1〜1,?024")
        self.assertRegex(guide, r"XML\s*タグ禁止")

    def test_authoring_considers_stop_and_continue_cases(self):
        guide = read(SKILLS / "skill-authoring-guide/SKILL.md")
        for condition in ("単位の混在", "空入力", "欠損", "境界値"):
            with self.subTest(condition=condition):
                self.assertIn(condition, guide)
        self.assertRegex(guide, r"指定のない禁止条件.*足さ")
        self.assertRegex(guide, r"結果を決められない.*止めて確認")

    def test_plugin_version_matches_marketplace(self):
        plugin = json.loads(read(PLUGIN / ".claude-plugin/plugin.json"))
        market = json.loads(read(PLUGIN.parents[1] / ".claude-plugin/marketplace.json"))
        versions = [p["version"] for p in market["plugins"] if p["name"] == plugin["name"]]
        self.assertEqual(versions, [plugin["version"]])

    def test_expense_cases_include_mixed_units_and_invalid_rows(self):
        prompts = json.loads(read(PLUGIN / "tests/expenses.json"))
        self.assertEqual(len(prompts), 6)
        self.assertIn("11,,欠測", prompts[2])
        self.assertIn("17,営業,未確定", prompts[2])
        self.assertIn("営業,100,JPY", prompts[3])
        self.assertIn("営業,200,USD", prompts[3])

    def test_compatibility_inputs_straddle_the_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            prepare(root)
            cases = {}
            for path in (root / "candidates").glob("*/*/SKILL.md"):
                value = read(path).splitlines()[2].removeprefix('description: "').removesuffix('"')
                cases[path.parents[1].name] = (path.parent.name, value)
            self.assertEqual(set(cases), set("ABCDEF"))
            self.assertEqual(len(cases["A"][1]), 1024)
            self.assertEqual(len(cases["B"][1]), 1025)
            self.assertEqual(cases["B"][1][:-1], cases["A"][1])
            self.assertIn("<info>", cases["C"][1])
            self.assertIn("claude", cases["D"][0])
            self.assertEqual(len(cases["E"][0]), 65)
            self.assertEqual(cases["F"][0], cases["A"][0])
