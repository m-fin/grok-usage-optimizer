import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args, input_text=None):
    return subprocess.run(
        [sys.executable, "-m", "grok_usage_optimizer", *args],
        cwd=ROOT,
        input=input_text,
        text=True,
        capture_output=True,
        check=False,
    )


class CliTests(unittest.TestCase):
    def test_help_lists_main_commands(self):
        result = run_cli("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        for word in ("usage", "cron", "optimize", "find-more", "tips"):
            self.assertIn(word, result.stdout)

    def test_cron_command_prints_weekly_runs(self):
        result = run_cli("cron", "0 8 * * 1-5")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("5", result.stdout)

    def test_usage_command_highlights_top_consumer(self):
        sample = (
            "Weekly usage: 72%\n"
            "Resets: Monday 9:00 AM\n"
            "Grok Bot: 85%\n"
            "Starship tracker: 2%, about 56 runs a week\n"
        )
        result = run_cli("usage", input_text=sample)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Grok Bot", result.stdout)
        self.assertIn("72", result.stdout)

    def test_optimize_command_reads_json(self):
        payload = {
            "routines": [
                {
                    "name": "Starship tracker",
                    "cron": "*/15 * * * *",
                    "kind": "poll",
                }
            ]
        }
        result = run_cli("optimize", input_text=json.dumps(payload))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Starship tracker", result.stdout)
        self.assertIn("event", result.stdout.lower())

    def test_find_more_and_tips_print_official_links(self):
        more = run_cli("find-more")
        tips = run_cli("tips")
        self.assertEqual(more.returncode, 0, more.stderr)
        self.assertEqual(tips.returncode, 0, tips.stderr)
        self.assertIn("https://docs.grok.com", more.stdout)
        self.assertIn("https://docs.grok.com", tips.stdout)


if __name__ == "__main__":
    unittest.main()
