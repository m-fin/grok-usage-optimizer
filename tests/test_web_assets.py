import unittest
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"


class WebAssetTests(unittest.TestCase):
    def test_static_page_has_the_main_tools(self):
        html = (WEB / "index.html").read_text(encoding="utf-8")
        self.assertIn("Track usage", html)
        self.assertIn("Optimize routines", html)
        self.assertIn("Find more usage", html)
        self.assertIn("Grok Build", html)
        self.assertTrue((WEB / "app.js").exists())
        self.assertTrue((WEB / "styles.css").exists())
        self.assertTrue((WEB / "guides.json").exists())

    def test_web_guides_point_to_official_docs(self):
        text = (WEB / "guides.json").read_text(encoding="utf-8")
        self.assertIn("https://docs.grok.com/llms.txt", text)
        self.assertIn("https://grok.com", text)


if __name__ == "__main__":
    unittest.main()
