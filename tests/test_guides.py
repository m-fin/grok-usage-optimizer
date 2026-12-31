import unittest

from grok_usage_optimizer.guides import find_more_usage, grok_build_tips, load_guides


class GuideTests(unittest.TestCase):
    def test_guides_load_and_link_official_sources(self):
        guides = load_guides()
        blob = str(guides).lower()
        self.assertIn("https://docs.grok.com", blob)
        self.assertIn("https://grok.com", blob)

    def test_find_more_usage_covers_official_paths(self):
        text = find_more_usage().lower()
        self.assertIn("referral", text)
        self.assertIn("prepaid", text)
        self.assertIn("grok.com/pricing", text)
        self.assertNotIn("multi-account", text)
        self.assertNotIn("fake referral", text)

    def test_find_more_usage_does_not_invent_promo_codes(self):
        text = find_more_usage()
        self.assertNotRegex(text, r"\b[A-Z0-9]{6,}-[A-Z0-9]{4,}\b")
        self.assertIn("check", text.lower())

    def test_build_tips_cover_scope_reuse_and_relaunch(self):
        text = grok_build_tips().lower()
        self.assertIn("scope", text)
        self.assertIn("reuse", text)
        self.assertIn("relaunch", text)


if __name__ == "__main__":
    unittest.main()
