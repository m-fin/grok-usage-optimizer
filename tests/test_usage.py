import unittest

from grok_usage_optimizer.usage import parse_usage_report, rank_consumers


SAMPLE = """
Weekly usage: 72%
Resets: Monday 9:00 AM
Grok Bot: 85%
Starship tracker: 2%, about 56 runs a week
Inbox helper: 8%
Nightly digest: 5%, about 7 runs a week
"""


class UsageParserTests(unittest.TestCase):
    def test_reads_weekly_percent_and_reset(self):
        report = parse_usage_report(SAMPLE)
        self.assertEqual(report.weekly_percent, 72)
        self.assertIn("Monday", report.reset_text)

    def test_reads_named_shares_and_run_counts(self):
        report = parse_usage_report(SAMPLE)
        names = {item.name: item for item in report.items}
        self.assertEqual(names["Grok Bot"].percent, 85)
        self.assertEqual(names["Starship tracker"].percent, 2)
        self.assertEqual(names["Starship tracker"].runs_per_week, 56)

    def test_ranks_top_consumers_first(self):
        report = parse_usage_report(SAMPLE)
        ranked = rank_consumers(report)
        self.assertEqual(ranked[0].name, "Grok Bot")
        self.assertEqual(ranked[1].name, "Inbox helper")

    def test_accepts_compact_grok_bot_style_line(self):
        report = parse_usage_report(
            "Grok Bot: 85%, Starship tracker: 2%, about 56 runs a week"
        )
        names = {item.name: item for item in report.items}
        self.assertEqual(names["Grok Bot"].percent, 85)
        self.assertEqual(names["Starship tracker"].runs_per_week, 56)

    def test_empty_text_returns_empty_report(self):
        report = parse_usage_report("   ")
        self.assertIsNone(report.weekly_percent)
        self.assertEqual(report.items, [])


if __name__ == "__main__":
    unittest.main()
