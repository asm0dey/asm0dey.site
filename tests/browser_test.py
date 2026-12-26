# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright==1.57.0"]
# ///
"""Checks in Chromium on the built files in _site/. Run with: mise run test"""
import os
import re
import sys
import threading
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
from serve import server  # noqa: E402

SITE = Path(os.environ.get("SRC", Path(__file__).resolve().parent.parent)) / "_site"
PAGES = ["/" + str(p.parent.relative_to(SITE)).strip(".") for p in sorted(SITE.rglob("index.html"))]
WIDTHS = [320, 375, 768, 1280, 1920]
VIDEOS = ["ankim", "inkline", "calit", "pocket-time-buddy", "kmwazi"]

# Every visible text whose contrast with the colour behind it is below 4.5:1. Artwork is skipped.
LOW_CONTRAST = """() => {
  const rgba = c => { const x = document.createElement('canvas').getContext('2d'); x.fillStyle = c; x.fillRect(0, 0, 1, 1); return [...x.getImageData(0, 0, 1, 1).data] }
  const light = c => { const [r, g, b] = c.slice(0, 3).map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b }
  const bad = [], walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT)
  while (walk.nextNode()) {
    const e = walk.currentNode.parentElement
    if (!walk.currentNode.data.trim() || e.closest('[aria-hidden=true],script,style,[hidden]')) continue
    let b = e; while (b && rgba(getComputedStyle(b).backgroundColor)[3] < 255) b = b.parentElement
    const x = light(rgba(getComputedStyle(e).color)), y = light(b ? rgba(getComputedStyle(b).backgroundColor) : [255, 255, 255])
    const ratio = (Math.max(x, y) + .05) / (Math.min(x, y) + .05)
    if (ratio < 4.5) bad.push(walk.currentNode.data.trim() + ' ' + ratio.toFixed(2))
  }
  return bad }"""


class Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = server(SITE)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.playwright = sync_playwright().start()
        cls.chromium = cls.playwright.chromium.launch(executable_path="/usr/bin/chromium")

    @classmethod
    def tearDownClass(cls):
        cls.chromium.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def show(self, address, width=1280, **options):
        context = self.chromium.new_context(
            base_url=f"http://127.0.0.1:{self.server.server_port}",
            viewport={"width": width, "height": 800}, **options)
        self.addCleanup(context.close)
        page = context.new_page()
        page.requests, page.problems = [], []
        page.on("request", lambda r: page.requests.append(r.url))
        page.on("pageerror", lambda e: page.problems.append(str(e)))
        page.on("console", lambda m: m.type == "error" and page.problems.append(m.text))
        page.on("response", lambda r: r.status >= 400 and page.problems.append(f"{r.status} {r.url}"))
        page.goto(address)
        return page

    def test_no_sideways_scroll(self):
        for address in PAGES:
            page = self.show(address)
            for width in WIDTHS:
                with self.subTest(page=address, width=width):
                    page.set_viewport_size({"width": width, "height": 800})
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)

    def test_rows_stay_on_one_line_on_phones(self):
        rows = {320: [".menu > a", ".grow > *"],
                375: [".menu > a", ".grow > *", ".soc > a", ".art.pocket-time-buddy b"]}
        for address in PAGES:
            page = self.show(address)
            for width, selectors in rows.items():
                page.set_viewport_size({"width": width, "height": 800})
                for selector in selectors:
                    with self.subTest(page=address, width=width, row=selector):
                        middles = page.locator(selector).evaluate_all(
                            "all => all.map(e => { const r = e.getBoundingClientRect(); return r.y + r.height / 2 })")
                        self.assertLess(max(middles, default=0) - min(middles, default=0), 4)

    def test_long_name_wraps_on_a_small_phone(self):
        for address in ["/", "/projects/", "/projects/calit/"]:
            page = self.show(address, 320)
            with self.subTest(page=address):
                page.evaluate("""document.querySelectorAll('h1, .cards h3, .row h2, .more b')
                    .forEach(e => e.textContent = 'Donaudampfschifffahrtsgesellschaft')""")
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 320)
                self.assertEqual(page.evaluate("""[...document.querySelectorAll('h1, .cards h3, .row h2, .more b')]
                    .filter(e => e.scrollWidth > e.clientWidth && getComputedStyle(e).display != 'inline').length"""), 0)

    def test_no_errors(self):
        for address in PAGES:
            page = self.show(address)
            page.wait_for_load_state("networkidle")
            with self.subTest(page=address):
                self.assertEqual(page.problems, [])
                self.assertEqual([u for u in page.requests if "127.0.0.1" not in u], [])

    def test_contrast(self):
        for address in PAGES:
            with self.subTest(page=address):
                self.assertEqual(self.show(address).evaluate(LOW_CONTRAST), [])

    def test_targets(self):
        for address in PAGES:
            with self.subTest(page=address):
                small = self.show(address, 375).evaluate("""[...document.querySelectorAll('a, button, input')]
                    .filter(e => e.checkVisibility() && !e.closest('[aria-hidden=true]') && e.tabIndex >= 0)
                    .filter(e => e.getBoundingClientRect().height < 44).map(e => e.outerHTML)""")
                self.assertEqual(small, [])

    def test_keyboard(self):
        page = self.show("/")
        links = page.locator("a").count()
        places = []
        for _ in range(links):
            page.keyboard.press("Tab")
            style, x, y, last = page.evaluate("""() => { const e = document.activeElement, r = e.getBoundingClientRect()
                const c = e.closest('.cards, .soc, .menu, .btns, .pr')
                return [getComputedStyle(e).outlineStyle, r.x, Math.round(c.getBoundingClientRect().y + scrollY), e.tagName] }""")
            self.assertEqual((style, last), ("solid", "A"))
            places.append((y, x))
        self.assertEqual(len(set(places)), links - 2, "the three contact buttons share one left edge")
        self.assertEqual([y for y, _ in places], sorted(y for y, _ in places))

    def test_focus_ring_stands_out(self):
        for address in PAGES:
            page = self.show(address)
            page.keyboard.press("Tab")
            with self.subTest(page=address):
                self.assertEqual(page.evaluate("""() => {
                    const rgba = c => { const x = document.createElement('canvas').getContext('2d'); x.fillStyle = c; x.fillRect(0, 0, 1, 1); return [...x.getImageData(0, 0, 1, 1).data] }
                    const light = c => { const [r, g, b] = c.map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b }
                    return [...document.querySelectorAll('a, input, video')].filter(e => e.tabIndex >= 0 && e.checkVisibility()).flatMap(e => {
                        e.focus()
                        const ring = rgba(getComputedStyle(e).outlineColor)
                        let b = e.parentElement; while (b && rgba(getComputedStyle(b).backgroundColor)[3] < 255) b = b.parentElement
                        const x = light(ring), y = light(b ? rgba(getComputedStyle(b).backgroundColor) : [255, 255, 255, 255])
                        const ratio = ring[3] < 255 || !e.matches(':focus-visible') ? 0 : (Math.max(x, y) + .05) / (Math.min(x, y) + .05)
                        return ratio < 3 ? [(e.textContent.trim() || e.tagName) + ' ' + ratio.toFixed(2)] : []
                    }) }"""), [])

    def test_cards_hold_their_content_on_a_small_phone(self):
        cut = self.show("/", 320).evaluate("""[...document.querySelectorAll('.cards > a')].filter(c => {
            const art = c.querySelector('.art'), end = c.getBoundingClientRect().bottom
            return art.getBoundingClientRect().bottom > end + 1 || [...art.children].some(e => e.getBoundingClientRect().bottom > art.getBoundingClientRect().bottom + 1 || e.scrollWidth > e.clientWidth || e.matches('div') && e.getBoundingClientRect().right > art.getBoundingClientRect().right + 1)
                || c.firstElementChild.getBoundingClientRect().bottom > art.getBoundingClientRect().top }).map(c => c.querySelector('h3').textContent)""")
        self.assertEqual(cut, [])

    def test_reduced_motion(self):
        page = self.show("/", reduced_motion="reduce")
        page.locator(".cards > a").first.hover()
        self.assertEqual(page.locator(".cards > a").first.evaluate("e => getComputedStyle(e).transform"), "none")


class FourProjects(Browser):
    def test_video_loads_on_play_only(self):
        for slug in VIDEOS:
            with self.subTest(project=slug):
                page = self.show(f"/projects/{slug}/")
                page.wait_for_load_state("networkidle")
                self.assertEqual([u for u in page.requests if u.endswith(".mp4")], [])
                page.evaluate("() => { const v = document.querySelector('video'); v.muted = true; return v.play() }")
                page.wait_for_function("document.querySelector('video').currentTime > 0.5", timeout=15000)

    def sweater(self, page):
        return page.locator('.kurt rect[fill="#E5383B"]').evaluate("e => e.getBoundingClientRect().width")

    def test_whole_video_is_on_the_first_desktop_screen(self):
        for width, height in ((1024, 700), (1280, 720), (1920, 900)):
            for slug in VIDEOS:
                with self.subTest(slug=slug, width=width):
                    page = self.show(f"/projects/{slug}/", width)
                    page.set_viewport_size({"width": width, "height": height})
                    box = page.locator("video").bounding_box()
                    self.assertLessEqual(box["y"] + box["height"], height)
                    self.assertGreater(box["width"], width * .4 if width < 1300 else 550)
                    page.close()

    def test_kurt_slider(self):
        page = self.show("/projects/ankim/")
        slider, days = page.locator("#days"), page.locator("#n")
        self.assertEqual(days.inner_text(), "30 days")
        middle = self.sweater(page)
        slider.focus()
        page.keyboard.press("End")
        self.assertEqual(days.inner_text(), "60 days")
        self.assertGreater(self.sweater(page), middle)
        page.keyboard.press("Home")
        self.assertEqual(days.inner_text(), "1 day")
        self.assertLess(self.sweater(page), middle)
        slider.scroll_into_view_if_needed()
        box = slider.bounding_box()
        page.mouse.move(box["x"] + 10, box["y"] + 22)
        page.mouse.down()
        page.mouse.move(box["x"] + box["width"] * .75, box["y"] + 22, steps=5)
        page.mouse.up()
        self.assertGreater(int(days.inner_text().split()[0]), 35)

    def test_kurt_knits_a_seventh_of_a_stripe_each_day(self):
        page = self.show("/projects/ankim/")
        # days: (stripes begun, sevenths of the newest one)
        for days, (stripes, sevenths) in {1: (1, 1), 5: (1, 5), 7: (1, 7), 8: (2, 1), 30: (5, 2), 60: (9, 4)}.items():
            with self.subTest(days=days):
                page.locator("#days").fill(str(days))
                wool = page.locator('.kurt rect[fill="#FFD23F"]').evaluate_all(
                    "all => all.map(e => [e.y, e.height].map(v => v.baseVal.value))")
                self.assertEqual(len(wool), stripes)
                self.assertTrue(all(height == 46 for _, height in wool[:-1]))
                y, height = wool[-1]
                self.assertAlmostEqual(height, 46 * sevenths / 7, 2)
                self.assertAlmostEqual(y + height, 88 + 46, 2, "knitted from the bottom up")

    def test_kurt_is_as_long_as_in_the_app(self):
        for width in (375, 1920):
            page = self.show("/projects/ankim/", width)
            for days, body in {1: 34, 2: 49.1, 30: 115.32, 60: 150}.items():
                with self.subTest(days=days, width=width):
                    page.locator("#days").fill(str(days))
                    sweater = page.locator('.kurt rect[fill="#E5383B"]').evaluate("e => e.width.baseVal.value")
                    self.assertAlmostEqual(sweater, body - 6, 1)

    def test_kurt_slider_by_touch(self):
        page = self.show("/projects/ankim/", 375, has_touch=True, is_mobile=True)
        page.locator("#days").scroll_into_view_if_needed()
        box = page.locator("#days").bounding_box()
        touch = page.context.new_cdp_session(page)
        y = box["y"] + box["height"] / 2
        at = lambda part: [{"x": box["x"] + box["width"] * part, "y": y}]
        touch.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": at(.5)})
        for part in (.6, .7, .8, .9):
            touch.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": at(part)})
        touch.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        page.wait_for_function("parseInt(document.getElementById('n').textContent) > 45", timeout=3000)

    def test_clocks(self):
        page = self.show("/")
        if not page.locator("[data-zone]").count():
            self.skipTest("Pocket Time Buddy is not on Home")
        for zone in ("America/New_York", "Europe/Berlin", "Asia/Tokyo"):
            with self.subTest(zone=zone):
                before = datetime.now(ZoneInfo(zone)).strftime("%H:%M")
                shown = page.locator(f'[data-zone="{zone}"] b').inner_text()
                self.assertIn(shown, (before, datetime.now(ZoneInfo(zone)).strftime("%H:%M")))

    def test_without_javascript(self):
        home = self.show("/", java_script_enabled=False)
        if home.locator("[data-zone]").count():
            self.assertEqual(re.findall(r"\d\d:\d\d", home.locator(".art.pocket-time-buddy").inner_text()),
                             ["03:00", "09:00", "17:00"])
        ankim = self.show("/projects/ankim/", java_script_enabled=False)
        self.assertTrue(ankim.locator(".kurt svg").is_visible())
        self.assertFalse(ankim.locator("#days").is_visible())


if __name__ == "__main__":
    unittest.main(defaultTest=["Browser"] if "SRC" in os.environ else ["FourProjects"])
