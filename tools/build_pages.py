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
AV = "1796253155"             # cache-buster for architecture spreads (change only when the images change)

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
    nav_items = [("index.html", "Home", "home"), ("spatial.html", "Spatial", "spatial"), ("products.html", "Products", "products"), ("architecture.html", "Architecture", "arch"),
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
    return f'<div class="browser">{inner}</div>'  # no fake address bar over app screenshots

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
    ("projects/marketglass.html", '<img src="assets/img2/marketglass-demo.webp" alt="MarketGlass historical replay with a paper buy of NVIDIA">', "Product · Paper trading", "MarketGlass", "Web app"),
    ("architecture.html#medilink", '<img src="assets/img2/cover-medilink.webp" alt="MediLink exterior render">', "Architecture · Directed research", "MediLink", "Nominated"),
    ("projects/dusk.html", '<img src="assets/img2/dusk-cabin.webp" alt="Dusk Till Dawn: the 3D cabin of a Boeing 787-9 at sunrise">', "Cartography · 3D · Flights", "Dusk Till Dawn", "Web app"),
    ("projects/nocturne.html", '<img src="assets/img2/noc-ios3.webp" alt="Nocturne iOS companion app design frames">', "Product · UI design", "Nocturne", "Design"),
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
      <p class="lead rv d2">I'm Terry Boxuan Xu, a Master of Urban Spatial Analytics student at the University of Pennsylvania, trained first as an architect. I build web tools and analyses about how cities move, park and shade, design small software products of my own, and still design buildings.</p>
      <div class="btns rv d3"><a class="btn solid" href="spatial.html">Spatial work {ARROW}</a><a class="btn" href="products.html">Products</a><a class="btn" href="architecture.html">Architecture</a></div>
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
    <div class="sec-head"><div><span class="label rv">Work</span><h2 class="h2 rv d1">Three kinds of work,<br>one way of seeing.</h2></div></div>
    <div class="doors three">
      <a class="door panel rv" href="spatial.html"><img class="as-is" src="assets/img2/parking-door.webp" alt="" loading="lazy" style="object-position:60% 50%"><div class="in-d"><span class="label">01 · Spatial analytics</span><div><h3 class="metal">Spatial</h3><p>Web tools and analyses on transportation, land use and the walking environment.</p></div><span class="arrow">{ARROW}</span></div></a>
      <a class="door panel rv d1" href="products.html"><img class="as-is" src="assets/img2/noc-ios3.webp" alt="" loading="lazy" style="object-position:50% 30%"><div class="in-d"><span class="label">02 · Products</span><div><h3 class="metal">Products</h3><p>MarketGlass and Nocturne: software I designed for my own daily use, from the problem to the last pixel.</p></div><span class="arrow">{ARROW}</span></div></a>
      <a class="door panel rv d2" href="architecture.html"><img src="assets/img2/medilink-model-2.webp" alt="" loading="lazy" style="object-position:50% 30%"><div class="in-d"><span class="label">03 · Architecture</span><div><h3 class="metal">Architecture</h3><p>Five years of studio work, led by MediLink, an adaptive hospital for London.</p></div><span class="arrow">{ARROW}</span></div></a>
    </div>
  </div>
</section>

<section class="lived">
  <div class="wrap">
    <div class="sec-head"><div><span class="label rv">Cities I've lived in</span><h2 class="h2 rv d1">Five cities,<br>three continents.</h2></div><p class="rv d2">Beijing, Vancouver, Syracuse, Florence and Philadelphia. Each taught me something different about how streets, transit and public space shape a day.</p></div>
    <div class="map rv"><div class="map-in"><img src="assets/img2/cities-lived.webp" alt="Night lights of North America, Europe and East Asia with five cities marked" loading="lazy">{pins}</div></div>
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
      <div class="xp-row rv d4"><span class="when">2021 — 2026</span><div><h4>Bachelor of Architecture, minor in Real Estate</h4><p>Dean's List every year · Nominated for the James A. Britton Memorial Award, 2026</p></div><span class="where">Syracuse University</span></div>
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
gallery += '<a class="gal-more rv" href="#dusk"><small>Days 17 &amp; 22</small><div>Two interactive maps about daylight that grew into Dusk Till Dawn</div><span>See it above ↑</span></a>'

def pv(poster, clip, alt):
    """Poster image that plays a short muted clip on hover (or in view on touch screens)."""
    return f'<span class="pv"><img src="assets/img2/{poster}" alt="{alt}" loading="lazy"><video muted loop playsinline preload="none" data-src="assets/media/{clip}"></video><span class="pv-hint">Preview</span></span>'

spatial = f'''
<header class="page-hero">
  <div class="wrap">
    <span class="label rv">01 · Spatial analytics</span>
    <h1 class="display"><span class="rv-line"><span class="metal">Tools for reading</span></span><span class="rv-line"><span class="metal">the <b>city.</b></span></span></h1>
    <p class="lead rv d2">Web tools and analyses on transportation, land use and the walking environment, most of them built at Penn. Each one is a working tool or a finished analysis, not just a figure.</p>
  </div>
</header>

<section class="cover-wrap" data-tags="landuse data transport">
  <div class="wrap">
    <div class="cover-feature panel rv" data-pv-host>
      <div class="cf-in">
        <span class="label">01 · Featured · Web app</span>
        <h2 class="metal" id="cover-title" data-vt-name="vt-parking">Downtown Parking Footprint</h2>
        <p>How much of America's downtowns is surface parking, lot by lot, and which lots could become something else. Measured in 50 cities with one rule, screened lot by lot, checked against the Parking Reform Network's map, with an AI model that finds lots missing from OpenStreetMap.</p>
        <div class="cf-stats"><span><b>50</b>downtowns</span><span><b>13,346</b>lots measured</span><span><b>534</b>found by AI</span></div>
        <div class="btns"><a class="btn solid" href="projects/parking.html" data-vt="#cover-title">Open case study {ARROW}</a><a class="btn" href="projects/parking.html#demo">Watch the demo</a><a class="btn ghost" href="https://terryboxuanxu.github.io/downtown-parking-footprint/" target="_blank" rel="noopener">Open the app {EXT}</a></div>
      </div>
      <a class="cf-shot" href="projects/parking.html#demo" aria-label="Watch the Downtown Parking Footprint demo">{browser("terryboxuanxu.github.io/downtown-parking-footprint", pv("parking-app.webp", "parking-preview.mp4", "The Downtown Parking Footprint app showing St. Louis: 17.9% of downtown land is mapped surface parking, 27.2% by the Parking Reform Network method"))}</a>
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
      <div><h2 class="metal rv d1" id="t-heatscape" data-vt-name="vt-heatscape">HeatScape</h2><p class="rv d2">A walking-route planner that compares routes by minutes in direct sun. Pick one of thirty downtowns, a start and an end: building heights and tree crowns come from USGS LiDAR, and a time-aware router finds the shadier way in summer and the sunnier one in winter.</p><div class="chips rv d3" style="margin-top:16px"><span class="chip">OSMnx</span><span class="chip">LiDAR · 3DEP</span><span class="chip">scikit-learn</span><span class="chip">Web Workers</span><span class="chip">MUSA 5500 · Solo</span></div></div>
      <div class="act rv d2"><a class="btn solid" href="projects/heatscape.html" data-vt="#t-heatscape">Case study {ARROW}</a><a class="btn" href="https://terryboxuanxu.github.io/Geospatial-Heatscape/dist/" target="_blank" rel="noopener">Open the app {EXT}</a></div>
    </div>
    <div class="show-grid">
      <a class="rv" href="projects/heatscape.html#demo" data-pv-host aria-label="Watch the HeatScape demo">{browser("terryboxuanxu.github.io/Geospatial-Heatscape", pv("heatscape-demo.webp", "heatscape-preview.mp4", "HeatScape comparing the shortest and the shadiest walk from Union Station to Cloud Gate in Chicago"))}</a>
      <div class="show-side">
        <div class="shot rv d1" data-lb="heat" data-full="assets/img2/heat-routes.webp" data-cap="Chicago, 3 PM in July: the shadiest (green) and the shortest (orange) walk from Union Station to Cloud Gate, 4.3 minutes less direct sun for 6 seconds more walking"><img src="assets/img2/heat-routes.webp" alt="Shadiest and shortest routes in Chicago" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
        <div class="shot rv d2" data-lb="heat" data-full="assets/img2/heat-winter.webp" data-cap="The same trip in January: winter flips the goal to the sunniest route"><img src="assets/img2/heat-winter.webp" alt="HeatScape in winter mode showing the sunniest route" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
      </div>
    </div>
    <div class="stats rv"><div><b data-count="30">30</b><span>U.S. city centres</span></div><div><b>2 m</b><span>shade grid</span></div><div><b data-count="15">15</b><span>minute sun steps</span></div><div><b>0</b><span>servers: runs in the browser</span></div></div>
  </article>

  <!-- 03 Dusk Till Dawn -->
  <article class="show" id="dusk" data-tags="carto data transport">
    <div class="show-head">
      <span class="idx rv">03</span>
      <div><h2 class="metal rv d1" id="t-dusk" data-vt-name="vt-dusk">Dusk Till Dawn</h2><p class="rv d2">A window-seat planner for long flights. Pick a trip and compare departure times by the light you will see outside: sunrise, sunset, the city at takeoff. Then check the aircraft that flies the route, walk its 3D cabin to your seat and look out of the window. It began as two maps for the 30 Day Map Challenge.</p><div class="chips rv d3" style="margin-top:16px"><span class="chip">Solar geometry</span><span class="chip">three.js</span><span class="chip">BTS flight data</span><span class="chip">NASA imagery</span><span class="chip">Solo</span></div></div>
      <div class="act rv d2"><a class="btn solid" href="projects/dusk.html" data-vt="#t-dusk">Case study {ARROW}</a><a class="btn" href="https://terryboxuanxu.github.io/dusk-till-dawn/" target="_blank" rel="noopener">Open the app {EXT}</a></div>
    </div>
    <div class="show-grid">
      <a class="rv" href="projects/dusk.html#demo" data-pv-host aria-label="Watch the Dusk Till Dawn demo">{browser("terryboxuanxu.github.io/dusk-till-dawn", pv("dusk-demo.webp", "dusk-preview.mp4", "Dusk Till Dawn comparing three departure times from New York to Tokyo by the light outside the window"))}</a>
      <div class="show-side">
        <div class="shot rv d1" data-lb="dusk" data-full="assets/img2/dusk-cabin.webp" data-cap="Walk the 3D cabin of the Boeing 787-9 to seat 43A, with the light outside for the chosen departure"><img src="assets/img2/dusk-cabin.webp" alt="The 3D cabin of a Boeing 787-9 at sunrise" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
        <div class="shot rv d2" data-lb="dusk" data-full="assets/img2/dusk-window.webp" data-cap="Seat 43A, left window: sunrise over the Pacific on the 07:00 departure from New York to Tokyo"><img src="assets/img2/dusk-window.webp" alt="The window view from seat 43A at sunrise" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
      </div>
    </div>
    <div class="stats rv"><div><b>3,882</b><span>airports with scheduled service</span></div><div><b data-count="13">13</b><span>aircraft types, drawn to published dimensions</span></div><div><b data-count="95">95</b><span>airline liveries</span></div><div><b>0</b><span>servers: runs in the browser</span></div></div>
  </article>

  <!-- 04 Map challenge -->
  <article class="show" id="maps" data-tags="carto">
    <div class="show-head">
      <span class="idx rv">04</span>
      <div><h2 class="metal rv d1">30 Day Map Challenge</h2><p class="rv d2">The 2026 #30DayMapChallenge with the MUSA community: static maps in R with ggplot2 and sf. A practice in finishing: every map has a question, a palette and a title. Two of the days grew into Dusk Till Dawn.</p></div>
      <div class="act rv d2"><a class="btn" href="https://github.com/terryboxuanxu/dusk-till-dawn" target="_blank" rel="noopener">All maps and code {EXT}</a></div>
    </div>
    <div class="gallery">{gallery}</div>
  </article>

  <!-- Coursework archive (collapsed) -->
  <details class="more-work archive" id="courses" data-tags="transport landuse data" data-tally="no">
    <summary><h3>Coursework archive</h3><span class="pm"><svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 3v10M3 8h10"/></svg></span></summary>
    <div class="archive-in">
    <p class="muted" style="margin:0 0 30px;max-width:44em">Shorter analyses from Penn courses. Each card states the question and the answer.</p>
    <div class="course-head rv" data-tags="landuse data" data-tally="no"><div><h3>MUSA 5080 · Public Policy Analytics</h3><p>Fall 2026 · R, tidycensus, sf · solo except the Chicago model and the Final Challenge (teams)</p></div></div>
    <div class="show-grid" data-tags="landuse data" data-tally="no" style="margin-bottom:22px">
      <div class="rv">{browser("terryboxuanxu.github.io/MUSA-5080-portfolio", '<a href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/assignments/" target="_blank" rel="noopener"><img src="assets/img2/ui-musa.webp" alt="The Assignments page of the MUSA 5080 course site, led by the Final Challenge" loading="lazy"></a>')}</div>
      <div class="note panel rv d1"><div class="bd"><small>Final Challenge · team of four</small><h4>Which five school streets should Philadelphia inspect first?</h4><p>We forecast school-hour crashes across 1,826 campus–street pairs and asked which schools the screening might overlook. My part: shaping the question with the team, organising the repository with a teammate, and revising the report's sections on camera eligibility and equity.</p><a class="more" href="https://dogzzl1xy.github.io/ppa_final/" target="_blank" rel="noopener">Read the report</a> <a class="more" href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/" target="_blank" rel="noopener" style="margin-left:18px">Course site</a></div></div>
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
# PRODUCTS
# =====================================================================
LB = '''<div class="lb" role="dialog" aria-modal="true"><div class="lb-top"><button class="ib lb-close" aria-label="Close"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3l10 10M13 3L3 13"/></svg></button></div><button class="ib lb-nav p" aria-label="Previous"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M10 3L5 8l5 5"/></svg></button><img alt=""><button class="ib lb-nav n" aria-label="Next"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 3l5 5-5 5"/></svg></button><div class="lb-cap"></div></div>'''
products = f'''
<header class="page-hero">
  <div class="wrap">
    <span class="label rv">02 · Products</span>
    <h1 class="display"><span class="rv-line"><span class="metal">Software I wanted</span></span><span class="rv-line"><span class="metal">to <b>use myself.</b></span></span></h1>
    <p class="lead rv d2">Two side projects where I am the first user: a market simulator for practising decisions with no money at stake, and a private console for the day with its iPhone companion. I treat each one as a product case: the problem, the user, the decisions and what I left out.</p>
  </div>
</header>

<div class="wrap" style="padding-bottom:40px">
  <!-- 01 MarketGlass -->
  <article class="show" id="marketglass">
    <div class="show-head">
      <span class="idx rv">01</span>
      <div><h2 class="metal rv d1" id="t-marketglass" data-vt-name="vt-marketglass">MarketGlass</h2><p class="rv d2">A paper-trading simulator that replays real daily prices one session at a time. You decide before the next open is revealed, so hindsight can't creep in. A question bank turns chart reading into practice, and a minute-by-minute mode adds an order ticket. No real money and no broker: it is a place to practise.</p><div class="chips rv d3" style="margin-top:16px"><span class="chip">Product design</span><span class="chip">Interaction design</span><span class="chip">Accessible colour</span><span class="chip">English · 中文</span><span class="chip">Solo</span></div></div>
      <div class="act rv d2"><a class="btn solid" href="projects/marketglass.html" data-vt="#t-marketglass">Case study {ARROW}</a><a class="btn" href="https://terryboxuanxu.github.io/personal_stock_trader/" target="_blank" rel="noopener">Open the app {EXT}</a></div>
    </div>
    <div class="show-grid">
      <a class="rv" href="projects/marketglass.html#demo" data-pv-host aria-label="Watch the MarketGlass demo">{browser("", pv("marketglass-demo.webp", "marketglass-preview.mp4", "MarketGlass historical replay: a $100 paper buy of NVIDIA filled at the next open"))}</a>
      <div class="show-side">
        <div class="shot rv d1" data-lb="mg" data-full="assets/img2/marketglass-quiz.webp" data-cap="Question bank: read the chart, then pick the next close from three answers"><img src="assets/img2/marketglass-quiz.webp" alt="MarketGlass question bank" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
        <div class="shot rv d2" data-lb="mg" data-full="assets/img2/marketglass-minute.webp" data-cap="Stock details: a simulated trading day in one-minute bars, with a paper order ticket"><img src="assets/img2/marketglass-minute.webp" alt="MarketGlass minute-by-minute simulation with a paper order ticket" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
      </div>
    </div>
    <div class="stats rv"><div><b data-count="501">501</b><span>real sessions per stock</span></div><div><b data-count="600">600</b><span>chart questions in three levels</span></div><div><b>▲ ▼</b><span>direction never shown by colour alone</span></div><div><b>$0</b><span>real money: paper trading only</span></div></div>
  </article>

  <!-- 02 Nocturne -->
  <article class="show" id="nocturne">
    <div class="show-head">
      <span class="idx rv">02</span>
      <div><h2 class="metal rv d1" id="t-nocturne" data-vt-name="vt-nocturne">Nocturne</h2><p class="rv d2">A private console for the day: tasks, goals, workouts, body metrics, meals, study and money in one dark, quiet interface, and an iOS companion app designed in the same system. Nocturne holds my own records, so it stays private; what you see here is the Figma file and its prototypes, filled with fictional demo data.</p><div class="chips rv d3" style="margin-top:16px"><span class="chip">Figma</span><span class="chip">UI design</span><span class="chip">Design system</span><span class="chip">iOS app design</span><span class="chip">Prototyping</span><span class="chip">Solo</span></div></div>
      <div class="act rv d2"><a class="btn solid" href="projects/nocturne.html" data-vt="#t-nocturne">Case study {ARROW}</a><a class="btn" href="projects/nocturne.html#demo">Watch the prototype</a></div>
    </div>
    <div class="show-grid">
      <div class="shot rv" data-lb="noc" data-full="assets/img2/noc-canvas.webp" data-cap="The Nocturne Figma file: iOS companion app, desktop console and design system"><img src="assets/img2/noc-canvas.webp" alt="Nocturne design canvas with iOS frames, desktop frames, foundations and components" loading="lazy"></div>
      <div class="show-side">
        <div class="shot rv d1" data-lb="noc" data-full="assets/img2/noc-ios.webp" data-cap="iOS companion app: lock screen, Today, To-do, Body, Money and the new transaction sheet, linked as a prototype"><img src="assets/img2/noc-ios3.webp" alt="Nocturne iOS frames for Today, To-do and Body, linked as a prototype" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
        <div class="shot rv d2" data-lb="noc" data-full="assets/img2/noc-redline.webp" data-cap="Spacing specs on the Money screen: 20 pt margins, 12 pt between cards, a tab bar 14 pt from the edges"><img src="assets/img2/noc-redline.webp" alt="Nocturne spacing specs on the iOS Money screen" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
      </div>
    </div>
    <div class="stats rv"><div><b data-count="7">7</b><span>modules in one console</span></div><div><b data-count="2">2</b><span>platforms, one design system</span></div><div><b>⌘K</b><span>every page and record one keystroke away</span></div><div><b>0</b><span>real records shown</span></div></div>
  </article>
</div>
{LB}
'''
page("products.html", "Products · Terry Boxuan Xu",
     "Product cases by Terry Boxuan Xu: MarketGlass, a paper-trading simulator, and Nocturne, a private daily console with an iOS companion app.", products, "products")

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
    <span class="label rv">03 · Architecture</span>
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
      <div class="award">Nominated · James A. Britton Memorial Award</div>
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
cols = ["Parking", "HeatScape", "Dusk Till Dawn", "MarketGlass", "Nocturne", "Map Challenge", "Policy Analytics", "Travel Survey", "MediLink", "Studios"]
rows = [
    ("Analysis", None),
    ("Python", "pandas, GeoPandas", [1, 1, 0, 0, 0, 0, 0, 0, 0, 0]),
    ("R", "tidyverse, sf, tidycensus", [0, 0, 0, 0, 0, 1, 1, 1, 0, 0]),
    ("Spatial statistics", "MOE, confidence tests", [0, 0, 0, 0, 0, 0, 1, 0, 0, 0]),
    ("Machine learning", "U-Net, random forest, logistic", [1, 1, 0, 0, 0, 0, 1, 0, 0, 0]),
    ("Network routing", "OSMnx, Dijkstra", [0, 1, 0, 0, 0, 0, 0, 0, 0, 0]),
    ("Survey weighting", "expansion weights, table joins", [0, 0, 0, 0, 0, 0, 0, 1, 0, 0]),
    ("Data sources", None),
    ("Census · ACS · LODES", "", [1, 0, 0, 0, 0, 0, 1, 0, 0, 0]),
    ("OpenStreetMap", "", [1, 1, 0, 0, 0, 1, 0, 0, 0, 0]),
    ("LiDAR · imagery", "USGS 3DEP, NAIP, Black Marble", [1, 1, 1, 0, 0, 0, 0, 0, 0, 0]),
    ("Travel surveys", "DVRPC household travel survey", [0, 0, 0, 0, 0, 0, 0, 1, 0, 0]),
    ("Flight · market data", "BTS T-100, OurAirports, daily prices", [0, 0, 1, 1, 0, 0, 0, 0, 0, 0]),
    ("Communication", None),
    ("Web mapping · 3D", "MapLibre, WebGL, three.js, Leaflet", [1, 1, 1, 0, 0, 0, 0, 0, 0, 0]),
    ("Cartography", "ggplot2, ArcGIS", [1, 0, 1, 0, 0, 1, 1, 0, 0, 0]),
    ("Quarto · GitHub Pages", "", [1, 1, 1, 1, 0, 1, 1, 0, 0, 0]),
    ("Product & interface", None),
    ("Product definition", "problem, user, scope", [1, 1, 1, 1, 1, 0, 0, 0, 0, 0]),
    ("UI & interaction design", "flows, states, accessibility", [1, 1, 1, 1, 1, 0, 0, 0, 0, 0]),
    ("Design systems · prototyping", "tokens, components, specs", [0, 0, 0, 1, 1, 0, 0, 0, 0, 0]),
    ("Figma", "frames, components, prototypes", [0, 0, 0, 0, 1, 0, 0, 0, 0, 0]),
    ("Design", None),
    ("Rhino · Grasshopper · Revit", "", [0, 0, 0, 0, 0, 0, 0, 0, 1, 1]),
    ("Rendering", "Enscape, Twinmotion, Unreal", [0, 0, 0, 0, 0, 0, 0, 0, 1, 1]),
    ("Adobe CC", "Photoshop, Illustrator, InDesign", [1, 0, 0, 0, 0, 1, 0, 0, 1, 1]),
    ("Model making", "laser cutting, 3D printing", [0, 0, 0, 0, 0, 0, 0, 0, 1, 1]),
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
    <h3>Profile</h3><div class="cv-items"><p style="margin:0;color:var(--text-2);max-width:46em">Urban spatial analytics student with an architecture background. I build spatial analyses and web tools on transportation, land use and the walking environment, design small software products of my own, and communicate all of it with a designer's care for drawings and interfaces.</p></div>

    <h3>Spatial projects</h3><div class="cv-items">
      {item("Downtown Parking Footprint", "Web app · Python, U-Net (TensorFlow.js), MapLibre · MUSA 6950 · solo", "Fall 2026", ["Measured surface parking in 50 U.S. downtowns with one job-density boundary rule: 13,346 lots, 5,407 acres; re-run with the Parking Reform Network's method, ranks agree at 0.86.", "Screened each lot on size, core distance, transit access and surrounding density.", "Trained a U-Net on NAIP imagery (held-out IoU 0.32 vs 0.08 baseline) to find lots missing from OpenStreetMap; after eight rounds of human review, 534 lots (647 acres) were confirmed."])}
      {item("HeatScape", "Web app · OSMnx, USGS LiDAR, scikit-learn · MUSA 5500 · solo", "Fall 2026", ["Walking routes compared by minutes in direct sun across 30 U.S. city centres, on a 2 m shade grid every 15 minutes.", "Building heights from LiDAR, with missing heights predicted by a cross-validated random forest; routing runs in the browser."])}
      {item("Dusk Till Dawn", "Web app · three.js, solar geometry, BTS flight data · solo", "Nov — Dec 2026", ["Window-seat planner for long flights: scores departure times by the light along the route and recommends a side and seat.", "Aircraft drawn from published dimensions (13 types), a walkable 3D cabin and the view from each window; 3,882 airports."])}
      {item("Household travel survey analysis", "CPLN 5500 · R · with Yogi Patnaik", "Fall 2026", ["Weighted analysis of the DVRPC household travel survey: daily travel time, bicycle share and mode choice by household income."])}
      {item("Public policy analytics", "MUSA 5080 · R, tidycensus, sf", "Fall 2026", ["ACS reliability, poverty-change verification with confidence tests, house price prediction (team), and fairness of a parole risk model.", "Final Challenge (team of four): forecast school-hour crashes on 1,826 Philadelphia campus–street pairs; co-developed the question, organised the repository and revised the camera-eligibility and equity sections."])}
    </div>

    <h3>Products</h3><div class="cv-items">
      {item("MarketGlass", "Paper-trading simulator · product and design · solo", "Dec 2026", ["Replays real daily prices one session at a time and reveals the next open only after a decision, so practice has no hindsight.", "600-question chart bank in three levels; colour-blind-safe gains and losses; English and Chinese interface."])}
      {item("Nocturne", "Private daily console and iOS companion app · UI and design system in Figma · solo", "2026", ["Seven modules (tasks, goals, workouts, body, meals, study, money) in one design system across desktop and iOS, with a command palette and Figma prototypes."])}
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
      {item("MUSA Program Scholarship", "University of Pennsylvania, Weitzman School of Design", "2026")}
      {item("Nominee, James A. Britton Memorial Award", "Syracuse University", "2026")}
      {item("School of Architecture Dean's List", "Syracuse University", "2021 — 2026")}
      {item("Invest in Success Scholarship", "Syracuse University", "2020 — 2026")}
    </div>

    <h3>Skills</h3><div class="cv-items">
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Data &amp; spatial</b> · Python (GeoPandas, OSMnx, scikit-learn), R (tidyverse, sf, tidycensus), ArcGIS, LiDAR, census and travel survey data</div></div>
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Web &amp; mapping</b> · MapLibre, WebGL, three.js, HTML/CSS/JS, Quarto, GitHub Pages</div></div>
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Product &amp; UI</b> · Figma, product definition, interaction design, design systems, prototyping</div></div>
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

def case(slug, name, lead, nums, meta, app, demo, live, toc, body, nxt, back=("../spatial.html", "← Spatial work"), active="spatial"):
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
  <div class="browser rv">
    <button class="cx-load" data-embed="{app}" style="background-image:url(../assets/img2/{demo["poster"]})"><div><span class="btn solid">Load the live app here {ARROW}</span><small>{live["size"]}</small></div></button></div>
</div></section>'''
    b = f'''
<header class="cx-hero">
  <div class="cx-bg"><img src="../assets/img2/{demo.get("hero", demo["poster"])}" alt=""></div>
  <div class="wrap">
    <a class="label rv" href="{back[0]}">{back[1]}</a>
    <h1 class="metal" style="view-transition-name:vt-{slug}">{name}</h1>
    <p class="lead rv d1">{lead}</p>
    <div class="cx-nums rv d2">{n}</div>
    <div class="btns rv d3">{f'<a class="btn solid" href="{app}" target="_blank" rel="noopener">Open the live app {EXT}</a><a class="btn" href="#demo">Watch the demo ↓</a>' if app else '<a class="btn solid" href="#demo">Watch the demo ↓</a>'}</div>
    <div class="cx-meta rv d4">{m}</div>
  </div>
</header>

<section class="cx-demo" id="demo"><div class="wrap">
  <div class="sec-head"><div><span class="label rv">Guided demo</span><h2 class="h2 rv d1">See it work.</h2></div><p class="rv d2">Scroll through the steps and the recording follows; click a step to replay it, or play the whole demo. {demo.get("rec", "Recorded in the live app.")}</p></div>
  <div class="cx-scrolly">
    <ol class="cx-steps">{st}</ol>
    <div class="cx-stage"><div class="browser">
      <video muted playsinline preload="metadata" poster="../assets/img2/{demo["poster"]}" src="../assets/media/{demo["video"]}"></video>
      <div class="cx-ctl"><button class="play" type="button" aria-label="Play the demo">{PLAY}</button><span class="cap"></span><div class="bar" role="presentation"><i></i></div><span class="t">0:00</span></div></div></div>
  </div>
</div></section>
{live_html}
<div class="wrap"><div class="case-body"><aside class="toc">{t}</aside><article class="prose">{body}</article></div>
<a class="next-case" href="{nxt[0]}" data-vt><div><small>Next</small><b class="metal" data-vt-name="vt-{nxt[0].split('/')[-1].split('.')[0]}">{nxt[1]}</b></div><span class="ib">{ARROW}</span></a></div>
'''
    page(path, f"{name} · Terry Boxuan Xu", lead, b, active, plans=False)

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
<h3>Checked against the Parking Reform Network</h3>
<p>The Parking Reform Network publishes downtown parking shares for 108 U.S. cities, 49 of them also in this study. Re-running my data with their boundaries and method (surface lots plus above-ground garages) reproduces their published figures closely: a rank correlation of <strong>0.86</strong> and a mean difference of 3 percentage points. St. Louis comes out at 27.2% against their 27%. My own shares are lower, 17.9% for St. Louis, because my downtown is drawn from job density rather than zoning and counts surface lots only. The app shows both numbers side by side.</p>
<p>OpenStreetMap undercounts parking in some cities, so these are lower bounds. A U-Net with a MobileNet encoder, run on NAIP imagery in the browser, proposes lots that are missing from the map. Over eight rounds of review a person accepted, corrected or rejected each proposal: <strong>534 lots (647 acres)</strong> were confirmed. They are drawn dashed and reported as a separate figure, never mixed into the measured share.</p>
<figure class="fig" data-lb="pk" data-full="../assets/img2/parking-review-rounds.webp" data-cap="Model outlines in round 7 (orange) and the accepted outlines in round 8 (blue), from the app's review set"><img src="../assets/img2/parking-review-rounds.webp" alt="Aerial images of four lots with the model's outline in round 7 and the accepted outline in round 8" loading="lazy"><figcaption>From the app's review set: the model's outline in round 7 (orange) and the accepted one in round 8 (blue).</figcaption></figure>

<h2 id="planning"><span class="k">05</span>What it means for planning</h2>
<p>Surface parking is the cheapest land to change downtown: it has no buildings to demolish and often sits next to transit. A consistent, lot-level inventory lets a city compare itself to peers, target parking reform where it matters, and shortlist sites for housing or open space, while the screen keeps the claims modest: these are candidates, not recommendations, until zoning and ownership are checked.</p>

<h2 id="role"><span class="k">06</span>My role &amp; tools</h2>
<p>Solo project for MUSA 6950: question, data pipeline, model, benchmark, web app and writing. Python, GeoPandas, TensorFlow.js, MapLibre GL, GitHub Pages.</p>
<div class="callout">Limits: OSM figures are lower bounds; AI-found lots count only after a person confirms them; zoning and ownership are not verified.</div>
<div class="lb" role="dialog" aria-modal="true"><div class="lb-top"><button class="ib lb-close" aria-label="Close"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3l10 10M13 3L3 13"/></svg></button></div><button class="ib lb-nav p" aria-label="Previous"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M10 3L5 8l5 5"/></svg></button><img alt=""><button class="ib lb-nav n" aria-label="Next"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 3l5 5-5 5"/></svg></button><div class="lb-cap"></div></div>
'''
case("parking", "Downtown Parking Footprint",
     "Surface parking in 50 U.S. downtowns, measured lot by lot, screened for redevelopment, and checked with an AI model for lots missing from the map.",
     [("50", "downtowns, one boundary rule"), ("13,346", "surface lots measured"), ("534", "missing lots found by AI, confirmed by a person"), ("0.86", "rank agreement with the Parking Reform Network")],
     [("Year", "Fall 2026"), ("Type", "Web app · course final"), ("Role", "Solo"), ("Stack", "Python · TensorFlow.js · MapLibre")],
     "https://terryboxuanxu.github.io/downtown-parking-footprint/",
     dict(video="parking-demo.mp4", poster="parking-demo.webp", url="terryboxuanxu.github.io/downtown-parking-footprint",
          notes=["The intro states the question with one number: 5,407 acres of mapped surface parking across the 50 downtown cores, about 4,096 football fields.",
                 "Every city uses the same job-density rule for downtown, so the shares compare fairly. The ranking can be sorted and filtered by region; search jumps to any city.",
                 "373 lots and 204.5 acres. Re-measured with the Parking Reform Network's boundary and method, the same data gives 27.2%, against their published 27%.",
                 "Only 23 of the 373 lots are larger than 2 acres, yet together they cover 62 acres.",
                 "A U-Net on aerial imagery proposed lots missing from OpenStreetMap; a person checked each one. St. Louis gains 7 lots and 5.7 acres, drawn dashed and kept as a separate figure.",
                 "Four checks, each with a slider. Relax the size rule to one acre and 8 lots pass all four; the map and the list update together.",
                 "Area, distance to the core, the nearest stop and every check. City Hall Municipal Parking Lot: 3.17 acres, 0.47 miles from the core, passes 4 of 4.",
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
<p>Pick one of thirty downtowns, a start and an end, and how many extra minutes you'll accept. HeatScape returns the shortest route, a balanced one and the shadiest within your budget (the sunniest in winter), with minutes in sun, a street-by-street list and the best time to leave. A summer and a winter switch changes the goal, the date and the colours of the whole interface.</p>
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
          notes=["The home page is a rail of thirty city centres, each drawn from its own aerial imagery. Pick one, or see all thirty as a grid.",
                 "The Chicago map covers the Loop, River North, the Magnificent Mile, the Museum Campus and Navy Pier, with every tree crown measured from LiDAR.",
                 "Landmarks and addresses come from the city's own index. Here: Union Station to Cloud Gate.",
                 "The shortest route spends 4.4 minutes in direct sun; the shadiest spends 10 seconds and keeps 99% of the walk in shade.",
                 "At 5:45 PM the shadows are longer: the shadiest route saves 3.7 minutes of sun for 1.1 minutes more walking, and a balanced route appears in between.",
                 "In January the goal is sun: the sunniest route adds 3.7 minutes of it for 28 seconds of walking. Leafless trees are not counted in winter."]),
     dict(url="terryboxuanxu.github.io/Geospatial-Heatscape", note="Load the planner here and try your own trip in any of the thirty cities. Each city downloads its own buildings, trees and street network.", size="About 3–20 MB per city · best on a laptop"),
     [("question", "Question"), ("data", "Data"), ("method", "Method"), ("findings", "What it shows"), ("planning", "For planning"), ("role", "Role &amp; tools")],
     heat_body, ("dusk.html", "Dusk Till Dawn"))

dusk_body = f'''
<h2 id="question"><span class="k">01</span>Question</h2>
<p>On a long flight, which side of the plane gets the sunrise, and which departure time gives you a sunset instead of a dark window? Airlines sell seats by legroom and price; nothing tells you what you will see.</p>

<h2 id="origin"><span class="k">02</span>Where it started</h2>
<p>Dusk Till Dawn began as two pages for the 2026 #30DayMapChallenge: city lights crossing the terminator, and a New York to Tokyo flight that followed the daylight on a globe. Following the light along a route turned out to be the interesting part, so I rebuilt it as a planner around one decision: where to sit and when to fly.</p>

<h2 id="data"><span class="k">03</span>Data</h2>
<ul><li><strong>OurAirports</strong> and airportsdata: 3,882 airports with scheduled service, with time zones.</li><li><strong>U.S. DOT Bureau of Transportation Statistics</strong> T-100 segments and on-time data: which carriers and aircraft have flown a route, and when.</li><li><strong>Manufacturer airport planning documents</strong> for the dimensions of 13 aircraft types; published seat maps for typical cabin layouts.</li><li><strong>NASA Blue Marble and Black Marble</strong> for the globe by day and by night.</li></ul>

<h2 id="method"><span class="k">04</span>Method</h2>
<div class="flow"><div><small>Step 1</small><b>Route</b><span>Great-circle path, timed for each simulated departure</span></div><div><small>Step 2</small><b>Sun</b><span>Solar position at every point of the flight</span></div><div><small>Step 3</small><b>Seat</b><span>Which side the sun is on, and whether the wing is in the way</span></div><div><small>Step 4</small><b>See it</b><span>Aircraft, 3D cabin and the view from that window</span></div></div>
<p>Each departure time is scored by what matters to the traveller (sunrise, a view of the city, or darkness to sleep), and the planner recommends a side and a seat. Aircraft are drawn from published dimensions with illustrative liveries; the cabin, the seat map and the window position all read the same typical layout, so a seat number means the same thing in every view.</p>

<h2 id="findings"><span class="k">05</span>What it shows</h2>
<p>For New York to Tokyo in January, the planner rates the 07:00 departure best for a sunrise on the left side; leaving at noon trades it for a sunset, and the 21:00 departure sees almost no daylight. That choice is usually made on price and arrival time alone; the planner adds the view as a third column.</p>
<div class="show-grid two" style="margin:26px 0">
  <figure class="fig" style="margin:0" data-lb="dk" data-full="../assets/img2/dusk-plane.webp" data-cap="The 07:00 departure: an American Airlines Boeing 787-9, the light along the route and seat 43A on the seat map"><img src="../assets/img2/dusk-plane.webp" alt="The aircraft, light chart and seat map for the 07:00 departure" loading="lazy"><figcaption>The aircraft on the route, the light along it, and the recommended seat.</figcaption></figure>
  <figure class="fig" style="margin:0" data-lb="dk" data-full="../assets/img2/dusk-window.webp" data-cap="The view from seat 43A as the sun comes up"><img src="../assets/img2/dusk-window.webp" alt="The window view from seat 43A at sunrise" loading="lazy"><figcaption>Seat 43A: the sun just above the horizon.</figcaption></figure>
</div>

<h2 id="role"><span class="k">06</span>My role &amp; tools</h2>
<p>Solo project: concept, data, interface and 3D. JavaScript, three.js, SunCalc, Python for the data builds.</p>
<div class="callout">A planning aid, not a schedule: departure times are simulated and cabin layouts are typical, so real routings, seats and aircraft vary. No prices or availability; it links out to the airline to check.</div>
<div class="lb" role="dialog" aria-modal="true"><div class="lb-top"><button class="ib lb-close" aria-label="Close"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3l10 10M13 3L3 13"/></svg></button></div><button class="ib lb-nav p" aria-label="Previous"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M10 3L5 8l5 5"/></svg></button><img alt=""><button class="ib lb-nav n" aria-label="Next"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 3l5 5-5 5"/></svg></button><div class="lb-cap"></div></div>
'''
case("dusk", "Dusk Till Dawn",
     "A window-seat planner for long flights: compare departure times by the light outside, see the aircraft that flies the route, then walk its 3D cabin to your seat and look out.",
     [("3,882", "airports with scheduled service"), ("13", "aircraft types from published dimensions"), ("95", "airline liveries")],
     [("Year", "Nov–Dec 2026"), ("Began as", "30 Day Map Challenge"), ("Role", "Solo"), ("Stack", "three.js · SunCalc · BTS data")],
     "https://terryboxuanxu.github.io/dusk-till-dawn/",
     dict(video="dusk-demo.mp4", poster="dusk-demo.webp", hero="dusk-hero.webp", url="terryboxuanxu.github.io/dusk-till-dawn",
          notes=["Search any pair of airports with scheduled service, pick a date and what matters most: sunrise, the city view or sleep.",
                 "Each simulated departure is scored by the light along the route: 07:00 gives a sunrise on the left, 12:00 a sunset, 21:00 almost no daylight.",
                 "The light along the route shows when the sun rises and sets and which side it is on, with a recommended seat on a typical seat map.",
                 "Carrier and aircraft come from the route's BTS history: here an American Airlines Boeing 787-9, drawn from published dimensions with an illustrative livery.",
                 "A walkable 3D cabin built from a typical layout for the type. Drag to look around, walk forward or back, and choose a window.",
                 "The window plays the flight from takeoff to landing for that seat, with the sun where it would be at each point of the route."]),
     None,
     [("question", "Question"), ("origin", "Where it started"), ("data", "Data"), ("method", "Method"), ("findings", "What it shows"), ("role", "Role &amp; tools")],
     dusk_body, ("marketglass.html", "MarketGlass"))


# ---------- Product case studies ----------
mg_body = f'''
<h2 id="why"><span class="k">01</span>Why I built it</h2>
<p>I wanted practice at a decision made under uncertainty: buy, sell or wait, without real money and without hindsight. Most simulators show the whole chart at once, and the moment you can see what happened next, the exercise stops being a decision. MarketGlass hides the future until you commit.</p>

<h2 id="who"><span class="k">02</span>Who it's for</h2>
<p>Students and new investors (me first) who want repetitions, not a brokerage. It runs in the browser with no account; progress stays in the browser on the published version, or in a local database when run on your own machine.</p>

<h2 id="decisions"><span class="k">03</span>Design decisions</h2>
<ul>
<li><strong>The next open stays hidden until you commit.</strong> A buy or sell fills at the next session's open, which is revealed only afterwards. Skipping a day is also a decision.</li>
<li><strong>Glass only on the controls.</strong> Charts and numbers sit on a quiet dark ground; the frosted glass is kept for buttons, tabs and the navigation, so the eye knows where to act.</li>
<li><strong>Red and green are never alone.</strong> Every gain and loss also carries ▲ or ▼, so the direction reads without colour.</li>
<li><strong>Honest about what is simulated.</strong> Daily prices are real history; the minute-by-minute day is synthetic and says so on screen. Orders are labelled as paper orders everywhere.</li>
<li><strong>Keyboard first.</strong> B to buy, S to sell, → for the next day; 1–3 to answer a question.</li>
</ul>

<h2 id="inside"><span class="k">04</span>What's inside</h2>
<div class="flow"><div><small>Practice</small><b>Historical replay</b><span>Five stocks, 501 sessions each, $1,000 of paper money</span></div><div><small>Practice</small><b>Question bank</b><span>600 chart questions in three levels, with feedback</span></div><div><small>Markets</small><b>Multi-chart</b><span>A watch grid of several stocks side by side</span></div><div><small>Markets</small><b>Stock details</b><span>A simulated day in 390 minute bars with an order ticket</span></div></div>
<div class="show-grid two" style="margin:26px 0">
  <figure class="fig" style="margin:0" data-lb="mgc" data-full="../assets/img2/marketglass-quiz.webp" data-cap="Question bank: Beginner, Advanced and Expert, 200 questions each"><img src="../assets/img2/marketglass-quiz.webp" alt="MarketGlass question bank" loading="lazy"><figcaption>Question bank: three levels of 200 questions.</figcaption></figure>
  <figure class="fig" style="margin:0" data-lb="mgc" data-full="../assets/img2/marketglass-minute.webp" data-cap="A synthetic trading day in one-minute bars, with a paper order ticket"><img src="../assets/img2/marketglass-minute.webp" alt="MarketGlass minute simulation" loading="lazy"><figcaption>Minute simulation with a paper order ticket.</figcaption></figure>
</div>

<h2 id="cut"><span class="k">05</span>What I left out</h2>
<p>No real orders, no broker connection, no price predictions and no news feed in the practice modes. Each would make the tool feel more like an app for trading and less like a place to practise, which is the point.</p>

<h2 id="role"><span class="k">06</span>My role &amp; tools</h2>
<p>Solo side project: the problem, the interaction and visual design, and the build. It runs as a static web page, with a small local server for storage and the simulated minute data. The interface switches between English and Chinese.</p>
<div class="callout">A learning tool, not investment advice. Daily prices are historical; minute data in the simulation are generated, not real quotes.</div>
{LB}
'''
case("marketglass", "MarketGlass",
     "A paper-trading simulator that replays real daily prices one session at a time, so every buy or sell is a decision made without hindsight.",
     [("501", "real sessions per stock"), ("600", "chart questions in three levels"), ("$0", "real money: paper trading only")],
     [("Year", "Dec 2026"), ("Type", "Side project · web app"), ("Role", "Solo: product and design"), ("Runs", "In the browser · no account")],
     "https://terryboxuanxu.github.io/personal_stock_trader/",
     dict(video="marketglass-demo.mp4", poster="marketglass-demo.webp", hero="marketglass-hero.webp", url="terryboxuanxu.github.io/personal_stock_trader",
          notes=["Five large U.S. stocks, each with 501 real trading sessions. You start with $1,000 of paper money and see only the past.",
                 "Pick an amount and press Buy: the order fills at the next session's open, revealed only after you commit. Skip ahead one session at a time, then sell.",
                 "Apple, Meta, Microsoft, NVIDIA and Tesla. Every move is shown in green or red and with ▲ or ▼, so direction never depends on colour alone.",
                 "Three levels of 200 questions: read the chart, pick the next close from three answers, and see right away whether you were right.",
                 "A simulated trading day of 390 one-minute bars, one every five seconds, with a paper order ticket. The minute prices are synthetic and labelled as such."]),
     dict(url="terryboxuanxu.github.io/personal_stock_trader", note="The published version runs inside this page: historical replay, the question bank and paper orders, with progress kept in your browser.", size="Static version · no account needed"),
     [("why", "Why"), ("who", "Who it's for"), ("decisions", "Decisions"), ("inside", "What's inside"), ("cut", "What I left out"), ("role", "Role &amp; tools")],
     mg_body, ("nocturne.html", "Nocturne"), back=("../products.html", "← Products"), active="products")

noc_body = f'''
<h2 id="why"><span class="k">01</span>Why</h2>
<p>Tasks, workouts, body measurements, meals, study time and money usually live in five different apps, each with its own look and its own habits to keep up. Nocturne puts them in one console that opens on a single word, a statue and a line to start the day, then gets out of the way.</p>

<h2 id="privacy"><span class="k">02</span>How it is shown here</h2>
<p>The console holds my own records, so the app itself stays private. Everything on this page is design work from the Figma file: frames, specs and prototypes filled with fictional demo data. No screen shows a real record.</p>

<h2 id="system"><span class="k">03</span>The system</h2>
<p>One ink, white at fixed opacities, and glass reserved for surfaces you can touch. A single typeface at a few weights, tabular numerals for anything that counts, one motion curve. The foundations and components sit in one Figma file and drive both the desktop console and the iOS app, so the two feel like one product.</p>
<figure class="fig" data-lb="nc" data-full="../assets/img2/noc-foundations.webp" data-cap="Foundations: colour, type, radius, spacing and the glass recipe"><img src="../assets/img2/noc-foundations.webp" alt="Nocturne foundations: colour, type, radius, spacing and glass" loading="lazy"><figcaption>Foundations: colour, type, radius, spacing and the glass recipe.</figcaption></figure>
<figure class="fig" data-lb="nc" data-full="../assets/img2/noc-components.webp" data-cap="Components shared by both platforms"><img src="../assets/img2/noc-components.webp" alt="Nocturne components: buttons, segmented control, chips, task row, stat tile, icons, tab bar and progress ring" loading="lazy"><figcaption>Components shared by the desktop console and the iOS app.</figcaption></figure>

<h2 id="desktop"><span class="k">04</span>Desktop console</h2>
<p>Seven modules on one dock: To-do, Goals, Workouts, Body metrics, Meals, Study and Finances. Each page leads with the two or three numbers that matter that day, then the detail. A command palette (Ctrl+K, or ⌘K on a Mac) jumps to any page or creates any record without the mouse.</p>
<figure class="fig" data-lb="nc" data-full="../assets/img2/noc-desktop.webp" data-cap="Desktop frames: Home, Finances, To-do and Body metrics"><img src="../assets/img2/noc-desktop.webp" alt="Nocturne desktop frames: Home, Finances, To-do and Body metrics" loading="lazy"><figcaption>Desktop frames with demo data.</figcaption></figure>

<h2 id="ios"><span class="k">05</span>iOS companion</h2>
<p>The phone app is redrawn for one hand rather than shrunk: four tabs and a raised add button in the middle, a lock-screen widget with the day's progress, a focus timer for study, and a transaction sheet with its own keypad. It is designed in Figma and linked as a clickable prototype, in the same system as the console.</p>
<figure class="fig" data-lb="nc" data-full="../assets/img2/noc-ios.webp" data-cap="iOS frames linked as a prototype"><img src="../assets/img2/noc-ios.webp" alt="Nocturne iOS frames linked as a prototype" loading="lazy"><figcaption>iOS frames, linked as a prototype.</figcaption></figure>
<figure class="fig" data-lb="nc" data-full="../assets/img2/noc-redline.webp" data-cap="Spacing specs on the Money screen"><img src="../assets/img2/noc-redline.webp" alt="Spacing specs on the Money screen" loading="lazy"><figcaption>Specs on the Money screen: 20 pt margins, 12 pt between cards.</figcaption></figure>

<h2 id="role"><span class="k">06</span>My role</h2>
<p>Solo side project: product, interface and design system for both platforms. The desktop console runs as a private web app; the iOS companion is a Figma design and prototype.</p>
<div class="callout">All names, numbers and entries shown are fictional demo data.</div>
{LB}
'''
if os.path.exists(SITE + "tools/demo-steps/nocturne.json"):
    case("nocturne", "Nocturne",
         "A private console for the day, with an iOS companion app in the same design system. Shown as design files and prototypes with fictional demo data.",
         [("7", "modules in one console"), ("2", "platforms, one design system"), ("0", "real records shown")],
         [("Year", "2026"), ("Type", "Side project · desktop and iOS design"), ("Role", "Solo: product, UI, design system"), ("Tools", "Figma"), ("Data", "Fictional demo data")],
         None,
         dict(video="nocturne-demo.mp4", poster="nocturne-demo.webp", hero="noc-canvas.webp", rec="Desktop console and iOS prototype, with fictional demo data.",
              notes=["The console opens on a word, a classical statue and a quote, chosen fresh each day, before any numbers.",
                     "Tasks with due dates and priorities. Checking one off moves the ring; overdue and upcoming counts sit beside it.",
                     "The month's income, spending and net, spending by category and every transaction, with transfers between your own accounts left out.",
                     "A command palette: type a few letters to jump to a page or create a record.",
                     "The companion keeps the same ink, glass and type, redrawn for a 390-point screen. The lock-screen widget opens Today.",
                     "Four tabs, with a raised button in the middle for anything new. Each screen is a Figma frame, linked as a prototype.",
                     "The transaction sheet slides up over any tab with its own keypad, and the new entry lands at the top of the list."]),
         None,
         [("why", "Why"), ("privacy", "How it is shown"), ("system", "The system"), ("desktop", "Desktop console"), ("ios", "iOS companion"), ("role", "Role")],
         noc_body, ("parking.html", "Downtown Parking Footprint"), back=("../products.html", "← Products"), active="products")

# MediLink now lives in the flipbook; keep the old URL working
open(SITE + "projects/medilink.html", "w").write('<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=../architecture.html#medilink"><link rel="canonical" href="../architecture.html#medilink"><title>MediLink</title><a href="../architecture.html#medilink">MediLink</a>')
print("done")
