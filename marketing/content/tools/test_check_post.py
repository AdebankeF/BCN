"""Run: python3 -m unittest marketing/content/tools/test_check_post.py"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_post  # noqa: E402

TESTS = HERE.parent / "tests"


class CheckPostTest(unittest.TestCase):
    def test_catches_all_ten_planted_breaches(self):
        results = check_post.check_batch((TESTS / "planted_batch.md").read_text())
        self.assertEqual(len(results), 10)
        missed = [title for title, problems in results.items() if not problems]
        self.assertEqual(missed, [], f"checker missed: {missed}")

    def test_clean_batch_passes(self):
        results = check_post.check_batch((TESTS / "clean_batch.md").read_text())
        self.assertEqual(len(results), 3)
        self.assertEqual({t: p for t, p in results.items() if p}, {})

    def test_link_and_source_required(self):
        problems = check_post.check_piece("Hello world")
        self.assertIn("no free next step link", problems)
        self.assertIn("missing 'Source:' line", problems)

    def test_goal_is_allowed_wording(self):
        text = ("Source: mission\nOur goal: 1 million Black professionals and skilled newcomers working "
                "in their chosen field by 2050. https://blackcatalystnetwork.ca")
        self.assertEqual(check_post.check_piece(text), [])

    def test_pre_screened_only_for_bcn_talent(self):
        bad = "Source: x\nPre-screened community referrals. https://blackcatalystnetwork.ca"
        self.assertTrue(check_post.check_piece(bad))

    def test_no_price_or_flat_fee(self):  # Banks, 2026-11-08: no fixed price yet
        link = " https://calendar.app.google/YTeGdb58SaM6V5qJ6"
        for bad in ["One flat fee on hire.", "A flat-fee placement.", "We charge 15% of first-year salary.",
                    "Fees start at 4k.", "Only 3,500 dollars per hire.", "CAD 2000 on hire.",
                    "Pricing starting at a low rate.", "One flat placement fee, agreed upfront."]:
            self.assertTrue(check_post.check_piece("Source: Template D\n" + bad + link), bad)
        ok = ("Source: Template D\nNothing upfront, and you only pay if you hire; "
              "pricing depends on the role." + link)
        self.assertEqual(check_post.check_piece(ok), [])


if __name__ == "__main__":
    unittest.main()
