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

| Project | Live site | Card and preview | Case page |
| --- | --- | --- | --- |
| Downtown Parking Footprint (`parking`) | terryboxuanxu.github.io/downtown-parking-footprint | `img2/parking-app.webp`, `media/parking-preview.mp4`, `img2/parking-door.webp` (home page door) | `img2/cxbg-parking.webp`, `img2/parking-demo.webp`, `media/parking-demo.mp4`, `img2/parking-review-rounds.webp` |
| HeatScape (`heatscape`) | terryboxuanxu.github.io/Geospatial-Heatscape | `img2/heatscape-demo.webp`, `media/heatscape-preview.mp4` | `img2/cxbg-heatscape.webp`, `img2/heat-hero.webp`, `img2/heat-routes.webp`, `img2/heat-winter.webp`, `media/heatscape-demo.mp4` |
| Dusk Till Dawn (`dusk`) | terryboxuanxu.github.io/dusk-till-dawn | `img2/dusk-demo.webp`, `media/dusk-preview.mp4` | `img2/cxbg-dusk.webp`, `img2/dusk-hero.webp`, `img2/dusk-cabin.webp`, `img2/dusk-window.webp`, `img2/dusk-plane.webp`, `media/dusk-demo.mp4` |
| MarketGlass (`marketglass`) | terryboxuanxu.github.io/personal_stock_trader | `img2/marketglass-demo.webp` | `img2/cxbg-marketglass.webp`, `img2/marketglass-hero.webp`, `-minute`, `-quiz`, `media/marketglass-demo.mp4` |
| Nocturne (`nocturne`) | none (private) | `img2/noc-*.webp` | `img2/cxbg-nocturne.webp`, `img2/nocturne-demo.webp`, `media/nocturne-demo.mp4` |

All paths are under `assets/`. Keep the file names when replacing media so no code has to change.

- **Previews** (`*-preview.mp4`) play on hover on the Work page: short, silent, small (the current ones are 120 to 250 KB).
- **Demos** (`*-demo.mp4`) play on the case page with captions from `demo-steps/<slug>.json`. Re-time
  the captions whenever the video changes.
- **Case-hero backgrounds** (`cxbg-*.webp`) must show no readable interface text (labels, numbers,
  buttons): crop to the map or picture area and blur it slightly. Text behind the title reads as a
  ghost.
- **Nocturne** uses fictional demo data only. Never use or commit `private-data.js`, and never link the
  private repositories.

## Recording new demos

The map apps (Parking, HeatScape) cannot load their map tiles from the cloud container, so they are
recorded on Terry's PC: the recorder is in `C:\Users\xubox\Videos\portfolio-rec` (a copy is in the
project files under `portfolio-rec/`, with its README). It steps the page clock frame by frame, so the
video is smooth whatever the machine. The other apps can be recorded in the container with the
scripts in `portfolio-rec/container/`.

## The share image

`assets/img2/og.jpg` is what LinkedIn, iMessage and Slack show when someone pastes the link. The build
writes its source page, `tools/og.html`, from `PROOF`. To refresh it, serve the repository locally
(`python3 -m http.server 8100`), open `http://127.0.0.1:8100/tools/og.html` in a 1200 x 630 window
(headless Chrome or Playwright), wait about 3 s for the background to draw, and save a JPEG screenshot
over `assets/img2/og.jpg`. Then bump the `og.jpg?v=` number in `page()` so the sites fetch it again.

## Before pushing

Open the home page, the Work page and the changed case page at desktop width and on a phone, scroll
through each once, and check that every number reads the same everywhere.
