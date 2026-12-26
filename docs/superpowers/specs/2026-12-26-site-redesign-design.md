# asm0dey.site redesign

## Why

The site is a links page. Pasha wants a new design that also shows his projects. Visitors are simply people who have the
link, so there is no single action to push them towards.

## Goals

- Home introduces Pasha and leads to talks, booking, email, socials and projects.
- A Projects page, and one page per project.
- Launch with four projects, in this order: Ankim, Inkline, Calit, Pocket Time Buddy.
- Adding a project later means adding one file. The layout must hold up with 20.

## Not in scope

- Other projects, search, filters, a blog, analytics, a dark-mode switch.

## Must not happen

- Video or sound that starts by itself, or downloads before someone presses play.
- Requests to other sites when a page loads (Google Fonts, Font Awesome CDN).

## Approaches considered

| | For | Against |
|---|---|---|
| **Colour blocks (picked)** | Each project keeps its own colours and lettering | Loud, more scrolling |
| Tile grid | Fits one screen | Common look, small artwork |
| Magazine page | Calm | Projects lose their personality |

Pasha didn't pick a style by name. He asked for separate project pages, then went on with the colour-block previews.

For generating pages: hand-written HTML would repeat the menu and layout in every file. Jekyll is built into the GitHub
Pages setup that this repo already uses, so it needs no workflow and no local install.

## Pages

| Address | Content |
|---|---|
| `/` | Photo, name and short bio; then social icons and contact buttons; then "My projects" with four compact cards |
| `/projects/` | A colour block per project that is featured or has an `image`, then a "More projects" list, shown only when there are others |
| `/projects/<name>/` | Name, pitch, main button, source link, video or Kurt, three facts, link to the next project |

Every page has the same menu bar at the top: Home, Projects, Talks, Talk to me. It marks the current page, fits on one
line on a phone, and doesn't change as projects are added.

Bio: "Developer advocate at BellSoft. I write Kotlin, speak at conferences and make apps I want to use myself."

Home is about Pasha first; projects stand out without taking over. (A split screen with four large tiles was tried and
rejected: it hid what the page is for.) Everything sits in one centred column, at most 1080 px wide. "My projects" comes
after the contact buttons: four coloured cards in a row, two across on narrow screens, with a link that counts them
("All 4 projects"). Each card
links to its project page and shows something from the app: Kurt, Markdown symbols, bookable times, the current time in
three cities. Home always shows exactly the four projects marked `featured`; the rest are
on the Projects page, one line each.

The contact buttons and the row of social icons stay as they are on the current site, because Pasha likes them: stacked,
full-width, icon on the left, with the same wording and order (Get in touch, My talks, Talk to me). The blue is slightly darker so that its white text is easier to read. Icons are inline SVGs from Font
Awesome Free (CC BY 4.0, credited in the source), each social one with a text label for screen readers.

## Projects

| Project | Look (from the app itself) | Main visual | Main button |
|---|---|---|---|
| Ankim | Sky blue, Fredoka and Nunito | Kurt, who grows with a "days studied" slider | Latest GitHub release |
| Inkline | Indigo, IBM Plex | 28 s video | Latest GitHub release |
| Calit | Warm paper, Fraunces and Hanken Grotesk | 21 s video | Its docs site |
| Pocket Time Buddy | Navy and orange, Schibsted Grotesk | 20 s video | time.asm0dey.site |

## How it is built

- One Markdown file per project in `_projects/`: name, pitch, order, featured, theme or colour, button, repo, video,
  poster and facts. Shared layouts make its page, its block or list line, and its links.
- A project without a theme of its own gets the standard look in its colour.
- GitHub Pages runs Jekyll 3, which lacks the collection setting `sort_by`; templates sort with Liquid instead.
- One stylesheet. JavaScript only for Kurt and the clocks on Home; without it, a still Kurt and fixed times show.
- Fonts are hosted here as WOFF2. Videos (about 17 MB together) are in the repo and load on play.
- The portrait is a small WebP. `image.jpg` stays, in case something else links to it.
- `config.json` goes. `CNAME` and `renovate.json` stay. `docs/` is excluded from the published site.
- Every page has a description and a preview image for shared links.
- Accessibility: text contrast of at least 4.5:1, visible keyboard focus, 44 px targets, reduced motion respected.

## Done when

- Jekyll builds it the way GitHub Pages does, and no internal link is broken.
- All pages look right at 375, 768, 1280 and 1920 px, with no sideways scrolling.
- Each video plays, and isn't fetched before that. Kurt's slider works by mouse, touch and keyboard.
- A temporary fifth, non-featured project appears in "More projects" with a working page, then is removed.
- Pasha has seen it running locally. Pushing to `main` publishes it, so that waits for his OK.
