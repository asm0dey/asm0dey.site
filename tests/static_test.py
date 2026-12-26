"""Checks on the built files in _site/. Run with: mise run test"""
import os
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(os.environ.get("SRC", ROOT))
SITE = SRC / "_site"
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


def jpeg_size(path):
    data, at = path.read_bytes(), 2
    while data[at + 1] not in (0xC0, 0xC2):
        at += 2 + int.from_bytes(data[at + 2:at + 4])
    return int.from_bytes(data[at + 7:at + 9]), int.from_bytes(data[at + 5:at + 7])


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
        count = len(list((SRC / "_projects").glob("*.md")))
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

    def test_project_page(self):
        repos = dict(zip(FEATURED, ["ankim", "inkline", "calit", "pocket-time-buddy"]))
        names = dict(zip(FEATURED, ["Ankim", "Inkline", "Calit", "Pocket Time Buddy"]))
        buttons = {"ankim": "https://github.com/asm0dey/ankim/releases/latest",
                   "inkline": "https://github.com/asm0dey/inkline/releases/latest",
                   "calit": "https://asm0dey.github.io/calit/",
                   "pocket-time-buddy": "https://time.asm0dey.site"}
        for slug in FEATURED:
            with self.subTest(project=slug):
                p = page(f"/projects/{slug}/")
                self.assertEqual([clean(e[2]) for e in p.all("h1")], [names[slug]])
                self.assertEqual([e[1]["href"] for e in p.all("a", class_="btn")], [buttons[slug]])
                self.assertTrue(p.all("a", href=f"https://github.com/asm0dey/{repos[slug]}"))
                self.assertEqual(len(p.all("h2")), 3)

    def test_videos(self):
        self.assertEqual(page("/projects/ankim/").all("video"), [])
        for slug in FEATURED[1:]:
            with self.subTest(project=slug):
                [[_, video, _]] = page(f"/projects/{slug}/").all("video")
                self.assertIn("controls", video)
                self.assertNotIn("autoplay", video)
                self.assertEqual(video["preload"], "none")
                self.assertTrue(video["poster"] and video["aria-label"])

    def test_shared_links(self):
        seen = set()
        for p in pages():
            with self.subTest(page=p.path):
                meta = {e[1].get("property") or e[1].get("name"): e[1].get("content") for e in p.all("meta")}
                title = clean(p.all("title")[0][2])
                self.assertTrue(title and meta["description"])
                self.assertEqual((meta["og:title"], meta["og:description"]), (title, meta["description"]))
                address = "/" + str(p.path.parent.relative_to(SITE)).strip(".") + "/"
                self.assertEqual(meta["og:url"], "https://asm0dey.site" + address.replace("//", "/"))
                self.assertTrue(meta["og:image"].startswith("https://asm0dey.site/assets/og/"))
                image = SITE / urlsplit(meta["og:image"]).path.lstrip("/")
                self.assertEqual(jpeg_size(image), (1200, 630))
                seen |= {title, meta["description"]}
        self.assertEqual(len(seen), 2 * len(pages()), "titles and descriptions must differ")

    def test_standard_colour_contrast(self):
        def light(channel):
            c = int(channel, 16) / 255
            return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        for file in sorted((SRC / "_projects").glob("*.md")):
            text = file.read_text()
            if re.search(r"^theme:", text, re.M):
                continue
            colour = re.search(r'^colour: "#([0-9A-Fa-f]{6})"', text, re.M)
            self.assertTrue(colour, f"{file.name} needs a theme or a colour like \"#0E121B\"")
            r, g, b = (light(colour[1][i:i + 2]) for i in (0, 2, 4))
            contrast = 1.05 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05)
            self.assertGreaterEqual(contrast, 4.5, f"{file.name}: too light for white text")


class FourProjects(unittest.TestCase):
    """The site as it is now."""

    def test_projects_page(self):
        p = page("/projects/")
        self.assertEqual([clean(e[2]) for e in p.all("h2")],
                         ["Ankim", "Inkline", "Calit", "Pocket Time Buddy"])

    def test_next(self):
        for slug, after in zip(FEATURED, FEATURED[1:] + FEATURED[:1]):
            [link] = [e for e in page(f"/projects/{slug}/").all("a") if e[2].startswith("Next:")]
            self.assertEqual(link[1]["href"], f"/projects/{after}/")


class FifthProject(unittest.TestCase):
    """A copy of the site with tests/fixtures/plain.md added. Run with: mise run test-growth"""
    name = 'Fish & "Chips" <3'

    def test_listed_under_more(self):
        p = page("/projects/")
        self.assertEqual(clean(p.all("h2")[-1][2]), "More projects")
        [line] = p.all("a", href="/projects/plain/")
        self.assertIn(self.name, clean(line[2]))

    def test_home_still_has_four_cards(self):
        home = page("/")
        self.assertEqual(len([e for e in home.all("h3")]), 4)
        self.assertIn("All 5 projects", home.text)

    def test_page_without_video_or_picture(self):
        p = page("/projects/plain/")
        self.assertEqual(clean(p.all("h1")[0][2]), self.name)
        self.assertEqual(p.all("video") + p.all("img"), [])
        self.assertIn("Next: Ankim", p.text)


if __name__ == "__main__":
    growth = "SRC" in os.environ
    unittest.main(defaultTest=["Built", "FifthProject" if growth else "FourProjects"])
