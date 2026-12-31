import unittest

from grok_usage_optimizer.routines import Routine, optimize_routines


class RoutineOptimizerTests(unittest.TestCase):
    def test_frequent_poll_suggests_event_trigger_and_slower_schedule(self):
        advice = optimize_routines(
            [Routine(name="Starship tracker", cron="*/15 * * * *", kind="poll")]
        )
        kinds = {item.kind for item in advice[0].suggestions}
        self.assertIn("event_trigger", kinds)
        self.assertIn("less_often", kinds)
        self.assertGreater(advice[0].runs_per_week, 100)
        for suggestion in advice[0].suggestions:
            self.assertTrue(suggestion.tradeoff)

    def test_overnight_hourly_suggests_waking_hours(self):
        advice = optimize_routines(
            [Routine(name="Inbox helper", cron="0 * * * *", kind="schedule")]
        )
        kinds = {item.kind for item in advice[0].suggestions}
        self.assertIn("waking_hours", kinds)

    def test_weekend_schedule_suggests_weekdays_only(self):
        advice = optimize_routines(
            [Routine(name="Daily digest", cron="0 8 * * *", kind="schedule")]
        )
        kinds = {item.kind for item in advice[0].suggestions}
        self.assertIn("weekdays_only", kinds)

    def test_duplicate_names_suggest_merge(self):
        advice = optimize_routines(
            [
                Routine(name="Price watch", cron="0 * * * *", kind="poll"),
                Routine(name="price watch", cron="0 */2 * * *", kind="poll"),
            ]
        )
        merged = [
            suggestion
            for item in advice
            for suggestion in item.suggestions
            if suggestion.kind == "merge_duplicates"
        ]
        self.assertTrue(merged)

    def test_already_weekday_morning_has_fewer_cuts(self):
        advice = optimize_routines(
            [Routine(name="Standup notes", cron="0 8 * * 1-5", kind="schedule")]
        )
        kinds = {item.kind for item in advice[0].suggestions}
        self.assertNotIn("weekdays_only", kinds)
        self.assertNotIn("waking_hours", kinds)


if __name__ == "__main__":
    unittest.main()
