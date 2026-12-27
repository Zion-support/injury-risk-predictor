"""Offline publication contract for the English reference page."""
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = []
        self.lang = None
        self.forms = 0
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "a":
            self.links.append(attrs)
        if tag in {"form", "input"}:
            self.forms += 1

class ReferencePageTests(unittest.TestCase):
    def test_english_discovery_and_documented_scope(self):
        source = (ROOT / "index.html").read_text(encoding="utf-8")
        page = Page(source)
        self.assertEqual(page.lang, "en")
        discovery = [a for a in page.links if "/discovery/" in a.get("href", "")]
        self.assertEqual(len(discovery), 2)
        self.assertTrue(all(a["href"] == "https://ziontechgroup.com/en/discovery/"
                            and a["hreflang"] == "en" for a in discovery))
        self.assertEqual(page.forms, 0)
        self.assertIn("not an injury-risk prediction model or clinical tool", source)
        self.assertIn("Do not enter health, personal or confidential data", source)
        self.assertNotIn("2-minute", source)

    def test_docs_do_not_claim_clinical_functionality_or_delivery(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        interlinks = (ROOT / "ZION_APP_NETWORK.md").read_text(encoding="utf-8")
        self.assertIn("does not monitor athletes, predict injury or recommend training or recovery", readme)
        self.assertIn("Do not enter health, personal or confidential data", readme)
        for text in (readme, interlinks):
            self.assertNotIn("https://ziontechgroup.com/discovery/", text)
            self.assertIn("https://ziontechgroup.com/en/discovery/", text)
            self.assertIn("delivery is not guaranteed", text)
        self.assertIn("INTERLINKS-batch98-sports-venue.md", interlinks)
        self.assertNotIn("SPOTLIGHT-2026-10-06-BATCH98.md", interlinks)
        self.assertNotIn("full mesh", interlinks)

if __name__ == "__main__":
    unittest.main()
