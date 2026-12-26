# Updating a project on the portfolio

Every page is generated. Edit `tools/build_pages.py` (and `tools/demo-steps/*.json`), then run

    python3 tools/build_pages.py

Never hand-edit the `.html` files at the root or in `projects/`: the next build overwrites them.

## Where each number lives

When a project's result changes, search `build_pages.py` for the old number. It usually appears in
several of these places, and all of them have to agree:

| Place | What it is |
| --- | --- |
| `PROOF` (near the top) | The three "Selected results" on the home page. The same list feeds the share image. |
| Work page section | The stat row under each project (`cnt("...")` calls next to the project's heading). |
| `case("<slug>", ...)` | The number row in the case-study hero (the `nums` list), plus any figures in the body text. |
| Résumé (`item(...)` lines) | The bullets under Projects. |
| `tools/demo-steps/<slug>.json` | The demo video captions and their start times. |

`cnt("13,346")` makes a number count up when it scrolls into view. Keep the formatting you want people
to see ("5.6M", "4.3 min", "0.86"): the suffix and the decimals are read from the string.

Honesty rules that still apply: list only tools Terry has used; a team result (for example the crash
model's AUC) never goes in a solo-looking spot such as `PROOF`; say what was Terry's part.

## Media for each project

| Project | Live site | Home and Work pages | Case page |
| --- | --- | --- | --- |
| Downtown Parking Footprint (`parking`) | terryboxuanxu.github.io/downtown-parking-footprint | `img2/door-parking.webp` (home door), `img2/parking-story.webp` + `media/parking-story.mp4` (Work preview) | `img2/cxbg-parking.webp`, `img2/parking-tour.webp` + `media/parking-tour.mp4` (demo), `img2/parking-live.webp`, `img2/parking-rail.webp`, `img2/parking-review-rounds.webp` |
| HeatScape (`heatscape`) | terryboxuanxu.github.io/Geospatial-Heatscape | `img2/heat-story.webp` + `media/heat-story.mp4`, `img2/heat-walk.webp`, `img2/heat-dc.webp` | `img2/cxbg-heatscape.webp`, `img2/heat-tour.webp` + `media/heat-tour.mp4`, `img2/heat-live.webp`, `img2/heat-checks.webp`, `img2/heat-trees.webp`, `img2/heat-tradeoff.webp` |
| Dusk Till Dawn (`dusk`) | terryboxuanxu.github.io/dusk-till-dawn | `img2/door-dusk.webp` (home door), `img2/dusk-story.webp` + `media/dusk-story.mp4`, `img2/dusk-rule.webp`, `img2/dusk-analysis.webp` | `img2/cxbg-dusk.webp`, `img2/dusk-tour.webp` + `media/dusk-tour.mp4`, `img2/dusk-fares.webp`, `img2/dusk-backtest.webp` |
| MarketGlass (`marketglass`) | terryboxuanxu.github.io/personal_stock_trader | `img2/mg-multi.webp` (side card) | `img2/cxbg-marketglass.webp`, `img2/mg-tour.webp` + `media/mg-tour.mp4`, `img2/mg-live.webp`, `img2/mg-quiz.webp`, `img2/mg-overview.webp` |
| Nocturne (`nocturne`) | none (private) | `img2/noc-study.webp` (side card) | `img2/cxbg-nocturne.webp`, `img2/nocturne-demo.webp` + `media/nocturne-demo.mp4`, `img2/noc-foundations`, `-components`, `-desktop`, `-ios`, `-redline` (`.webp`) |

All paths are under `assets/`. Keep the file names when replacing media so no code has to change.

- **One file, one place.** No screenshot or video appears twice on the site, and no two pictures show
  the same view. After every build run `python3 tools/check_media.py`: it lists files shown more than
  once and files that are missing, and both counts must be 0.
- **Work previews** (`*-story.mp4`) play on hover on the Work page: short (about 14 s), silent,
  1280 x 800, under 2 MB. The poster is the first frame.
- **Demos** (`*-tour.mp4`, `nocturne-demo.mp4`) play on the case page with captions from
  `demo-steps/<slug>.json`. The recorder writes that file as `steps.json` next to the video: copy it
  over whenever the video changes, and keep one note per step in the case's `demo` entry in
  `build_pages.py`.
- **Case-hero backgrounds** (`cxbg-*.webp`) must show no readable interface text (labels, numbers,
  buttons): capture the map with the interface hidden (`sc/bg.mjs` in the recorder), or crop to the
  picture area, then blur slightly. Text behind the title reads as a ghost. Pick a view no other
  picture shows (the Parking one is Birmingham, a city that appears nowhere else on the site).
- **Nocturne** uses fictional demo data only. Never use or commit `private-data.js`, and never link the
  private repositories.

## Recording new demos

The map apps (Parking, HeatScape) cannot load their map tiles from the cloud container, so they are
recorded on Terry's PC: the recorder is in `C:\Users\xubox\Videos\portfolio-rec` (a copy is in the
project files under `portfolio-rec/`, with its README). It steps the page clock frame by frame, so the
video is smooth whatever the machine. The other apps can be recorded in the container with the
scripts in `portfolio-rec/container/`.

Notes from the December 2026 refresh:

- Take stills with Playwright's `page.screenshot` at deviceScaleFactor 2. The recorder's `a.still`
  uses the CDP capture, which returns 1x pixels in current Chrome whatever the scale factor.
- MarketGlass shows live quotes and the daily data only in its hosted mode, which it picks when the
  host name is not `localhost` or `127.0.0.1`: serve it as static files and map a test host name
  (for example Chrome's `--host-resolver-rules="MAP mg.test 127.0.0.1"`).
- The scenarios used for this round are in `portfolio-rec/sc/` (`pk-*`, `hs-*`, `dk-*`, `bg.mjs`).

## The share image

`assets/img2/og.jpg` is what LinkedIn, iMessage and Slack show when someone pastes the link. The build
writes its source page, `tools/og.html`, from `PROOF`. To refresh it, serve the repository locally
(`python3 -m http.server 8100`), open `http://127.0.0.1:8100/tools/og.html` in a 1200 x 630 window
(headless Chrome or Playwright), wait about 3 s for the background to draw, and save a JPEG screenshot
over `assets/img2/og.jpg`. Then bump the `og.jpg?v=` number in `page()` so the sites fetch it again.

## Before pushing

Open the home page, the Work page and the changed case page at desktop width and on a phone, scroll
through each once, and check that every number reads the same everywhere.
