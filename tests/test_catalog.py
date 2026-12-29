"""The Claude Code catalog, the generated files and the page (offline)."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_grok_catalog import validate  # noqa: E402

OWNER = "https://github.com/percyhendrux123-prog/"
DATA = json.loads((ROOT / "data/plugins.json").read_text(encoding="utf-8"))
CATALOG = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
GENERATED = ("README.md", "docs/index.html", ".claude-plugin/marketplace.json")
NUMBERS = {11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen"}


class Loads(HTMLParser):
    """Every URL a browser fetches without a click."""

    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and a.get("rel") != "canonical":
            self.urls.append(a.get("href"))
        for name in ("src", "srcset", "poster", "data"):
            if a.get(name) and tag != "meta":
                self.urls.append(a[name])


class ClaudeCatalog(unittest.TestCase):
    def test_generated_files_match_their_source(self):
        with tempfile.TemporaryDirectory() as d:
            copy = Path(d)
            for part in ("scripts", "data", ".claude-plugin", "docs"):
                shutil.copytree(ROOT / part, copy / part)
            subprocess.run([sys.executable, str(copy / "scripts/build.py")], check=True, capture_output=True,
                           timeout=60)
            for name in GENERATED:
                with self.subTest(file=name):
                    self.assertEqual((copy / name).read_text(encoding="utf-8"),
                                     (ROOT / name).read_text(encoding="utf-8"),
                                     "edit data/ or scripts/, then run python3 scripts/build.py")

    def test_every_entry_is_grouped_once_and_points_into_our_repos(self):
        names = [p["name"] for p in CATALOG["plugins"]]
        grouped = [n for g in DATA["groups"] for n in g["plugins"]]
        self.assertEqual(sorted(names), sorted(set(names)))
        self.assertEqual(sorted(names), sorted(grouped))
        for p in CATALOG["plugins"]:
            with self.subTest(plugin=p["name"]):
                s = p["source"]
                self.assertEqual(set(s), {"source", "url", "path", "ref"})
                self.assertRegex(s["url"], "^" + re.escape(OWNER) + r"[a-z0-9-]+\.git$")
                self.assertEqual(s["url"][:-4], p["homepage"])
                self.assertRegex(s["path"], r"^[a-z0-9-]+(/[a-z0-9-]+)+$")
                self.assertEqual(s["ref"], "main")
                self.assertTrue(p["description"])

    def test_plugin_counts_in_words_are_right(self):
        originals = sum(p.get("original", True) for p in DATA["plugins"].values())
        total, word = len(DATA["plugins"]), NUMBERS[len(DATA["plugins"])]
        readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        self.assertIn(f"{word} plugins for claude code", readme)
        self.assertIn(f"{NUMBERS[originals]} that each have a hermes agent original", readme)
        self.assertIn(f"{NUMBERS[originals]} plugins that each have", CATALOG["metadata"]["description"])
        self.assertIn(f"{total} plugins", (ROOT / "scripts/render_og.js").read_text(encoding="utf-8"))

    def test_no_promise_is_wider_than_the_plugin_keeps(self):
        for name in ("README.md", "docs/index.html", "data/plugins.json", ".claude-plugin/marketplace.json", ".grok-plugin/marketplace.json"):
            text = (ROOT / name).read_text(encoding="utf-8")
            text = text.replace("macro targets (five health questions first)", "")  # true: that is where they are asked
            for wide in ("cannot send outside", "tools that send", "lines that send", "read protected data", "health questions first", "health questions asked first"):
                self.assertNotIn(wide, text, name)

    def test_page_loads_nothing_from_elsewhere(self):
        page = Loads()
        page.feed((ROOT / "docs/index.html").read_text(encoding="utf-8"))
        self.assertTrue(page.urls)
        for url in page.urls:
            with self.subTest(url=url):
                self.assertNotRegex(url, r"^([a-z]+:)?//")
                self.assertTrue((ROOT / "docs" / url).is_file())
        css = (ROOT / "docs/assets/site.css").read_text(encoding="utf-8")
        self.assertNotRegex(css, r"""url\(\s*['"]?(https?:)?//|@import""")
        for script in (ROOT / "docs/assets").glob("*.js"):
            with self.subTest(script=script.name):
                self.assertNotRegex(script.read_text(encoding="utf-8"),
                                    r"\bfetch\(|XMLHttpRequest|sendBeacon|WebSocket|\bimport\(")

    def test_readme_links_to_files_here_exist(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\((?!https?://|#)([^)]+)\)", readme)
        self.assertIn("GROK-WAVE-1.md", links)
        for link in links:
            self.assertTrue((ROOT / link).is_file(), link)

    def test_published_grok_pins_pass_the_strict_check(self):
        validate(json.loads((ROOT / ".grok-plugin/marketplace.json").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
