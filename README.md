# terryxu_portfolio

Portfolio of **Terry Boxuan Xu**: urban spatial analytics and architecture. Live at https://terryboxuanxu.github.io/terryxu_portfolio/

Plain HTML/CSS/JS, no build step needed to serve.

- `index.html` home · `spatial.html` spatial work · `architecture.html` flipbook portfolio · `tools.html` skills matrix · `resume.html`
- `projects/` case studies (parking, heatscape)
- `assets/css/main.css` design system (dark metallic, Helvetica)
- `assets/js/main.js` interactions (smooth scroll, reveals, nav, wheel, filters, flipbook, zoom, lightbox) · `assets/js/bg.js` contour background
- Motion spec: CSS variables at the top of `main.css` (`--t-fast/mid/slow`, `--ease`, `--ease-io`, `--stagger`); only transform and opacity animate; `prefers-reduced-motion` turns motion off. Page changes use cross-document View Transitions where the browser supports them.
- `assets/vendor/lenis-1.3.8.min.js` Lenis smooth scroll (MIT), pinned and bundled from the v1.3.8 source
- `assets/arch/<project>/NN.webp` spreads (`-s` small, `-z` zoom) · `assets/img2/` images · `assets/media/` previews · `assets/data/` background data
- `tools/build_pages.py` regenerates every page (shared nav, background, footer); run `python3 tools/build_pages.py` after editing page content there
