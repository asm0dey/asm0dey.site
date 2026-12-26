"""Checks on the built files in _site/. Run with: mise run test"""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
VOID = {"img", "input", "link", "meta", "br", "hr", "source"}
FEATURED = ["ankim", "inkline", "calit", "pocket-time-buddy"]


class Page(HTMLParser):
    """Every element as (tag, attributes, text inside it)."""

    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.elements, self.open, self.words = path, [], [], []
        self.feed(path.read_text())
        self.text = " ".join(" ".join(self.words).split())

    def handle_starttag(self, tag, attrs):
        element = [tag, dict(attrs), ""]
        self.elements.append(element)
        if tag not in VOID:
            self.open.append(element)

    def handle_startendtag(self, tag, attrs):
        self.elements.append([tag, dict(attrs), ""])

    def handle_endtag(self, tag):
        while self.open and self.open.pop()[0] != tag:
            pass

    def handle_data(self, data):
        for element in self.open:
            element[2] += data
        if not any(e[0] in ("script", "style", "title") for e in self.open):
            self.words.append(data)

    def all(self, tag, **attrs):
        return [e for e in self.elements if e[0] == tag
                and all(e[1].get(k.rstrip("_").replace("_", "-")) == v for k, v in attrs.items())]


def pages():
    return [Page(p) for p in sorted(SITE.rglob("*.html"))]


def page(address):
    return Page(SITE / address.strip("/") / "index.html")


def clean(text):
    return " ".join(text.split())


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert (SITE / "index.html").exists(), "_site is missing: run mise run build"

    def test_home_order(self):
        home = page("/")
        self.assertEqual(clean(home.all("h1")[0][2]), "Pasha Finkelshteyn")
        main = home.text[home.text.index("Pasha Finkelshteyn"):]
        found = [main.index(t) for t in
                 ("Pasha Finkelshteyn", "Get in touch", "My talks", "Talk to me", "My projects")]
        self.assertEqual(found, sorted(found))

    def test_home_cards(self):
        home = page("/")
        cards = [e[1]["href"] for e in home.all("a") if re.fullmatch(r"/projects/.+/", e[1]["href"])]
        self.assertEqual(cards, [f"/projects/{s}/" for s in FEATURED])
        count = len(list((ROOT / "_projects").glob("*.md")))
        links = [clean(e[2]) for e in home.all("a", href="/projects/")]
        self.assertIn(f"All {count} projects", links)

    def test_menu_everywhere(self):
        for p in pages():
            with self.subTest(page=p.path):
                menu = p.all("nav", aria_label="Main")
                self.assertEqual(len(menu), 1)
                self.assertEqual(clean(menu[0][2]).replace("Talk to me", "Talk-to-me").split(),
                                 ["Home", "Projects", "Talks", "Talk-to-me"])
                self.assertEqual(len([e for e in p.elements if "aria-current" in e[1]]), 1)

    def test_nothing_loaded_from_elsewhere(self):
        for p in pages():
            loaded = [e[1].get(a) for e in p.elements for a in ("src", "poster")]
            loaded += [e[1].get("href") for e in p.all("link") if e[1].get("rel") != "canonical"]
            for url in filter(None, loaded):
                self.assertNotRegex(url, r"^(https?:)?//", p.path)
        for css in SITE.rglob("*.css"):
            for url in re.findall(r"url\(['\"]?([^)'\"]+)", css.read_text()):
                self.assertNotRegex(url, r"^(https?:)?//", css)
                self.assertTrue((css.parent / url).exists(), f"{css}: {url}")

    def test_internal_links_exist(self):
        missing = set()
        for p in pages():
            for e in p.elements:
                for a in ("href", "src", "poster"):
                    url = urlsplit(e[1].get(a) or "")
                    if url.scheme or url.netloc or not url.path:
                        continue
                    base = SITE if url.path.startswith("/") else p.path.parent
                    target = base / url.path.lstrip("/")
                    if not (target / "index.html").exists() and not target.is_file():
                        missing.add(url.path)
        self.assertEqual(missing, set())

    def test_not_published(self):
        for name in ("docs", "tests", "README.md", "mise.toml", "config.json", "renovate.json"):
            self.assertFalse((SITE / name).exists(), name)
        for name in ("CNAME", "image.jpg"):
            self.assertTrue((SITE / name).exists(), name)


if __name__ == "__main__":
    unittest.main()
