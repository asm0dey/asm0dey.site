# asm0dey.site

My home page: who I am, how to reach me, and a page for each of my projects. GitHub Actions builds it with Jekyll and publishes every push to `main` to GitHub Pages.

## Work on it

You need [mise](https://mise.jdx.dev), Docker and [Git LFS](https://git-lfs.com), which holds the videos. The tests also use uv and Chromium at `/usr/bin/chromium`.

- `mise run serve` builds the site and shows it at <http://localhost:4000>
- `mise run test` builds it and checks the pages, in Chromium too
- `mise run test-growth` checks, in a temporary copy, that adding a project works

## Add a project

Create `_projects/<name>.md`. The page appears at `/projects/<name>/`, the project joins "More projects", and the count on Home goes up.

```yaml
---
name: Kinglet
order: 5                   # place in the order; the "Next" links follow it
colour: "#0E121B"          # page background; dark enough for white text
pitch: One or two sentences about it.
platform: Linux
button: {text: Download, url: "https://github.com/asm0dey/kinglet/releases/latest"}
repo: kinglet              # github.com/asm0dey/<repo>
facts:                     # three work best
  - title: Short title
    text: One or two sentences.
# Optional:
# video: {file: kinglet.mp4, poster: kinglet.webp, label: Kinglet in 20 seconds}   # assets/video, assets/img
# image: kinglet.webp      # 1280×720, assets/img; gives it a big block on the Projects page instead of a line in "More projects"
# lead: A longer opening for the project's own page; HTML allowed
---
```

Put text that contains `: ` or ` #` in quotes, or the page comes out empty.

For its own picture in shared links, add a 1200×630 `assets/og/<name>.jpg`. Without one, the Home picture is used.

## Change the four on Home

Home shows the projects with `featured: true`, and they always get a big block on the Projects page. Keep it at four. A featured project also needs:

- `tagline`: a few words for its card; HTML allowed
- `_includes/art/<name>.html`: the little picture on its card, styled as `.art.<name>` in `assets/site.css`
- `image`: a 1280×720 picture in `assets/img` for its block
- `theme` (optional): its own look in `assets/site.css`, used instead of `colour`, which still marks the project in "More projects"

Then retake `assets/og/projects.jpg` and `assets/og/home.jpg`, the pictures in shared links.

## Credits

Icons: [Font Awesome Free](https://fontawesome.com/license/free), CC BY 4.0. Fonts: SIL Open Font License, texts in `assets/fonts`.
