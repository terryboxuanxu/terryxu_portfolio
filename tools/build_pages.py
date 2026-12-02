"""Generate the portfolio pages with shared chrome (nav, background, footer, scripts).

Edit page content here, then run `python3 tools/build_pages.py` from anywhere."""
import json, os, re

import pathlib
# Build from the repository root (this file lives in tools/). Run: python3 tools/build_pages.py
_HERE = pathlib.Path(__file__).resolve().parent
SITE = str(_HERE.parent) + "/"
SIG_SRC = (_HERE / "signature.svg").read_text()

def sig(prefix, cls="", anim=False):
    s = SIG_SRC.replace('id="m', f'id="{prefix}m').replace('url(#m', f'url(#{prefix}m')
    s = s.replace('id="sig-metal"', f'id="{prefix}g"').replace('url(#sig-metal)', f'url(#{prefix}g)')
    s = s.replace('id="ink"', f'id="{prefix}i"').replace('url(#ink)', f'url(#{prefix}i)')
    c = "sig" + (" anim" if anim else "") + (" " + cls if cls else "")
    return s.replace('class="sig"', f'class="{c}"', 1)

import time
VER = str(int(time.time()))   # cache-buster for CSS/JS
AV = "1796252731"             # cache-buster for architecture spreads (change only when the images change)

ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'
EXT = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M5 11L11 5M6 5h5v5"/></svg>'

# Runs before first paint: flags (reduced motion, cross-document View Transitions) and the shared-element
# hand-off. A link with data-vt names its [data-vt-name] children only for the navigation it starts, so the
# destination's matching element (named statically) morphs out of it; going back does the reverse.
VT_HEAD = """<script>(function(){var d=document.documentElement,rm=false;try{rm=matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){}
if(rm)d.classList.add('rm');if('PageSwapEvent' in window&&!rm)d.classList.add('xvt');
var last=null;document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(a)last=a},true);
function key(u){try{var p=new URL(u,location.href);return p.origin+p.pathname}catch(e){return''}}
function mark(u,pref){var t=key(u),c=pref&&pref.hasAttribute('data-vt')&&key(pref.href)===t?[pref]:[].slice.call(document.querySelectorAll('a[data-vt]')).filter(function(a){return key(a.href)===t});
if(!c.length)return null;var sel=c[0].getAttribute('data-vt'),ns=[].slice.call(sel?document.querySelectorAll(sel):c[0].querySelectorAll('[data-vt-name]'));
ns.forEach(function(n){n.style.viewTransitionName=n.getAttribute('data-vt-name')});return function(){ns.forEach(function(n){n.style.viewTransitionName=''})}}
addEventListener('pageswap',function(e){if(!e.viewTransition)return;d.classList.add('vt-nav');if(e.activation&&e.activation.entry)mark(e.activation.entry.url,last)});
addEventListener('pagereveal',function(e){if(!e.viewTransition){d.classList.remove('vt-nav');return}d.classList.add('vt-nav');var off=function(){d.classList.remove('vt-nav')};e.viewTransition.finished.then(off,off);
var f=window.navigation&&navigation.activation&&navigation.activation.from;if(!f)return;var c=mark(f.url,null);if(c)e.viewTransition.finished.then(c,c)});
})();</script>"""

def page(path, title, desc, body, active="", plans=True, extra_head=""):
    depth = path.count("/")
    R = "../" * depth
    nav_items = [("index.html", "Home", "home"), ("spatial.html", "Spatial", "spatial"), ("architecture.html", "Architecture", "arch"),
                 ("tools.html", "Tools", "tools"), ("resume.html", "Résumé", "resume")]
    nav = "".join(f'<a class="link{" active" if k == active else ""}{" hide-sm" if k in ("tools",) else ""}" href="{R}{h}">{t}</a>' for h, t, k in nav_items)
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://terryboxuanxu.github.io/terryxu_portfolio/assets/img2/og.jpg">
<meta name="theme-color" content="#08090a">
<link rel="icon" href="{R}assets/img2/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{R}assets/css/main.css?v={VER}">
{VT_HEAD}
{extra_head}
</head>
<body data-root="{R}" data-av="{AV}">
<div class="bg" aria-hidden="true"></div>
<div class="cursor-light" aria-hidden="true"></div>
<div class="progress" aria-hidden="true"></div>
<nav class="nav" aria-label="Main"><a href="{R}index.html" aria-label="Home" class="mark">{sig("n", "")}</a>{nav}</nav>
<main>
{body}
</main>
<footer><div class="wrap"><div class="obs"><b>Observation</b><span id="obs"></span></div><div>© 2026 Terry Boxuan Xu · Philadelphia</div></div></footer>
<button class="to-top" aria-label="Back to top"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 13V3M4 7l4-4 4 4"/></svg></button>
<script src="{R}assets/js/bg.js?v={VER}" defer></script>
<script src="{R}assets/vendor/lenis-1.3.8.min.js" defer></script>
<script src="{R}assets/js/main.js?v={VER}" defer></script>
</body>
</html>
'''
    os.makedirs(os.path.dirname(SITE + path) or SITE, exist_ok=True)
    open(SITE + path, "w").write(html)
    print("wrote", path, len(html))

def browser(url, inner):
    return f'<div class="browser"><div class="bar"><i></i><i></i><i></i><span class="url">{url}</span></div>{inner}</div>'

# Weighted share of trips by household income, DVRPC household travel survey (CPLN 5500 Assignment 5).
# Recomputed from the public trip and household tables with CompositeWeight; walk + transit includes school bus.
HTS = [("Under $10k", "$0–$9,999", 28.3, 68.7), ("$10–25k", "$10,000–$24,999", 55.6, 38.5), ("$25–35k", "$25,000–$34,999", 60.1, 38.1),
       ("$35–50k", "$35,000–$49,999", 75.0, 23.0), ("$50–75k", "$50,000–$74,999", 82.0, 16.8), ("$75–100k", "$75,000–$99,999", 84.0, 14.6),
       ("$100–150k", "$100,000–$149,999", 83.8, 15.2), ("$150–200k", "$150,000–$199,999", 80.3, 18.7), ("$200–250k", "$200,000–$249,999", 82.3, 17.0),
       ("$250k+", "$250,000 or more", 81.0, 17.9)]

def hts_svg(W, H, L, R, T, B, cls, ticks, tw, wl="walk or transit"):
    pw, ph = W - L - R, H - T - B
    X = lambda i: L + pw * i / (len(HTS) - 1)
    Y = lambda v: T + ph * (1 - v / 100)
    g = "".join(f'<line class="gr" x1="{L}" x2="{L + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text class="tk" x="{L - 10}" y="{Y(v) + 4:.1f}" text-anchor="end">{v}%</text>' for v in (0, 25, 50, 75, 100))
    xl = "".join(f'<text class="tk" x="{X(i):.1f}" y="{T + ph + 20}" text-anchor="middle">{s}</text>' if i in ticks else '' for i, (s, *_ ) in enumerate(HTS))
    car = " ".join(f"{X(i):.1f},{Y(c):.1f}" for i, (_, _, c, _) in enumerate(HTS))
    wt = " ".join(f"{X(i):.1f},{Y(w):.1f}" for i, (_, _, _, w) in enumerate(HTS))
    dots = "".join(f'<circle class="d1" cx="{X(i):.1f}" cy="{Y(c):.1f}" r="4"/><circle class="d2" cx="{X(i):.1f}" cy="{Y(w):.1f}" r="4"/>' for i, (_, _, c, w) in enumerate(HTS))
    n = len(HTS) - 1
    ends = (f'<text class="dl" x="{X(n) + 12}" y="{Y(HTS[n][2]) + 4:.1f}"><tspan class="v">{HTS[n][2]:.0f}%</tspan> by car</text>'
            f'<text class="dl" x="{X(n) + 12}" y="{Y(HTS[n][3]) + 4:.1f}"><tspan class="v">{HTS[n][3]:.0f}%</tspan> {wl}</text>'
            f'<text class="dl" x="{X(0) + 10}" y="{Y(HTS[0][2]) + 18:.1f}"><tspan class="v">{HTS[0][2]:.0f}%</tspan></text>'
            f'<text class="dl" x="{X(0) + 10}" y="{Y(HTS[0][3]) - 9:.1f}"><tspan class="v">{HTS[0][3]:.0f}%</tspan></text>')
    hov = ""
    step = pw / n
    for i, (s, full, c, w) in enumerate(HTS):
        x = X(i); tx = x + 12 if x + 12 + tw < W else x - 12 - tw
        hov += (f'<g class="hx" tabindex="0" aria-label="{full}: {c:.0f}% by car, {w:.0f}% on foot or by transit">'
                f'<rect class="hit" x="{x - step / 2:.1f}" y="{T}" width="{step:.1f}" height="{ph}"/>'
                f'<line class="gd" x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{T + ph}"/>'
                f'<g class="tt"><rect x="{tx:.1f}" y="{T + 6}" width="{tw}" height="64" rx="8"/>'
                f'<text x="{tx + 12:.1f}" y="{T + 24}" class="tn">{full}</text>'
                f'<line x1="{tx + 12:.1f}" x2="{tx + 24:.1f}" y1="{T + 40}" y2="{T + 40}" class="k1"/><text x="{tx + 30:.1f}" y="{T + 44}"><tspan class="v">{c:.0f}%</tspan> by car</text>'
                f'<line x1="{tx + 12:.1f}" x2="{tx + 24:.1f}" y1="{T + 57}" y2="{T + 57}" class="k2"/><text x="{tx + 30:.1f}" y="{T + 61}"><tspan class="v">{w:.0f}%</tspan> walk or transit</text></g></g>')
    return (f'<svg class="hts {cls}" viewBox="0 0 {W} {H}" role="img" aria-label="Share of trips by car rises from 28% for households under $10,000 to over 80% from $50,000 up; walking and transit fall from 69% to under 20%.">'
           f'{g}<line class="ax" x1="{L}" x2="{L + pw}" y1="{T + ph}" y2="{T + ph}"/>{xl}'
           f'<text class="tk" x="{L + pw / 2:.1f}" y="{H - 8}" text-anchor="middle">Annual household income</text>'
           f'<polyline class="s1" points="{car}"/><polyline class="s2" points="{wt}"/>{dots}{ends}{hov}</svg>')

def hts_chart():
    # a wide drawing for desktop and a narrow one for phones, so text stays at its real size
    svg = hts_svg(660, 372, 46, 132, 18, 54, "wide", (0, 3, 6, 9), 150) + hts_svg(350, 300, 34, 90, 14, 48, "narrow", (0, 4, 9), 140, "walk/transit")
    rows = "".join(f'<tr><td>{full}</td><td>{c:.1f}%</td><td>{w:.1f}%</td></tr>' for _, full, c, w in HTS)
    legend = '<div class="hts-key"><span><i class="k1"></i>By car</span><span><i class="k2"></i>On foot or by transit (incl. school bus)</span></div>'
    table = f'<details class="hts-table"><summary>View as table</summary><table><thead><tr><th>Household income</th><th>By car</th><th>Walk or transit</th></tr></thead><tbody>{rows}</tbody></table></details>'
    return legend + svg + table

# =====================================================================
# HOME
# =====================================================================
wheel_items = [
    ("projects/parking.html", '<img src="assets/img2/parking-app.webp" alt="Downtown Parking Footprint app showing St. Louis">', "Spatial · AI · 50 cities", "Downtown Parking Footprint", "Web app"),
    ("projects/heatscape.html", '<video muted loop playsinline preload="metadata" poster="assets/img2/heatscape-demo.webp" src="assets/media/heatscape-preview.mp4"></video>', "Spatial · Pedestrian routing", "HeatScape", "Web app"),
    ("architecture.html#medilink", '<img src="assets/img2/cover-medilink.webp" alt="MediLink exterior render">', "Architecture · Directed research", "MediLink", "Award"),
    ("projects/dusk.html", '<img src="assets/img2/dtd-flight.webp" alt="Flight in Light globe">', "Cartography · WebGL", "Dusk Till Dawn", "Interactive"),
    ("architecture.html#convergent", '<img src="assets/img2/cover-convergent.webp" alt="Convergent Axis render">', "Architecture · Transit hub", "Convergent Axis", "Beijing"),
]
def _vt(h):
    slug = h.split("/")[-1].split(".")[0] if h.startswith("projects/") else ""
    return (' data-vt', f' data-vt-name="vt-{slug}"') if slug else ("", "")
wheel = "".join(f'<a class="w-item" href="{h}"{_vt(h)[0]}>{m}<div class="w-cap"><div><small>{k}</small><b{_vt(h)[1]}>{t}</b></div><span>{s} {ARROW}</span></div></a>' for h, m, k, t, s in wheel_items)

cities = json.load(open(SITE + "assets/data/cities-lived.json"))
pins = "".join(f'<div class="pin{" now below" if c["name"] == "Philadelphia" else ""}" style="left:{c["x"]*100:.2f}%;top:{c["y"]*100:.2f}%"><i></i><span>{c["name"]}</span></div>' for c in cities)

home = f'''
<header class="hero">
  <div class="wrap hero-grid">
    <div>
      <div class="rv">{sig("h", "", anim=True)}</div>
      <span class="label rv d1">Urban spatial analytics · Architecture</span>
      <h1 class="display"><span class="rv-line"><span class="metal">Decoding cities</span></span><span class="rv-line"><span class="metal">through <b>data</b></span></span><span class="rv-line"><span class="metal">and <b>design.</b></span></span></h1>
      <p class="lead rv d2">I'm Terry Boxuan Xu, a Master of Urban Spatial Analytics student at the University of Pennsylvania, trained first as an architect. I build web tools and analyses about how cities move, park and shade, and I still design buildings.</p>
      <div class="btns rv d3"><a class="btn solid" href="spatial.html">Spatial work {ARROW}</a><a class="btn" href="architecture.html">Architecture</a></div>
      <div class="hero-meta rv d4"><div>Now<b>MUSA, Penn · 2027</b></div><div>Before<b>B.Arch, Syracuse · 2026</b></div><div>Based in<b>Philadelphia</b></div></div>
    </div>
    <div class="wheel rv d2" aria-label="Featured projects"><div class="wheel-stage">{wheel}</div><div class="wheel-ui"></div></div>
  </div>
</header>

<section class="statement">
  <div class="wrap">
    <span class="label rv">Why both</span>
    <p class="big rv d1">I learned to design one building at a time. Now I'm learning to read the whole city with data. <em>Models can compute a city, but they can't tell which version is worth living in.</em> That judgment, taste, is what I bring from architecture.</p>
    <div class="cols rv d2">
      <div><span class="n">01</span><h4>Measure</h4><p>Open data, census, LiDAR and aerial imagery, cleaned and checked before anything is mapped.</p></div>
      <div><span class="n">02</span><h4>Model</h4><p>Routing, screening rules and machine learning, with the limits written down next to the results.</p></div>
      <div><span class="n">03</span><h4>Make it legible</h4><p>Interfaces and drawings designed so planners and the public can actually use the answer.</p></div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="sec-head"><div><span class="label rv">Work</span><h2 class="h2 rv d1">Two practices,<br>one way of seeing.</h2></div></div>
    <div class="doors">
      <a class="door panel rv" href="spatial.html"><img class="as-is" src="assets/img2/parking-door.webp" alt="" loading="lazy" style="object-position:60% 50%"><div class="in-d"><span class="label">01 · Spatial analytics</span><div><h3 class="metal">Spatial</h3><p>Web products and analyses on transportation, land use and the walking environment.</p></div><span class="arrow">{ARROW}</span></div></a>
      <a class="door panel rv d1" href="architecture.html"><img src="assets/img2/medilink-model-2.webp" alt="" loading="lazy" style="object-position:50% 30%"><div class="in-d"><span class="label">02 · Architecture</span><div><h3 class="metal">Architecture</h3><p>Five years of studio work, led by MediLink, an adaptive hospital for London.</p></div><span class="arrow">{ARROW}</span></div></a>
    </div>
  </div>
</section>

<section class="lived">
  <div class="wrap">
    <div class="sec-head"><div><span class="label rv">Cities I've lived in</span><h2 class="h2 rv d1">Five cities,<br>three continents.</h2></div><p class="rv d2">Beijing, Vancouver, Syracuse, Florence and Philadelphia. Each taught me something different about how streets, transit and public space shape a day.</p></div>
    <div class="map rv"><img src="assets/img2/cities-lived.webp" alt="Night lights of North America, Europe and East Asia with five cities marked" loading="lazy">{pins}</div>
  </div>
</section>

<section id="experience">
  <div class="wrap xp">
    <div><span class="label rv">Experience</span><h2 class="h2 rv d1" style="margin-top:22px">Experience</h2></div>
    <div class="xp-list">
      <div class="xp-row rv"><span class="when">Nov 2026 — now</span><div><h4>Marketing Team Assistant</h4><p>Graphic design for International Student &amp; Scholar Services (ISSS), International Center</p></div><span class="where">University of Pennsylvania</span></div>
      <div class="xp-row rv d1"><span class="when">Jan — May 2026</span><div><h4>Research Studio Assistant</h4><p>Studio publications, graphics and model photography for the Directed Research studio</p></div><span class="where">Syracuse Architecture</span></div>
      <div class="xp-row rv d2"><span class="when">May — Aug 2024</span><div><h4>Summer Intern</h4><p>Nursing home and hospital, hot spring hotel, geology museum and café projects; client meetings</p></div><span class="where">WAY Studio, Beijing</span></div>
      <div class="xp-row rv d3"><span class="when">2026 — 2027</span><div><h4>Master of Urban Spatial Analytics</h4><p>Weitzman School of Design</p></div><span class="where">University of Pennsylvania</span></div>
      <div class="xp-row rv d4"><span class="when">2021 — 2026</span><div><h4>Bachelor of Architecture, minor in Real Estate</h4><p>Dean's List every year · James A. Britton Memorial Award, 2026</p></div><span class="where">Syracuse University</span></div>
    </div>
  </div>
</section>

<section id="contact" class="contact">
  <div class="wrap">
    <span class="label rv">Contact</span>
    <div class="rv d1"><a class="big-mail metal" href="mailto:terryxu0515@gmail.com">terryxu0515@gmail.com</a></div>
    <div class="btns rv d2" style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn" href="https://github.com/terryboxuanxu" target="_blank" rel="noopener">GitHub {EXT}</a><a class="btn" href="resume.html">Résumé {ARROW}</a></div>
  </div>
</section>
'''
page("index.html", "Terry Boxuan Xu · Urban Spatial Analytics & Architecture",
     "Terry Boxuan Xu: urban spatial analytics (transportation, land use, data) and architecture. MUSA, University of Pennsylvania.", home, "home")

# =====================================================================
# SPATIAL
# =====================================================================
maps = [("day02", "Day 02 · Lines", "A way through Philly", "Eight bus routes with stops near Weitzman, against the SEPTA network."),
        ("day05", "Day 05 · Sight", "The view from Twin Peaks", "A terrain viewshed of San Francisco with two elevation profiles."),
        ("day04", "Day 04 · Clusters", "Coffee, in good company", "Manhattan's café clusters, with enlarged neighbourhood views."),
        ("day03", "Day 03 · Polygons", "A greener Philly", "Park and recreation land in Philadelphia, grouped by area."),
        ("day06", "Day 06 · Vintage", "Capital of a young republic", "John Hills's 1796 plan, annotated with the capital decade."),
        ("day07", "Day 07 · 10 minutes", "Philly / After Dark", "A night-palette street map of central Philadelphia."),
        ("day01", "Day 01 · Points", "Hungry in Syracuse", "Eight places to start a dinner out in Syracuse.")]
rail = "".join(f'<figure data-lb="maps" data-full="assets/img2/mapfull-{k}.webp" data-cap="{t} — {c}"><div class="im"><img src="assets/img2/map-{k}.webp" alt="{t}" loading="lazy"></div><figcaption><small>{l}</small><div>{t}</div></figcaption></figure>' for k, l, t, c in maps)
gallery = "".join(f'<figure class="rv" tabindex="0" data-lb="maps" data-full="assets/img2/mapfull-{k}.webp" data-cap="{t}: {c}"><img src="assets/img2/map-{k}.webp" alt="{t}" loading="lazy"><figcaption><small>{l}</small><div>{t}</div></figcaption></figure>' for k, l, t, c in sorted(maps, key=lambda m: m[0]))
gallery += '<a class="gal-more rv" href="#dusk"><small>Days 17 &amp; 22</small><div>The interactive maps are Dusk Till Dawn, above</div><span>Light / Dark · Flight in Light ↑</span></a>'

def pv(poster, clip, alt):
    """Poster image that plays a short muted clip on hover (or in view on touch screens)."""
    return f'<span class="pv"><img src="assets/img2/{poster}" alt="{alt}" loading="lazy"><video muted loop playsinline preload="none" data-src="assets/media/{clip}"></video><span class="pv-hint">Preview</span></span>'

spatial = f'''
<header class="page-hero">
  <div class="wrap">
    <span class="label rv">01 · Spatial analytics</span>
    <h1 class="display"><span class="rv-line"><span class="metal">Tools for reading</span></span><span class="rv-line"><span class="metal">the <b>city.</b></span></span></h1>
    <p class="lead rv d2">Web products and analyses I built at Penn on transportation, land use and the walking environment. Each one is a working tool or a finished analysis, not just a figure.</p>
  </div>
</header>

<section class="cover-wrap" data-tags="landuse data transport">
  <div class="wrap">
    <div class="cover-feature panel rv" data-pv-host>
      <div class="cf-in">
        <span class="label">01 · Featured · Web app</span>
        <h2 class="metal" id="cover-title" data-vt-name="vt-parking">Downtown Parking Footprint</h2>
        <p>How much of America's downtowns is surface parking, lot by lot, and which lots could become something else. Measured in 50 cities, screened lot by lot, with an AI model that finds lots missing from the map.</p>
        <div class="cf-stats"><span><b>50</b>downtowns</span><span><b>13,346</b>lots measured</span><span><b>534</b>found by AI</span></div>
        <div class="btns"><a class="btn solid" href="projects/parking.html" data-vt="#cover-title">Open case study {ARROW}</a><a class="btn" href="projects/parking.html#demo">Watch the demo</a><a class="btn ghost" href="https://terryboxuanxu.github.io/downtown-parking-footprint/" target="_blank" rel="noopener">Open the app {EXT}</a></div>
      </div>
      <a class="cf-shot" href="projects/parking.html#demo" aria-label="Watch the Downtown Parking Footprint demo">{browser("terryboxuanxu.github.io/downtown-parking-footprint", pv("parking-app.webp", "parking-preview.mp4", "The Downtown Parking Footprint app showing St. Louis: 17.9% of downtown land is mapped surface parking"))}</a>
    </div>
  </div>
</section>

<div class="wrap">
  <div class="filter-bar">
    <div class="seg" role="tablist" aria-label="Filter by topic"><span class="pill"></span>
      <button class="on" data-f="all">All</button><button data-f="transport">Transportation</button><button data-f="landuse">Planning &amp; land use</button><button data-f="data">Data &amp; AI</button><button data-f="carto">Cartography</button>
    </div>
    <span class="count"></span>
  </div>

  <!-- 02 HeatScape -->
  <article class="show" id="heatscape" data-tags="transport data">
    <div class="show-head">
      <span class="idx rv">02</span>
      <div><h2 class="metal rv d1" id="t-heatscape" data-vt-name="vt-heatscape">HeatScape</h2><p class="rv d2">A walking-route planner that compares routes by minutes in direct sun. Building heights and tree crowns come from USGS LiDAR; a time-aware router picks the shadier way in summer and the sunnier one in winter, across thirty U.S. city centres.</p><div class="chips rv d3" style="margin-top:16px"><span class="chip">OSMnx</span><span class="chip">LiDAR · 3DEP</span><span class="chip">scikit-learn</span><span class="chip">Web Workers</span><span class="chip">MUSA 5500 · Solo</span></div></div>
      <div class="act rv d2"><a class="btn solid" href="projects/heatscape.html" data-vt="#t-heatscape">Case study {ARROW}</a><a class="btn" href="https://terryboxuanxu.github.io/Geospatial-Heatscape/dist/" target="_blank" rel="noopener">Open the app {EXT}</a></div>
    </div>
    <div class="show-grid">
      <a class="rv" href="projects/heatscape.html#demo" data-pv-host aria-label="Watch the HeatScape demo">{browser("terryboxuanxu.github.io/Geospatial-Heatscape", pv("heatscape-demo.webp", "heatscape-preview.mp4", "HeatScape comparing the shortest and the shadiest walk from Union Station to Cloud Gate in Chicago"))}</a>
      <div class="show-side">
        <div class="shot rv d1" data-lb="heat" data-full="assets/img2/heat-routes.webp" data-cap="Chicago, 3 PM in July: the shortest (orange) and the shadiest (green) walk from Union Station to Cloud Gate"><img src="assets/img2/heat-routes.webp" alt="Shortest and shadiest routes in Chicago" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
        <div class="shot rv d2" data-lb="heat" data-full="assets/img2/heat-winter.webp" data-cap="The same trip in January: the sunniest route"><img src="assets/img2/heat-winter.webp" alt="HeatScape in winter mode" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
      </div>
    </div>
    <div class="stats rv"><div><b data-count="30">30</b><span>U.S. city centres</span></div><div><b>2 m</b><span>shade grid</span></div><div><b data-count="15">15</b><span>minute sun steps</span></div><div><b>0</b><span>servers: runs in the browser</span></div></div>
  </article>

  <!-- 03 Dusk Till Dawn -->
  <article class="show" id="dusk" data-tags="carto data">
    <div class="show-head">
      <span class="idx rv">03</span>
      <div><h2 class="metal rv d1" id="t-dusk" data-vt-name="vt-dusk">Dusk Till Dawn</h2><p class="rv d2">Two interactive WebGL maps about light. <b>Light / Dark</b> follows the terminator and NASA Black Marble city lights across North America, Europe and East Asia; <b>Flight in Light</b> flies any nonstop route on a globe that unfolds into flat projections as daylight moves along it.</p><div class="chips rv d3" style="margin-top:16px"><span class="chip">WebGL</span><span class="chip">NASA Black Marble</span><span class="chip">Map projections</span><span class="chip">30 Day Map Challenge</span></div></div>
      <div class="act rv d2"><a class="btn solid" href="projects/dusk.html" data-vt="#t-dusk">Case study {ARROW}</a><a class="btn" href="https://terryboxuanxu.github.io/30DayMapChallenge2026/travel/earth/index.html" target="_blank" rel="noopener">Open it {EXT}</a></div>
    </div>
    <div class="show-grid two">
      <a class="rv" href="projects/dusk.html#demo" data-pv-host aria-label="Watch the Light / Dark demo">{browser("30DayMapChallenge2026 · Light / Dark", pv("dtd-night.webp", "dusk-lightdark-preview.mp4", "City lights across North America at night"))}</a>
      <a class="rv d1" href="projects/dusk.html#demo" data-pv-host aria-label="Watch the Flight in Light demo">{browser("30DayMapChallenge2026 · Flight in Light", pv("dtd-flight.webp", "dusk-flight-preview.mp4", "New York to Tokyo flight on a globe"))}</a>
    </div>
  </article>

  <!-- 04 Map challenge -->
  <article class="show" id="maps" data-tags="carto">
    <div class="show-head">
      <span class="idx rv">04</span>
      <div><h2 class="metal rv d1">30 Day Map Challenge</h2><p class="rv d2">The 2026 #30DayMapChallenge with the MUSA community: static maps in R with ggplot2 and sf, plus the interactive Dusk Till Dawn pages. A practice in finishing: every map has a question, a palette and a title.</p></div>
      <div class="act rv d2"><a class="btn" href="https://github.com/terryboxuanxu/30DayMapChallenge2026" target="_blank" rel="noopener">All maps and code {EXT}</a></div>
    </div>
    <div class="gallery">{gallery}</div>
  </article>

  <!-- Coursework archive (collapsed) -->
  <details class="more-work archive" id="courses" data-tags="transport landuse data" data-tally="no">
    <summary><h3>Coursework archive</h3><span class="pm"><svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 3v10M3 8h10"/></svg></span></summary>
    <div class="archive-in">
    <p class="muted" style="margin:0 0 30px;max-width:44em">Shorter analyses from Penn courses. Each card states the question and the answer.</p>
    <div class="course-head rv" data-tags="landuse data" data-tally="no"><div><h3>MUSA 5080 · Public Policy Analytics</h3><p>Fall 2026 · R, tidycensus, sf · solo except the Chicago model (team)</p></div></div>
    <div class="show-grid" data-tags="landuse data" data-tally="no" style="margin-bottom:22px">
      <div class="rv">{browser("terryboxuanxu.github.io/MUSA-5080-portfolio", '<a href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/" target="_blank" rel="noopener"><img src="assets/img2/ui-musa.webp" alt="MUSA 5080 course portfolio site" loading="lazy"></a>')}</div>
      <div class="note panel rv d1"><div class="bd"><small>About the course site</small><h4>A Quarto site of weekly notes and four policy analyses</h4><p>Built and published with Quarto on GitHub Pages. The cards below are the analyses I'd point a planner to first.</p><a class="more" href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/" target="_blank" rel="noopener">Visit the site</a></div></div>
    </div>
    <div class="notes" data-tags="landuse data" data-tally="no">
      <a class="note panel rv" href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/assignments/assignment3.html" target="_blank" rel="noopener"><div class="im light"><img src="assets/img2/musa-poverty.webp" alt="" loading="lazy"></div><div class="bd"><small>Verify the claim</small><h4>Did poverty really change in Philadelphia's tracts?</h4><p>Rebuilt a news story's data from ACS 2006–10 and 2013–17. At 90% confidence, 313 of 376 tracts show no detectable change.</p><span class="more">Read the analysis</span></div></a>
      <a class="note panel rv d1" href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/assignments/assignment5.html" target="_blank" rel="noopener"><div class="im light"><img src="assets/img2/musa-chicago.webp" alt="" loading="lazy"></div><div class="bd"><small>Prediction · team</small><h4>What predicts a Chicago house price?</h4><p>Location and crime features with a north/south term and 10-fold cross-validation, checked for errors across neighbourhoods.</p><span class="more">Read the analysis</span></div></a>
      <a class="note panel rv d2" href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/assignments/assignment6.html" target="_blank" rel="noopener"><div class="im light"><img src="assets/img2/musa-parole.webp" alt="" loading="lazy"></div><div class="bd"><small>Algorithmic fairness</small><h4>Is a parole risk model fair if it ignores race?</h4><p>Leaving race out did not equalise errors. I compare thresholds for supervision versus reentry services.</p><span class="more">Read the analysis</span></div></a>
    </div>
    <div style="height:56px"></div>
    <div class="course-head rv" data-tags="transport data" data-tally="no"><div><h3>CPLN 5500 · Introduction to Transportation Planning</h3><p>Fall 2026 · Prof. Erick Guerra · with Yogi Patnaik</p></div></div>
    <div class="hts-grid" data-tags="transport data" data-tally="no" style="margin-bottom:56px">
      <div class="panel hts-chart rv">{hts_chart()}</div>
      <div class="note panel rv d1"><div class="bd"><small>Household travel survey · R · team</small><h4>Who drives, and who walks?</h4><p>A weighted analysis of the DVRPC household travel survey for the Philadelphia region, joining the household, person and trip tables. Below $10,000 a year, 28% of trips are by car and about two in three are on foot or by transit. From $50,000 up, cars carry more than 80%.</p>
        <div class="hts-stats"><div><b>5.6M</b><span>residents represented</span></div><div><b>75 min</b><span>of travel per person per day</span></div><div><b>0.9%</b><span>of trips by bike</span></div></div></div></div>
    </div>
    </div>
  </details>
</div>

<div class="lb" role="dialog" aria-modal="true"><div class="lb-top"><button class="ib lb-close" aria-label="Close"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3l10 10M13 3L3 13"/></svg></button></div><button class="ib lb-nav p" aria-label="Previous"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M10 3L5 8l5 5"/></svg></button><img alt=""><button class="ib lb-nav n" aria-label="Next"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 3l5 5-5 5"/></svg></button><div class="lb-cap"></div></div>
'''
page("spatial.html", "Spatial Analytics · Terry Boxuan Xu",
     "Web products and analyses on transportation, land use and the walking environment: Downtown Parking Footprint, HeatScape, Dusk Till Dawn, map challenge and coursework.", spatial, "spatial")

# =====================================================================
# ARCHITECTURE
# =====================================================================
books = {
    "medilink": dict(ar=1.6, n=15, title="MediLink", sub="Care in Motion · 2026"),
    "convergent": dict(n=6, title="Convergent Axis", sub="Xizhimen, Beijing · 2025"),
    "btw": dict(n=7, title="Between the Woods", sub="Akwesasne, NY · 2025"),
    "negotiated": dict(n=5, title="A Negotiated Landscape", sub="Valenzuela, Manila · 2023"),
    "seed": dict(n=4, title="Aquatic Seed Library", sub="Sarajevo · 2024"),
    "primavera": dict(n=6, title="Primavera della Costa Sussurrante", sub="Arborea, Sardinia · 2024"),
    "survey": dict(n=1, title="Survey of Italian Architecture", sub="Florence program · 2024"),
    "way-future": dict(n=2, title="Future City Study", sub="WAY Studio · 2024"),
    "way-changzhi": dict(n=2, title="Changzhi Nursing Home", sub="WAY Studio · 2024"),
    "way-hotspring": dict(n=3, title="Hot Spring Hotel", sub="WAY Studio · 2024"),
}
for v in books.values(): v["sub"] = " · " + v["sub"].split(" · ", 1)[0] + " · " + v["sub"].split(" · ", 1)[1] if " · " in v["sub"] else v["sub"]

def acard(k, small, title, d=""):
    return f'<button class="a-card panel rv {d}" data-book="{k}"><div class="im"><img src="assets/img2/cover-{k}.webp" alt="{title}" loading="lazy"></div><div class="bd"><div><small>{small}</small><h4>{title}</h4></div><span class="pages">{books[k]["n"]:02d} spreads</span></div></button>'

arch = f'''
<header class="page-hero">
  <div class="wrap">
    <span class="label rv">02 · Architecture</span>
    <h1 class="display"><span class="rv-line"><span class="metal">Buildings as</span></span><span class="rv-line"><span class="metal"><b>systems.</b></span></span></h1>
    <p class="lead rv d2">Selected work from five years of architecture at Syracuse and a summer at WAY Studio in Beijing. Open a project to page through it: drag the page, click its edge or use the arrow keys, and double-click to zoom in.</p>
  </div>
</header>

<div class="wrap" style="padding-bottom:120px">
  <article class="arch-feature panel rv" id="medilink" data-book="medilink">
    <div class="im"><img src="assets/img2/cover-medilink.webp" alt="MediLink exterior render, Paddington"></div>
    <div class="bd">
      <span class="num">01 · Directed Research · Spring 2026</span>
      <h3 class="metal">MediLink</h3>
      <p class="sub">Care in Motion · St Mary's Hospital, Paddington, London</p>
      <div class="award">James A. Britton Memorial Award · Citation for Excellence in Design Research</div>
      <p>St Mary's Hospital reframed as a Program Bank: a permanent structure that stores, deploys and redistributes mobile healthcare pods, so capacity can move to where it is needed across Paddington.</p>
      <div class="meta">With Adam Zhao and Andrew Zheng<br>Instructor: Dr. Daekwon Park<br>In collaboration with HOK<br>Research, site analysis, pod system, drawings, physical models</div>
      <span class="btn solid open">Open project · 15 pages {ARROW}</span>
    </div>
  </article>

  <article class="arch-feature panel rv" id="convergent" data-book="convergent">
    <div class="im"><img src="assets/img2/cover-convergent.webp" alt="Convergent Axis render"></div>
    <div class="bd">
      <span class="num">02 · Urban design · Jul–Nov 2025</span>
      <h3 class="metal">Convergent Axis</h3>
      <p class="sub">Xizhimen transit hub, Beijing</p>
      <p>Xizhimen links three subway lines and Beijing North Railway Station through a tangle of elevated bridges. The project reorganises transfers and pedestrian routes between the station, the mall and the subway: architecture as a transportation problem.</p>
      <div class="meta">With Rulin “Bob” Ye and Yingxuan “Louise” Liu</div>
      <span class="btn solid open">Open project · 06 spreads {ARROW}</span>
    </div>
  </article>

  <div class="arch-grid" style="margin-top:24px">
    {acard("btw", "ARC 409 · Spring 2025 · Akwesasne, NY", "Between the Woods")}
    {acard("negotiated", "ARC 208 · Spring 2023 · Manila", "A Negotiated Landscape", "d1")}
  </div>

  <details class="more-work">
    <summary><h3>More work</h3><span class="pm"><svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 3v10M3 8h10"/></svg></span></summary>
    <div class="arch-grid three">
      {acard("seed", "ARC 407 · Spring 2024 · Sarajevo", "Aquatic Seed Library")}
      {acard("primavera", "ARC 408 · Fall 2024 · Arborea", "Primavera della Costa")}
      {acard("survey", "Florence program · Fall 2024", "Survey of Italian Architecture")}
      {acard("way-future", "WAY Studio · Venice installation", "Future City Study")}
      {acard("way-changzhi", "WAY Studio · Healthcare", "Changzhi Nursing Home")}
      {acard("way-hotspring", "WAY Studio · Resort", "Hot Spring Hotel")}
    </div>
  </details>
</div>

<div class="book" role="dialog" aria-modal="true" aria-label="Project viewer">
  <div class="book-top"><div class="t"></div><div class="r"><span class="cnt"></span><button class="ib b-full" aria-label="Full screen" hidden><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M2.5 6V2.5H6M10 2.5h3.5V6M13.5 10v3.5H10M6 13.5H2.5V10"/></svg></button><button class="ib b-zoom" aria-label="Zoom"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5L14 14M7 5v4M5 7h4"/></svg></button><button class="ib b-close" aria-label="Close"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3l10 10M13 3L3 13"/></svg></button></div></div>
  <div class="stage"><div class="spread"><div class="pg"></div><div class="hot l" title="Previous"></div><div class="hot r" title="Next"></div></div></div>
  <div class="hint">Drag or ← → to turn · double-click to zoom</div>
  <div class="book-bottom"></div>
</div>
<div class="zoom"><div class="z-ui"><button class="ib z-out" aria-label="Zoom out"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 8h8"/></svg></button><button class="ib z-in" aria-label="Zoom in"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 4v8M4 8h8"/></svg></button><button class="ib z-close" aria-label="Close zoom"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3l10 10M13 3L3 13"/></svg></button></div><img alt="Full resolution spread"><div class="z-hint">Scroll to zoom · drag to move</div></div>
<script>window.BOOKS = {json.dumps(books)};</script>
'''
page("architecture.html", "Architecture · Terry Boxuan Xu",
     "Architecture portfolio of Terry Boxuan Xu: MediLink, Convergent Axis and studio work from Syracuse University and WAY Studio.", arch, "arch", plans=True)

# =====================================================================
# TOOLS (skills x projects matrix)
# =====================================================================
cols = ["Parking", "HeatScape", "Dusk Till Dawn", "Map Challenge", "Policy Analytics", "Travel Survey", "MediLink", "Studios"]
rows = [
    ("Analysis", None),
    ("Python", "pandas, GeoPandas", [1, 1, 0, 0, 0, 0, 0, 0]),
    ("R", "tidyverse, sf, tidycensus", [0, 0, 0, 1, 1, 1, 0, 0]),
    ("Spatial statistics", "MOE, confidence tests", [0, 0, 0, 0, 1, 0, 0, 0]),
    ("Machine learning", "U-Net, random forest, logistic", [1, 1, 0, 0, 1, 0, 0, 0]),
    ("Network routing", "OSMnx, Dijkstra", [0, 1, 0, 0, 0, 0, 0, 0]),
    ("Survey weighting", "expansion weights, table joins", [0, 0, 0, 0, 0, 1, 0, 0]),
    ("Data sources", None),
    ("Census · ACS · LODES", "", [1, 0, 0, 0, 1, 0, 0, 0]),
    ("OpenStreetMap", "", [1, 1, 0, 1, 0, 0, 0, 0]),
    ("LiDAR · imagery", "USGS 3DEP, NAIP, Black Marble", [1, 1, 1, 0, 0, 0, 0, 0]),
    ("Travel surveys", "DVRPC household travel survey", [0, 0, 0, 0, 0, 1, 0, 0]),
    ("Communication", None),
    ("Web mapping", "MapLibre, WebGL, Leaflet", [1, 1, 1, 0, 0, 0, 0, 0]),
    ("Cartography", "ggplot2, ArcGIS", [1, 0, 1, 1, 1, 0, 0, 0]),
    ("Quarto · GitHub Pages", "", [1, 1, 1, 1, 1, 0, 0, 0]),
    ("Design", None),
    ("Rhino · Grasshopper · Revit", "", [0, 0, 0, 0, 0, 0, 1, 1]),
    ("Rendering", "Enscape, Twinmotion, Unreal", [0, 0, 0, 0, 0, 0, 1, 1]),
    ("Adobe CC", "Photoshop, Illustrator, InDesign", [1, 0, 0, 1, 0, 0, 1, 1]),
    ("Model making", "laser cutting, 3D printing", [0, 0, 0, 0, 0, 0, 1, 1]),
]
thead = "<tr><th></th>" + "".join(f"<th><span>{c}</span></th>" for c in cols) + "</tr>"
tb = ""
for r in rows:
    if r[1] is None: tb += f'<tr class="grp"><th colspan="{len(cols)+1}">{r[0]}</th></tr>'; continue
    n, s, v = r
    tb += f'<tr><th>{n}{f"<small>{s}</small>" if s else ""}</th>' + "".join(f"<td>{'<i></i>' if x else ''}</td>" for x in v) + "</tr>"
tools = f'''
<header class="page-hero">
  <div class="wrap">
    <span class="label rv">Methods &amp; tools</span>
    <h1 class="display"><span class="rv-line"><span class="metal">Every skill,</span></span><span class="rv-line"><span class="metal">with <b>proof.</b></span></span></h1>
    <p class="lead rv d2">Which methods and tools I used in which project. A dot means the project actually depends on it.</p>
  </div>
</header>
<div class="wrap" style="padding-bottom:120px">
  <div class="matrix-wrap rv"><table class="matrix"><thead>{thead}</thead><tbody>{tb}</tbody></table></div>
  <p class="muted rv" style="font-size:13px;margin-top:18px">Languages: Mandarin (native), English (fluent), Italian (elementary).</p>
</div>
'''
page("tools.html", "Methods & Tools · Terry Boxuan Xu", "Skills and tools mapped to the projects that use them.", tools, "tools", plans=False)

# =====================================================================
# RESUME
# =====================================================================
def item(title, org, when, bullets=()):
    b = "".join(f"<li>{x}</li>" for x in bullets)
    return f'<div class="cv-item"><div class="top"><h4>{title}</h4><span class="when">{when}</span></div><div class="org">{org}</div>{f"<ul>{b}</ul>" if b else ""}</div>'
resume = f'''
<header class="page-hero">
  <div class="wrap cv-head">
    <div><span class="label rv">Résumé</span><h1 class="display" style="font-size:clamp(44px,6vw,84px)"><span class="rv-line"><span class="metal">Terry Boxuan Xu</span></span></h1>
    <p class="lead rv d2" style="margin:0">terryxu0515@gmail.com · Philadelphia, PA · <a href="https://github.com/terryboxuanxu" style="border-bottom:1px solid var(--dim)">github.com/terryboxuanxu</a></p></div>
    <button class="btn no-print rv d2" onclick="print()">Save as PDF {ARROW}</button>
  </div>
</header>
<div class="wrap" style="padding-bottom:120px">
  <div class="cv">
    <h3>Profile</h3><div class="cv-items"><p style="margin:0;color:var(--text-2);max-width:46em">Urban spatial analytics student with an architecture background. I build spatial analyses and web tools on transportation, land use and the walking environment, and communicate them with a designer's care for drawings and interfaces.</p></div>

    <h3>Spatial projects</h3><div class="cv-items">
      {item("Downtown Parking Footprint", "Web app · Python, U-Net (TensorFlow.js), MapLibre · solo", "Fall 2026", ["Measured surface parking in 50 U.S. downtowns with one job-density boundary rule: 13,346 lots, 5,407 acres.", "Screened each lot on size, core distance, transit access and surrounding density.", "Trained a U-Net on NAIP imagery (held-out IoU 0.32 vs 0.08 baseline) to find lots missing from OpenStreetMap; after eight rounds of human review, 534 lots (647 acres) were confirmed."])}
      {item("HeatScape", "Web app · OSMnx, USGS LiDAR, scikit-learn · MUSA 5500 · solo", "Fall 2026", ["Walking routes compared by minutes in direct sun across 30 U.S. city centres, on a 2 m shade grid every 15 minutes.", "Building heights from LiDAR, with missing heights predicted by a cross-validated random forest; routing runs in the browser."])}
      {item("Household travel survey analysis", "CPLN 5500 · R · with Yogi Patnaik", "Fall 2026", ["Weighted analysis of the DVRPC household travel survey: daily travel time, bicycle share and mode choice by household income."])}
      {item("Public policy analytics", "MUSA 5080 · R, tidycensus, sf", "Fall 2026", ["ACS reliability, poverty-change verification with confidence tests, house price prediction (team), and fairness of a parole risk model."])}
    </div>

    <h3>Experience</h3><div class="cv-items">
      {item("Marketing Team Assistant", "International Student &amp; Scholar Services (ISSS), University of Pennsylvania", "Nov 2026 — present", ["Graphic design for the International Center's marketing team."])}
      {item("Research Studio Assistant", "Directed Research, Syracuse University School of Architecture", "Jan — May 2026", ["Produced and coordinated studio publications; edited visual and graphic content.", "Photographed models, drawings and studio process for documentation."])}
      {item("Summer Intern", "WAY Studio, architecture &amp; interior design, Beijing", "May — Aug 2024", ["Worked on a nursing home and hospital, a hot spring hotel, a geology museum and a café at several stages.", "Joined client meetings and coordinated with consultants on revisions."])}
    </div>

    <h3>Education</h3><div class="cv-items">
      {item("Master of Urban Spatial Analytics", "University of Pennsylvania, Weitzman School of Design", "2026 — 2027")}
      {item("Bachelor of Architecture · Minor in Real Estate", "Syracuse University, School of Architecture · Whitman School of Management", "2021 — 2026", ["Florence Architecture Program, Fall 2024."])}
    </div>

    <h3>Selected design</h3><div class="cv-items">
      {item("MediLink · Fifth-Year Directed Research", "St Mary's Hospital, London · with Adam Zhao and Andrew Zheng · instructor Dr. Daekwon Park · in collaboration with HOK", "Spring 2026")}
      {item("Convergent Axis", "Xizhimen transit hub, Beijing · urban design", "2025")}
    </div>

    <h3>Honours</h3><div class="cv-items">
      {item("James A. Britton Memorial Award, Citation for Excellence in Design Research", "Syracuse University", "2026")}
      {item("School of Architecture Dean's List", "Syracuse University", "2021 — 2026")}
      {item("Invest in Success Scholarship", "Syracuse University", "2020 — 2026")}
    </div>

    <h3>Skills</h3><div class="cv-items">
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Data &amp; spatial</b> · Python (GeoPandas, OSMnx, scikit-learn), R (tidyverse, sf, tidycensus), ArcGIS, LiDAR, census and travel survey data</div></div>
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Web &amp; mapping</b> · MapLibre, WebGL, HTML/CSS/JS, Quarto, GitHub Pages</div></div>
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Design</b> · Rhino, Grasshopper, Revit, Enscape, Twinmotion, Unreal, Adobe CC, model making</div></div>
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Languages</b> · Mandarin (native), English (fluent), Italian (elementary)</div></div>
    </div>
  </div>
</div>
'''
page("resume.html", "Résumé · Terry Boxuan Xu", "Résumé of Terry Boxuan Xu, urban spatial analytics and architecture.", resume, "resume", plans=False)

# =====================================================================
# CASE STUDIES
# =====================================================================
PLAY = '<svg viewBox="0 0 12 12"><path d="M3 1.5v9l7.5-4.5z" fill="currentColor"/></svg>'

def case(slug, name, lead, nums, meta, app, demo, live, toc, body, nxt):
    """Product case study: hero over the app itself, a guided demo (sticky video that follows the steps),
    the live app on demand, then the written case with a table of contents."""
    path = f"projects/{slug}.html"
    steps = json.load(open(SITE + f"tools/demo-steps/{slug}.json"))["steps"]
    m = "".join(f"<span>{k}<b>{v}</b></span>" for k, v in meta)
    n = "".join(f"<div><b>{v}</b><span>{l}</span></div>" for v, l in nums)
    st = "".join(f'<li data-at="{x["at"]}"><span class="n">{x["n"]}</span><h3>{x["text"]}</h3><p>{demo["notes"][i]}</p></li>' for i, x in enumerate(steps))
    t = "".join(f'<a href="#{i}">{l}</a>' for i, l in toc)
    live_html = ""
    if live:
        live_html = f'''
<section class="cx-live" id="live"><div class="wrap">
  <div class="sec-head"><div><span class="label rv">Try it live</span><h2 class="h2 rv d1">The real thing,<br>right here.</h2></div><p class="rv d2">{live["note"]}</p></div>
  <div class="browser rv"><div class="bar"><i></i><i></i><i></i><span class="url">{live["url"]}</span></div>
    <button class="cx-load" data-embed="{app}" style="background-image:url(../assets/img2/{demo["poster"]})"><div><span class="btn solid">Load the live app here {ARROW}</span><small>{live["size"]}</small></div></button></div>
</div></section>'''
    b = f'''
<header class="cx-hero">
  <div class="cx-bg"><img src="../assets/img2/{demo.get("hero", demo["poster"])}" alt=""></div>
  <div class="wrap">
    <a class="label rv" href="../spatial.html">← Spatial work</a>
    <h1 class="metal" style="view-transition-name:vt-{slug}">{name}</h1>
    <p class="lead rv d1">{lead}</p>
    <div class="cx-nums rv d2">{n}</div>
    <div class="btns rv d3"><a class="btn solid" href="{app}" target="_blank" rel="noopener">Open the live app {EXT}</a><a class="btn" href="#demo">Watch the demo ↓</a></div>
    <div class="cx-meta rv d4">{m}</div>
  </div>
</header>

<section class="cx-demo" id="demo"><div class="wrap">
  <div class="sec-head"><div><span class="label rv">Guided demo</span><h2 class="h2 rv d1">See it work.</h2></div><p class="rv d2">Scroll through the steps and the recording follows; click a step to replay it, or play the whole demo. Recorded in the live app.</p></div>
  <div class="cx-scrolly">
    <ol class="cx-steps">{st}</ol>
    <div class="cx-stage"><div class="browser"><div class="bar"><i></i><i></i><i></i><span class="url">{demo["url"]}</span></div>
      <video muted playsinline preload="metadata" poster="../assets/img2/{demo["poster"]}" src="../assets/media/{demo["video"]}"></video>
      <div class="cx-ctl"><button class="play" type="button" aria-label="Play the demo">{PLAY}</button><span class="cap"></span><div class="bar" role="presentation"><i></i></div><span class="t">0:00</span></div></div></div>
  </div>
</div></section>
{live_html}
<div class="wrap"><div class="case-body"><aside class="toc">{t}</aside><article class="prose">{body}</article></div>
<a class="next-case" href="{nxt[0]}" data-vt><div><small>Next</small><b class="metal" data-vt-name="vt-{nxt[0].split('/')[-1].split('.')[0]}">{nxt[1]}</b></div><span class="ib">{ARROW}</span></a></div>
'''
    page(path, f"{name} · Terry Boxuan Xu", lead, b, "spatial", plans=False)

parking_body = f'''
<h2 id="question"><span class="k">01</span>Question</h2>
<p>How much downtown land do U.S. cities give to surface parking, measured the same way everywhere, and which individual lots look like candidates for something else?</p>

<h2 id="data"><span class="k">02</span>Data</h2>
<ul><li><strong>OpenStreetMap</strong> surface parking lots and parking structures, fetched November 2026.</li><li><strong>LEHD LODES 8</strong> workplace jobs (2023) to define downtown.</li><li><strong>USDA NAIP</strong> aerial imagery for the AI model.</li></ul>

<h2 id="method"><span class="k">03</span>Method</h2>
<div class="flow"><div><small>Step 1</small><b>Downtown boundary</b><span>Jobs on a 250 m grid; densest cluster ≥ 25 jobs/acre near city hall</span></div><div><small>Step 2</small><b>Measure</b><span>Clip OSM lots; area and share of downtown land</span></div><div><small>Step 3</small><b>Screen</b><span>Size, core distance, transit, surrounding coverage</span></div><div><small>Step 4</small><b>Find missing lots</b><span>U-Net on NAIP, then human review</span></div></div>
<p>"Downtown" means different things in different cities, so I used one rule everywhere instead of official boundaries. Each lot is then checked against four criteria, each with its own slider in the app: size, distance to the downtown core, a transit stop nearby, and surrounding building coverage above the downtown median.</p>

<h2 id="findings"><span class="k">04</span>Findings</h2>
<div class="stats" style="margin-top:0"><div><b data-count="13346">13,346</b><span>lots mapped</span></div><div><b data-count="5407">5,407</b><span>acres of surface parking</span></div><div><b>20%</b><span>of downtown Albuquerque</span></div><div><b>3.3</b><span>acres per 1,000 jobs, St. Louis</span></div></div>
<p>The highest shares are in mid-sized downtowns: Albuquerque (20%), Birmingham (19%), St. Louis (18%), Buffalo (16%) and Indianapolis (15%). With the default checks on, 98 lots across the 50 downtowns pass all four.</p>
<p>OpenStreetMap undercounts parking in some cities, so these are lower bounds. A U-Net with a MobileNet encoder, run on NAIP imagery in the browser, proposes lots that are missing from the map. Over eight rounds of review a person accepted, corrected or rejected each proposal: <strong>534 lots (647 acres)</strong> were confirmed. They are drawn dashed and reported as a separate figure, never mixed into the measured share.</p>
<figure class="fig" data-lb="pk" data-full="../assets/img2/parking-review-rounds.webp" data-cap="Model outlines in round 7 (orange) and the accepted outlines in round 8 (blue), from the app's review set"><img src="../assets/img2/parking-review-rounds.webp" alt="Aerial images of four lots with the model's outline in round 7 and the accepted outline in round 8" loading="lazy"><figcaption>From the app's review set: the model's outline in round 7 (orange) and the accepted one in round 8 (blue).</figcaption></figure>

<h2 id="planning"><span class="k">05</span>What it means for planning</h2>
<p>Surface parking is the cheapest land to change downtown: it has no buildings to demolish and often sits next to transit. A consistent, lot-level inventory lets a city compare itself to peers, target parking reform where it matters, and shortlist sites for housing or open space, while the screen keeps the claims modest: these are candidates, not recommendations, until zoning and ownership are checked.</p>

<h2 id="role"><span class="k">06</span>My role &amp; tools</h2>
<p>Solo project: question, data pipeline, model, web app and writing. Python, GeoPandas, TensorFlow.js, MapLibre GL, GitHub Pages.</p>
<div class="callout">Limits: OSM figures are lower bounds; AI-found lots count only after a person confirms them; zoning and ownership are not verified.</div>
<div class="lb" role="dialog" aria-modal="true"><div class="lb-top"><button class="ib lb-close" aria-label="Close"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3l10 10M13 3L3 13"/></svg></button></div><button class="ib lb-nav p" aria-label="Previous"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M10 3L5 8l5 5"/></svg></button><img alt=""><button class="ib lb-nav n" aria-label="Next"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 3l5 5-5 5"/></svg></button><div class="lb-cap"></div></div>
'''
case("parking", "Downtown Parking Footprint",
     "Surface parking in 50 U.S. downtowns, measured lot by lot, screened for redevelopment, and checked with an AI model for lots missing from the map.",
     [("50", "downtowns, one boundary rule"), ("13,346", "surface lots measured"), ("534", "missing lots found by AI, confirmed by a person")],
     [("Year", "Fall 2026"), ("Type", "Web app · course final"), ("Role", "Solo"), ("Stack", "Python · TensorFlow.js · MapLibre")],
     "https://terryboxuanxu.github.io/downtown-parking-footprint/",
     dict(video="parking-demo.mp4", poster="parking-demo.webp", url="terryboxuanxu.github.io/downtown-parking-footprint",
          notes=["The intro states the question with one finding, picked at random from the 50 downtowns.",
                 "Every city uses the same job-density rule for downtown, so the shares compare fairly. Search jumps to any city.",
                 "373 lots and 204.5 acres: third of 50, and 3.3 acres of parking for every 1,000 downtown jobs.",
                 "Only 23 of the 373 lots are larger than 2 acres, yet together they cover 62 acres.",
                 "A U-Net on aerial imagery proposed lots missing from OpenStreetMap; a person checked each one. St. Louis gains 7 lots, 5.7 acres.",
                 "Four checks, each with a slider. Relax the size rule and the map and the count of passing lots update together.",
                 "Area, distance to the core, the nearest stop and every check, e.g. City Hall Municipal Parking Lot: 3.17 acres, passes 4 of 4.",
                 "The ranking and the map return to all 50 downtowns."]),
     dict(url="terryboxuanxu.github.io/downtown-parking-footprint", note="The full app runs inside this page: all 50 cities, the screening sliders and the lot cards. Each city's lots load when you open it.", size="Loads each city on demand · best on a laptop"),
     [("question", "Question"), ("data", "Data"), ("method", "Method"), ("findings", "Findings"), ("planning", "For planning"), ("role", "Role &amp; tools")],
     parking_body, ("heatscape.html", "HeatScape"))

heat_body = f'''
<h2 id="question"><span class="k">01</span>Question</h2>
<p>When you walk across a downtown in July, or in January, how much of the trip is in direct sun, and is there a better route that costs only a minute or two?</p>

<h2 id="data"><span class="k">02</span>Data</h2>
<ul><li><strong>OpenStreetMap</strong> walking network via OSMnx, offset to both sidewalks.</li><li><strong>USGS 3DEP LiDAR</strong> gridded at 2 m into building and tree-canopy heights.</li><li>Official neighbourhood boundaries clipped to land with Census places.</li></ul>

<h2 id="method"><span class="k">03</span>Method</h2>
<div class="flow"><div><small>Step 1</small><b>Network</b><span>OSM walks, split into two sidewalks</span></div><div><small>Step 2</small><b>Heights</b><span>LiDAR CHM; tree crowns labelled; missing heights by random forest</span></div><div><small>Step 3</small><b>Shade</b><span>Sun position sweeps buildings and trees, every 15 min</span></div><div><small>Step 4</small><b>Route</b><span>Time-dependent Dijkstra in a Web Worker</span></div></div>
<p>Missing building heights are predicted from footprint shape, OSM tags and neighbouring heights with a scikit-learn random forest, with five-fold cross-validated error reported per city. City data builds run on GitHub Actions; routing runs entirely in the browser.</p>

<h2 id="findings"><span class="k">04</span>What it shows</h2>
<p>Pick a city, a start and an end, and how many extra minutes you'll accept. HeatScape returns the fastest route, a balanced one and the shadiest within your budget (the sunniest in winter), with minutes in sun, a street-by-street list and the best time to leave.</p>
<div class="show-grid two" style="margin:26px 0">
  <figure class="fig" style="margin:0" data-lb="hs" data-full="../assets/img2/heat-routes.webp" data-cap="Chicago, 3 PM in July: shortest (orange) and shadiest (green) from Union Station to Cloud Gate"><img src="../assets/img2/heat-routes.webp" alt="HeatScape comparing the shortest and the shadiest walk in Chicago" loading="lazy"><figcaption>July, 3 PM: 4.3 minutes less direct sun for 6 seconds of extra walking.</figcaption></figure>
  <figure class="fig" style="margin:0" data-lb="hs" data-full="../assets/img2/heat-winter.webp" data-cap="The same trip in January: the sunniest route"><img src="../assets/img2/heat-winter.webp" alt="HeatScape in winter mode showing the sunniest route" loading="lazy"><figcaption>January: the goal flips to sun, 3.7 more minutes of it.</figcaption></figure>
</div>

<h2 id="planning"><span class="k">05</span>What it means for planning</h2>
<p>Street trees and building shade are usually discussed as citywide percentages. Measured along actual walking routes and hours, they become a question of specific blocks and crossings, which is where cities can plant, add awnings or prioritise sidewalk improvements for people walking in heat.</p>

<h2 id="role"><span class="k">06</span>My role &amp; tools</h2>
<p>Solo project for MUSA 5500 (Geospatial Python). OSMnx, rasterio, scipy, scikit-learn, MapLibre, Web Workers, GitHub Actions.</p>
<div class="callout">HeatScape is a model, not a forecast: shadows from mapped buildings and trees under a clear sky. It does not measure temperature, clouds or awnings; tree data reflect LiDAR survey years (2014–2022).</div>
<div class="lb" role="dialog" aria-modal="true"><div class="lb-top"><button class="ib lb-close" aria-label="Close"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3l10 10M13 3L3 13"/></svg></button></div><button class="ib lb-nav p" aria-label="Previous"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M10 3L5 8l5 5"/></svg></button><img alt=""><button class="ib lb-nav n" aria-label="Next"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 3l5 5-5 5"/></svg></button><div class="lb-cap"></div></div>
'''
case("heatscape", "HeatScape",
     "Walking routes compared by minutes in direct sun, using LiDAR building heights and tree crowns in thirty U.S. city centres.",
     [("30", "U.S. city centres"), ("2 m", "shade grid from LiDAR"), ("15 min", "sun steps, summer and winter")],
     [("Year", "Fall 2026"), ("Course", "MUSA 5500"), ("Role", "Solo"), ("Stack", "OSMnx · LiDAR · scikit-learn · MapLibre")],
     "https://terryboxuanxu.github.io/Geospatial-Heatscape/dist/",
     dict(video="heatscape-demo.mp4", poster="heatscape-demo.webp", hero="heat-hero.webp", url="terryboxuanxu.github.io/Geospatial-Heatscape",
          notes=["The Loop, River North, the Magnificent Mile, the Museum Campus and Navy Pier, with 93,671 tree crowns measured from LiDAR.",
                 "Landmarks and addresses come from the city's own index. Here: Union Station to Cloud Gate.",
                 "At 3 PM on a July day the shadiest route cuts 4.3 minutes of direct sun for 6 seconds of extra walking.",
                 "Shadows are recomputed for the new sun position and the two routes are compared again.",
                 "In January the goal is sun: the sunniest route adds 3.7 minutes of it for 28 seconds of walking."]),
     dict(url="terryboxuanxu.github.io/Geospatial-Heatscape", note="Load the planner here and try your own trip in any of the thirty cities. Each city downloads its own buildings, trees and street network.", size="About 3–20 MB per city · best on a laptop"),
     [("question", "Question"), ("data", "Data"), ("method", "Method"), ("findings", "What it shows"), ("planning", "For planning"), ("role", "Role &amp; tools")],
     heat_body, ("dusk.html", "Dusk Till Dawn"))

dusk_body = f'''
<h2 id="question"><span class="k">01</span>Question</h2>
<p>Where is it day and where is it night, right now and at any hour of a chosen day? And what does a long flight look like when you follow the daylight along it instead of the clock?</p>

<h2 id="data"><span class="k">02</span>Data</h2>
<ul><li><strong>NASA Blue Marble Next Generation</strong> for daylight imagery and terrain.</li><li><strong>NASA Black Marble</strong> (Earth at Night) for city lights.</li><li><strong>OpenFlights</strong> airports and a catalogue of nonstop routes for Flight in Light.</li></ul>

<h2 id="method"><span class="k">03</span>Method</h2>
<div class="flow"><div><small>Step 1</small><b>Sun position</b><span>Solar geometry for any date and time sets the terminator</span></div><div><small>Step 2</small><b>Blend</b><span>Day imagery and night lights mixed across twilight in WebGL</span></div><div><small>Step 3</small><b>Route</b><span>Great-circle path between any two airports with a nonstop</span></div><div><small>Step 4</small><b>Unfold</b><span>The globe morphs into gnomonic and Mercator maps</span></div></div>
<p>Light / Dark covers North America, Europe and East Asia with regional clocks and time zones. Flight in Light ties the plane's position to an illustrative itinerary, so the light under the wing changes as the flight crosses the terminator. In the gnomonic view every great circle is a straight line, which makes the shape of the route obvious.</p>

<h2 id="findings"><span class="k">04</span>What it shows</h2>
<p>The default itinerary leaves New York at 1 PM and lands in Tokyo after dark the next calendar day. Scrubbing the flight shows where along the route the light changes, which departure and arrival times alone do not. On the regional maps, the line between day and night is rarely a clean north–south line; its tilt changes through the year.</p>

<h2 id="role"><span class="k">05</span>My role &amp; tools</h2>
<p>Solo work for the 2026 #30DayMapChallenge (days 17 and 22). WebGL, JavaScript, NASA imagery, OpenFlights.</p>
<div class="callout">The itinerary is illustrative, not a real schedule; lights are composites from NASA imagery, not live data.</div>
'''
if os.path.exists(SITE + "tools/demo-steps/dusk.json"):
    case("dusk", "Dusk Till Dawn",
         "Two WebGL maps about light: daylight and city lights moving across three regions, and a flight from New York to Tokyo that follows the daylight and unfolds from a globe into a flat map.",
         [("3", "regions with local clocks"), ("2", "interactive maps"), ("3", "views: globe, gnomonic, Mercator")],
         [("Year", "Nov 2026"), ("Context", "30 Day Map Challenge"), ("Role", "Solo"), ("Stack", "WebGL · NASA imagery")],
         "https://terryboxuanxu.github.io/30DayMapChallenge2026/travel/earth/index.html",
         dict(video="dusk-demo.mp4", poster="dusk-demo.webp", hero="dusk-hero.webp", url="terryboxuanxu.github.io/30DayMapChallenge2026/travel",
              notes=["Satellite daylight and NASA Black Marble night lights over North America, with clocks for each time zone.",
                     "The terminator follows the real sun for the chosen day; cities light up as it passes over them.",
                     "Flight in Light works for any nonstop route in its airport catalogue. Here: JFK to Tokyo Haneda.",
                     "The plane crosses daylight and night along the great circle, with local times at both ends.",
                     "The same route on a globe, a gnomonic map, where great circles are straight lines, and Mercator."]),
         None,
         [("question", "Question"), ("data", "Data"), ("method", "Method"), ("findings", "What it shows"), ("role", "Role &amp; tools")],
         dusk_body, ("../architecture.html#medilink", "MediLink"))

# MediLink now lives in the flipbook; keep the old URL working
open(SITE + "projects/medilink.html", "w").write('<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=../architecture.html#medilink"><link rel="canonical" href="../architecture.html#medilink"><title>MediLink</title><a href="../architecture.html#medilink">MediLink</a>')
print("done")
