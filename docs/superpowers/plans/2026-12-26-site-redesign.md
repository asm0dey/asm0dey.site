# Site Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the links page with a home page, a Projects page and one page per project, made from one file per project.

**Architecture:** Jekyll collection `_projects`, built by GitHub Pages from `main` as today. (Since then: videos are in Git LFS, so `.github/workflows/pages.yml` builds and publishes the site.) Two layouts share one menu. One stylesheet; small scripts for Kurt and the clocks only.

**Tech Stack:** Jekyll 3.10 and Liquid 4.0.4 (GitHub Pages' versions), plain CSS and JavaScript. Tests: Python standard library, and Playwright through `uv` with the installed Chromium.

**Spec:** `docs/superpowers/specs/2026-12-26-site-redesign-design.md`

**Approved look:** `.superpowers/preview/` (ignored by git). Its markup, `site.css`, `kurt.js`, copy, images and SVG icons are the reference: port them, don't redesign. `projects-20.html` with `site-20.css` shows the "More projects" list and the standard look (`.std`).

## Global Constraints

- No requests to other sites when a page loads. Links may lead anywhere.
- Videos: `controls preload="none"`, never autoplay.
- Text contrast at least 4.5:1, visible keyboard focus, targets at least 44 px, reduced motion respected.
- No sideways scrolling at 320, 375, 768, 1280 and 1920 px.
- Contact buttons, in this order: Get in touch, My talks, Talk to me. Menu: Home, Projects, Talks, Talk to me.
- Project order: Ankim, Inkline, Calit, Pocket Time Buddy.
- `CNAME`, `renovate.json` and `image.jpg` stay unchanged.
- Work on `main` (Pasha's choice), with local commits only. Never push without his OK: pushing `main` publishes the site.

## Review Focus

1. A project with no video, poster or theme: its page and list line still look finished, with no empty player (Task 2).
2. A light `colour` on a standard page would make white text unreadable: the check fails and names the project (Task 2).
3. Quotes, `&` and `<` in a project's text show as typed and don't break the page (Task 2).
4. A long project name on a 320 px phone wraps instead of widening the page (Task 3).
5. JavaScript switched off: Kurt and three clock times still show, and the slider is hidden (Task 3).

## Files

| File | Responsibility |
|---|---|
| `_config.yml` | Collection, addresses, defaults, excludes |
| `_layouts/default.html`, `_layouts/project.html` | Page shell with head and menu; project page |
| `_includes/menu.html`, `_includes/icons/*.svg` | Menu; the 11 icons in use |
| `_includes/art/<slug>.html` | A featured project's card artwork |
| `_includes/kurt.svg` | Still Kurt |
| `_projects/<slug>.md` | One project |
| `index.html`, `projects/index.html` | Home, Projects |
| `assets/` | `site.css`, `kurt.js`, `clocks.js`, `fonts/`, `img/`, `video/`, `og/` |
| `tests/static_test.py`, `tests/browser_test.py` | Checks on the built files; checks in Chromium |
| `mise.toml`, `README.md` | Tasks `build`, `serve`, `test`; how to add a project |

---

### Task 1: Home page on Jekyll

**Files:** Create `_config.yml`, `mise.toml`, `_layouts/default.html`, `_includes/{menu.html,icons/,art/,kurt.svg}`, `_projects/*.md`, `assets/{site.css,fonts/,img/}`, `tests/static_test.py`. Replace `index.html`. Delete `config.json`, `style.css`.

**Interfaces — Produces:** the project file format every later task reads:

```yaml
name: Calit                 # required, plain text
order: 3                    # required, unique
featured: true              # default false; exactly 4 are true
theme: cal                  # ank | ink | cal | ptb; without it, `colour` is required
colour: "#0E121B"
tagline: Booking pages you <em>actually own</em>   # card, HTML allowed
pitch: Your own booking page, on your own server.  # Projects page; plain text
lead: The scheduling app you <em>actually own</em>. # project page, HTML allowed; default pitch
platform: Web               # list line
see: See Calit              # button on the Projects page; default "See <name>"
button: {text: Set up your own, url: "https://asm0dey.github.io/calit/"}
repo: calit
video: {file: calit.mp4, poster: calit.webp, label: Calit in 21 seconds}   # optional
image: calit-app.webp       # optional, on the Projects page
facts: [{title: Yours to run, text: One app and a Postgres database on your server.}]
```

`mise run build` writes `_site/`; `mise run test` builds, then runs both test files; `mise run serve` builds and serves `_site/` at port 4000.

- [ ] **Step 1: Test.** In `tests/static_test.py` (`unittest`, `html.parser`, reads `_site/`):
  - `test_home_order`: the first `h1`, then "Get in touch", "My talks", "Talk to me", then "My projects" appear in that order in the text.
  - `test_home_cards`: card links are exactly `/projects/{ankim,inkline,calit,pocket-time-buddy}/` in that order; the link to `/projects/` reads "All 4 projects", its number equal to the count of `_projects/*.md`.
  - `test_menu_everywhere`: each HTML page has one `nav[aria-label=Main]` with the four labels and exactly one `aria-current`.
  - `test_nothing_loaded_from_elsewhere`: no `src`, `poster`, stylesheet `href` or CSS `url()` starts with `http` or `//`.
  - `test_internal_links_exist`: every internal `href`, `src` and `poster` resolves to a file in `_site/`.
  - `test_not_published`: `_site/` has no `docs`, `tests`, `README.md`, `mise.toml` or `config.json`, and has `CNAME` and `image.jpg`.
- [ ] **Step 2:** Run `python3 -I tests/static_test.py`. Expected: FAIL, `_site` missing.
- [ ] **Step 3: Configuration.** Collection `projects` with `output: true` and `permalink: /projects/:name/`; default layout `project`; excludes as in `test_not_published`. The build task runs `ghcr.io/actions/jekyll-build-pages`, pinned by version and digest, as the current user. Extend `renovate.json` only if Renovate wouldn't find that pin by itself.
- [ ] **Step 4: Assets.** Download the Latin WOFF2 files for the families and weights in the preview's Google Fonts link, with their licences, and declare them with `font-display: swap`. Copy images from the preview.
- [ ] **Step 5: Project files, layout, menu and home**, ported from the preview. Copy comes from its pages. Sort with `site.projects | sort: "order"`; cards use `where: "featured", true`. The menu shows "Projects" as current on project pages with `aria-current="true"`. Icons carry a Font Awesome Free CC BY 4.0 credit in a comment.
- [ ] **Step 6:** Run `mise run build && python3 -I tests/static_test.py`. Expected: all pass except `test_internal_links_exist`, which names only `/projects/`.
- [ ] **Step 7: Commit** `feat: rebuild home page on Jekyll`.

### Task 2: Projects page and project pages

**Files:** Create `projects/index.html`, `_layouts/project.html`, `assets/video/{inkline,calit,pocket-time-buddy}.mp4`, `tests/fixtures/plain.md`. Modify `assets/site.css`, `tests/static_test.py`.

**Interfaces — Consumes:** the project file format. **Produces:** `[data-kurt]`, `input#days` and `output#n` on Ankim's page, inside `.grow[hidden]`; `mise run test-growth`, which builds a temporary copy of the site with `tests/fixtures/plain.md` added as a fifth project.

- [ ] **Step 1: Tests.**
  - `test_projects_page`: four blocks in order; no "More projects" heading.
  - `test_project_page`: each has its name as the only `h1`, its button link, `https://github.com/asm0dey/<repo>`, three facts, and "Next:" to the following project, the last one leading to Ankim.
  - `test_videos`: three pages have one `video` with `controls`, `preload="none"`, a poster and a label, and no `autoplay`; Ankim has none.
  - `test_standard_colour_contrast`: for each project without a `theme`, white on `colour` is at least 4.5:1; the failure names the file.
  - Growth run with the fixture (`name: Fish & "Chips" <3`, `order: 5`, `colour: "#0E121B"`, no video, image or theme): "More projects" has one line showing that exact name; Home still has four cards and "All 5 projects"; its page has no `video` or `img`.
- [ ] **Step 2:** Run the tests. Expected: the new ones FAIL.
- [ ] **Step 3: Implement** both pages from the preview. Escape every plain-text field with `escape`; `tagline`, `lead` and Inkline's decorated `#` are the only HTML. List non-featured projects by name.
- [ ] **Step 4:** Run `mise run build && python3 -I tests/static_test.py && mise run test-growth`. Expected: PASS.
- [ ] **Step 5: Commit** `feat: add projects page and project pages`.

### Task 3: Kurt, clocks and browser checks

**Files:** Create `assets/kurt.js`, `assets/clocks.js`, `tests/browser_test.py`. Modify `mise.toml`, `assets/site.css`.

**Interfaces — Consumes:** the hooks from Task 2 and `[data-clocks]` on Home, whose HTML already shows New York 03:00, Berlin 09:00, Tokyo 17:00.

- [ ] **Step 1: Tests** with Playwright and `/usr/bin/chromium`, against a local server that supports byte ranges:
  - `test_no_sideways_scroll`: every page at 320, 375, 768, 1280 and 1920 px, and the growth build at 320 px with the name `Donaudampfschifffahrtsgesellschaft`.
  - `test_video_loads_on_play_only`: no `.mp4` request on load; after `play()`, `currentTime` passes 0.5.
  - `test_kurt_slider`: from 30 days, pressing End gives "60 days" and a wider sweater, Home gives "1 day"; dragging with a mouse and with touch changes the number.
  - `test_clocks`: each time matches `Intl` for its city, to the minute.
  - `test_without_javascript`: Kurt's SVG and three times show, the slider doesn't.
  - `test_keyboard`: Tab reaches every link on Home in visual order, each with a visible outline.
  - `test_targets`: links and buttons outside running text are at least 44 px high.
  - `test_contrast`: computed text colour against its background is at least 4.5:1 on every page, artwork marked `aria-hidden` excepted.
  - `test_no_errors`: no console errors or failed requests.
- [ ] **Step 2:** Run `uv run tests/browser_test.py`. Expected: the Kurt and clock tests FAIL.
- [ ] **Step 3: Implement.** Port `kurt.js`; body length is `sqrt((days - 1) / 59)` of the space available, one stripe per full week. The script unhides the slider. Fix whatever else the checks find.
- [ ] **Step 4:** Run `mise run test`. Expected: PASS, in about a minute; run pages in parallel if it takes longer.
- [ ] **Step 5: Commit** `feat: add Kurt's slider and live clocks`.

### Task 4: Shared links, README and handover

**Files:** Create `assets/og/*.jpg`, `README.md`. Modify `_layouts/default.html`, `tests/static_test.py`.

- [ ] **Step 1: Test** `test_shared_links`: every page has its own `title` and description, `og:title`, `og:description`, `og:url` and `og:image`, the last two absolute on `https://asm0dey.site`; each image exists and is 1200×630.
- [ ] **Step 2:** Run it. Expected: FAIL.
- [ ] **Step 3: Implement** the tags. Descriptions come from `pitch`, and from the bio on Home. Images are 1200×630 screenshots of each page's top without the menu; a project without one uses Home's.
- [ ] **Step 4: README:** what the site is, the three `mise` tasks, how to add a project (the format above), how to change the four on Home.
- [ ] **Step 5:** Run `mise run test && mise run test-growth`. Expected: PASS. Compare screenshots of all six pages at 375, 1280 and 1920 px with the preview.
- [ ] **Step 6: Commit** `feat: add link previews and README`, then run `mise run serve` and give Pasha the address. Merging and pushing wait for his OK.
