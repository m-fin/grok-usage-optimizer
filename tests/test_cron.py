import unittest

from grok_usage_optimizer.cron import CronError, estimate_runs_per_week, parse_cron


class CronParserTests(unittest.TestCase):
    def test_hourly_runs_168_times_a_week(self):
        self.assertEqual(estimate_runs_per_week("0 * * * *"), 168)

    def test_every_fifteen_minutes_runs_672_times_a_week(self):
        self.assertEqual(estimate_runs_per_week("*/15 * * * *"), 672)

    def test_weekday_morning_runs_five_times_a_week(self):
        self.assertEqual(estimate_runs_per_week("0 8 * * 1-5"), 5)

    def test_daily_nine_am_runs_seven_times_a_week(self):
        self.assertEqual(estimate_runs_per_week("0 9 * * *"), 7)

    def test_sunday_as_zero_or_seven(self):
        self.assertEqual(estimate_runs_per_week("0 10 * * 0"), 1)
        self.assertEqual(estimate_runs_per_week("0 10 * * 7"), 1)

    def test_named_weekdays(self):
        self.assertEqual(estimate_runs_per_week("30 9 * * MON-FRI"), 5)

    def test_rejects_too_few_fields(self):
        with self.assertRaises(CronError):
            parse_cron("0 8 * *")

    def test_rejects_out_of_range_hour(self):
        with self.assertRaises(CronError):
            parse_cron("0 24 * * *")

    def test_dom_and_dow_use_or_when_both_restricted(self):
        # 1st of month OR Monday: at least the Mondays in a week, plus the 1st
        # if that week contains the 1st. Over a generic week, Mondays always fire.
        runs = estimate_runs_per_week("0 0 1 * 1")
        self.assertGreaterEqual(runs, 1)
        self.assertLessEqual(runs, 2)


if __name__ == "__main__":
    unittest.main()
