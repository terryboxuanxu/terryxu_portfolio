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
LINKEDIN = "https://www.linkedin.com/in/terry-boxuan-xu-aias-7616881b5/"
CV_PDF = "assets/docs/Terry_Boxuan_Xu_Resume.pdf"   # Terry's own résumé (Transportation & Urban Analytics, EN), published with their OK

# Runs before first paint: flags (reduced motion, cross-document View Transitions) and the shared-element
# hand-off. A link with data-vt names its [data-vt-name] children only for the navigation it starts, so the
# destination's matching element (named statically) morphs out of it; going back does the reverse.
# Arriving from another page of the site: Back/Forward first returns to the saved scroll position (the browser
# restores it only after the new page has been measured), and whatever is already on screen skips its scroll
# reveal, so the morph lands exactly on it.
VT_HEAD = r"""<script>(function(){var d=document.documentElement,rm=false;try{rm=matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){}
d.classList.add('js');try{(new URLSearchParams(location.search).get('test')||'').split(',').forEach(function(k){if(/^(native|calm|light)$/.test(k))d.classList.add('t-'+k)})}catch(e){}
if(rm)d.classList.add('rm');if('PageSwapEvent' in window&&!rm)d.classList.add('xvt');
try{if(sessionStorage.getItem('tx-seen'))d.classList.add('seen');else sessionStorage.setItem('tx-seen','1')}catch(e){}
function isWork(u){try{return /\/work\.html$/.test(new URL(u,location.href).pathname)}catch(e){return false}}
function hero(){var b=document.body,h=document.getElementById('hero');return b&&b.dataset.case&&h&&h.classList.contains('cx-hero')?h:null}
function heroName(on){var h=hero();if(!h)return;var bg=h.querySelector('.cx-bg'),w=h.querySelector(':scope > .wrap');if(bg)bg.style.viewTransitionName=on?'vt-img-'+document.body.dataset.case:'';if(w)w.style.viewTransitionName=on?'vt-hero-body':''}
var last=null;document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(a)last=a},true);
function key(u){try{var p=new URL(u,location.href);return p.origin+p.pathname}catch(e){return''}}
function mark(u,pref){var t=key(u),c=pref&&pref.hasAttribute('data-vt')&&key(pref.href)===t?[pref]:[].slice.call(document.querySelectorAll('a[data-vt]')).filter(function(a){return key(a.href)===t});
if(!c.length)return null;var sel=c[0].getAttribute('data-vt'),ns=[].slice.call(sel?document.querySelectorAll(sel):c[0].querySelectorAll('[data-vt-name]'));
ns.forEach(function(n){n.style.viewTransitionName=n.getAttribute('data-vt-name')});return function(){ns.forEach(function(n){n.style.viewTransitionName=''})}}
addEventListener('pageswap',function(e){try{sessionStorage.setItem('tx-y:'+navigation.currentEntry.key,String(Math.round(scrollY)))}catch(x){}if(!e.viewTransition)return;d.classList.add('vt-nav');var en=e.activation&&e.activation.entry;if(!en)return;
var u=new URL(en.url);if(u.hash&&/\/projects\//.test(u.pathname))return;mark(en.url,last);
var h=hero();if(h&&isWork(en.url)&&h.getBoundingClientRect().bottom>120)heroName(1)});
addEventListener('pageshow',function(){heroName(0)});
addEventListener('pagereveal',function(e){if(!e.viewTransition){d.classList.remove('vt-nav');return}d.classList.add('vt-nav');var off=function(){d.classList.remove('vt-nav')};e.viewTransition.finished.then(off,off);
var f=window.navigation&&navigation.activation&&navigation.activation.from;if(!f)return;
if(navigation.activation.navigationType==='traverse'){try{var y=+sessionStorage.getItem('tx-y:'+navigation.currentEntry.key);if(y>0)scrollTo({top:y,behavior:'instant'})}catch(x){}}
var vh=innerHeight,q=[];[].forEach.call(document.querySelectorAll('.rv,.rv-line'),function(el){var r=el.getBoundingClientRect();if(r.bottom<=0||r.top>=vh)return;var t=el.classList.contains('rv')?[el]:[].slice.call(el.children);t.forEach(function(n){n.style.transition='none';q.push(n)});if(t[0]===el)el.classList.remove('rv');else el.classList.add('in')});
if(q.length){d.offsetWidth;requestAnimationFrame(function(){requestAnimationFrame(function(){q.forEach(function(n){n.style.transition=''})})})}var c=mark(f.url,null);if(c)e.viewTransition.finished.then(c,c);
var h=hero();if(h&&!location.hash&&isWork(f.url)){heroName(1);var z=function(){heroName(0)};e.viewTransition.finished.then(z,z)}});
})();</script>"""

def page(path, title, desc, body, active="", plans=True, extra_head="", case_slug=""):
    depth = path.count("/")
    R = "../" * depth
    nav_items = [("index.html", "Home", "home"), ("work.html", "Work", "work"), ("architecture.html", "Architecture", "arch"),
                 ("skills.html", "Skills", "skills"), ("resume.html", "Résumé", "resume")]
    nav = "".join(f'<a class="link{" active" if k == active else ""}" href="{R}{h}">{t}</a>' for h, t, k in nav_items)
    # v6: headings rise line by line out of a mask, leads fade up line by line (assets/js/motion.js)
    body = re.sub(r'<h2 class="(h2|metal) rv(?: d\d)?"', r'<h2 class="\1" data-split', body)
    body = re.sub(r'<p class="(lead|big) rv(?: d\d)?"', r'<p class="\1" data-split="fade"', body)
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://terryboxuanxu.github.io/terryxu_portfolio/assets/img2/og.jpg?v=7">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:type" content="website">
<meta property="og:url" content="https://terryboxuanxu.github.io/terryxu_portfolio/{'' if path == 'index.html' else path}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#08090a">
<link rel="icon" href="{R}assets/img2/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{R}assets/css/main.css?v={VER}">
<link rel="expect" href="#end" blocking="render">
{VT_HEAD}
{extra_head}
</head>
<body data-root="{R}" data-av="{AV}"{f' data-case="{case_slug}"' if case_slug else ''}>
<div class="bg" aria-hidden="true"></div>
<div class="progress" aria-hidden="true"></div>
<nav class="nav" aria-label="Main"><a href="{R}index.html" aria-label="Home" class="mark">{sig("n", "")}</a>{nav}</nav>
<main>
{body}
</main>
<footer><div class="wrap"><div class="obs"><b>Observation</b><span id="obs"></span></div><div>© 2026 Terry Boxuan Xu · Philadelphia</div></div></footer>
<button class="to-top" aria-label="Back to top"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 13V3M4 7l4-4 4 4"/></svg></button>
<script src="{R}assets/js/bg.js?v={VER}" defer></script>
<script src="{R}assets/vendor/lenis-1.3.8.min.js" defer></script>
<script src="{R}assets/vendor/gsap-3.15.1/gsap.min.js" defer></script>
<script src="{R}assets/vendor/gsap-3.15.1/ScrollTrigger.min.js" defer></script>
<script src="{R}assets/vendor/gsap-3.15.1/SplitText.min.js" defer></script>
<script src="{R}assets/js/main.js?v={VER}" defer></script>
<i id="end" aria-hidden="true"></i>
<script src="{R}assets/js/motion.js?v={VER}" defer></script>
</body>
</html>
'''
    os.makedirs(os.path.dirname(SITE + path) or SITE, exist_ok=True)
    open(SITE + path, "w").write(html)
    print("wrote", path, len(html))

def browser(url, inner, vt=""):
    # no fake address bar over app screenshots; vt names the frame for the card -> case-hero morph
    a = f' id="m-{vt}" data-vt-name="vt-img-{vt}"' if vt else ""
    return f'<div class="browser"{a}>{inner}</div>'

def cnt(v):
    """A stat that counts up from zero when it comes into view (main.js reads data-count / data-suf)."""
    m = re.fullmatch(r'([\d,]*\.?\d+)(\s?[%A-Za-z]+)?', v)
    if not m or float(m.group(1).replace(",", "")) == 0:
        return f"<b>{v}</b>"
    suf = f' data-suf="{m.group(2)}"' if m.group(2) else ""
    return f'<b data-count="{m.group(1).replace(",", "")}"{suf}>{v}</b>'

# Headline numbers used on the home page and in the share image. Change a number here when a project updates.
PROOF = [("projects/parking.html", "13,346", "surface parking lots measured across 50 U.S. downtowns", "Downtown Parking Footprint"),
         ("projects/heatscape.html", "51%", "of downtown sidewalk in direct sun at 3 PM in July once LiDAR trees are counted, down from 87%", "HeatScape"),
         ("work.html#travel", "5.6M", "residents represented in a weighted household travel survey analysis", "Who Drives, Who Walks")]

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
cities = json.load(open(SITE + "assets/data/cities-lived.json"))
pins = "".join(f'<div class="pin{" now below" if c["name"] == "Philadelphia" else ""}" style="left:{c["x"]*100:.2f}%;top:{c["y"]*100:.2f}%"><i></i><span>{c["name"]}</span></div>' for c in cities)

proof_rows = "".join(f'<a class="proof-row rv d{i + 3}" href="{h}">{cnt(n)}<span>{t}</span><small>{p} {ARROW}</small></a>' for i, (h, n, t, p) in enumerate(PROOF))
home = f'''
<header class="hero hero-v5 hero-v6" id="hero" data-hero>
  <div class="wrap hero-cols">
   <div class="hero-main">
    <div class="rv">{sig("h", "", anim=True)}</div>
    <span class="label rv d1">Transportation data analyst</span>
    <h1 class="display"><span class="rv-line"><span class="metal">Reading how</span></span><span class="rv-line"><span class="metal">cities <b>move.</b></span></span></h1>
    <p class="lead rv d2">I'm Terry Boxuan Xu, trained as an architect and finishing a Master of Urban Spatial Analytics at the University of Pennsylvania. I use SQL, Python, R and ArcGIS to measure how people park, walk, ride and fly through cities, and turn the numbers into answers planners can check.</p>
    <div class="btns rv d3"><a class="btn solid" href="work.html">See the work {ARROW}</a><a class="btn" href="resume.html">Résumé</a><a class="btn ghost" href="#contact">Get in touch</a></div>
    <div class="hero-meta rv d4"><div>Now<b>MUSA, Penn · May 2027</b></div><div>Before<b>B.Arch, Syracuse · 2026</b></div><div>Looking for<b>Transportation data analyst roles</b></div></div>
   </div>
   <aside class="proof" aria-label="Selected results">
    <span class="label rv d2">Selected results</span>
    {proof_rows}
   </aside>
  </div>
  <a class="scroll-cue rv d5" href="#bring" aria-label="Scroll down"><i></i></a>
</header>

<section class="statement" id="bring">
  <div class="wrap">
    <span class="label rv">What I bring</span>
    <p class="big rv d1">I learned to design one building at a time; now I measure how whole cities move. <em>Data can show where people park, walk and get hurt. Reading why takes someone who has drawn the street.</em> That spatial judgment is what I bring from architecture.</p>
    <div class="cols rv d2">
      <div><span class="n">01</span><h4>Spatial judgment</h4><p>Site analysis, circulation and transfer design from five years of architecture. I check a number against the street before I trust it.</p></div>
      <div><span class="n">02</span><h4>Checked analysis</h4><p>SQL, Python and R on census, travel-survey, crash, LiDAR and open map data, with the method and its limits written next to every result.</p></div>
      <div><span class="n">03</span><h4>Clear answers</h4><p>Maps, interactive tools, drawings and reports made so a planner, a client or the public can act on the result.</p></div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="sec-head"><div><span class="label rv">Work</span><h2 class="h2 rv d1">Three directions,<br>one way of seeing.</h2></div><p class="rv d2">Start with transportation, where I am heading. Each project page says what the question was, which data it used, what I found, where the method stops, and which part was mine.</p></div>
    <div class="doors three">
      <a class="door panel rv" href="work.html#transport"><img class="as-is" src="assets/img2/door-parking.webp" alt="" loading="lazy" style="object-position:62% 50%"><div class="in-d"><span class="label">01</span><div><h3 class="metal">Transportation &amp; mobility</h3><p>Downtown parking, shade on the walk, crash risk near schools and how a region travels.</p></div><span class="arrow">{ARROW}</span></div></a>
      <a class="door panel rv d1" href="work.html#air"><img src="assets/img2/door-dusk.webp" alt="" loading="lazy" style="object-position:60% 50%"><div class="in-d"><span class="label">02</span><div><h3 class="metal">Air travel &amp; transit hubs</h3><p>A route study for 283 U.S. airports from public airline data, and a Beijing transit hub reorganised around transfers.</p></div><span class="arrow">{ARROW}</span></div></a>
      <a class="door panel rv d2" href="architecture.html"><img src="assets/img2/medilink-model-2.webp" alt="" loading="lazy" style="object-position:50% 30%"><div class="in-d"><span class="label">03</span><div><h3 class="metal">Architecture</h3><p>Five years of studio work, led by MediLink, an adaptive hospital for London.</p></div><span class="arrow">{ARROW}</span></div></a>
    </div>
    <p class="doors-more rv"><a href="work.html#courses">Maps and coursework</a><span>·</span><a href="work.html#side">Side projects</a><span>·</span><a href="skills.html">Skills</a></p>
  </div>
</section>

<section class="now" id="now">
  <div class="wrap xp">
    <div><span class="label rv">Now</span><h2 class="h2 rv d1" style="margin-top:22px">What I'm<br>working on.</h2></div>
    <div class="xp-list">
      <div class="xp-row rv"><span class="when">Winter 2026–27</span><div><h4>Philadelphia transportation data in SQL, Python and Excel</h4><p>A winter project on bike-share and transit data, and a deeper pass through transportation planning methods.</p></div><span class="where">Self-directed</span></div>
      <div class="xp-row rv d1"><span class="when">Spring 2027</span><div><h4>Smart Cities Practicum</h4><p>A semester-long analysis for a public-sector client, from the brief to the delivered tool.</p></div><span class="where">MUSA 8010, Penn</span></div>
      <div class="xp-row rv d2"><span class="when">From June 2027</span><div><h4>Transportation data analyst roles</h4><p>Planning consultancies, transit agencies and mobility data teams.</p></div><span class="where">Open to talk</span></div>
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
    <div><span class="label rv">Experience</span><h2 class="h2 rv d1" style="margin-top:22px">Experience &amp;<br>education</h2></div>
    <div class="xp-list">
      <div class="xp-row rv"><span class="when">2026 — 2027</span><div><h4>Master of Urban Spatial Analytics</h4><p>Weitzman School of Design · MUSA Program Scholarship</p></div><span class="where">University of Pennsylvania</span></div>
      <div class="xp-row rv d1"><span class="when">Nov 2026 — now</span><div><h4>Marketing Team Assistant</h4><p>Graphic design for International Student &amp; Scholar Services (ISSS), International Center</p></div><span class="where">University of Pennsylvania</span></div>
      <div class="xp-row rv d2"><span class="when">2021 — 2026</span><div><h4>Bachelor of Architecture, minor in Real Estate</h4><p>Dean's List every year · Nominated for the James A. Britton Memorial Award, 2026</p></div><span class="where">Syracuse University</span></div>
      <div class="xp-row rv d3"><span class="when">Jan — May 2026</span><div><h4>Research Studio Assistant</h4><p>Studio publications, graphics and model photography for the Directed Research studio</p></div><span class="where">Syracuse Architecture</span></div>
      <div class="xp-row rv d4"><span class="when">May — Aug 2024</span><div><h4>Summer Intern</h4><p>Nursing home and hospital, hot spring hotel, geology museum and café projects; client meetings</p></div><span class="where">WAY Studio, Beijing</span></div>
    </div>
  </div>
</section>

<section id="contact" class="contact">
  <div class="wrap">
    <span class="label rv">Contact</span>
    <div class="rv d1 mail-wrap"><a class="big-mail metal" href="mailto:terryxu0515@gmail.com" data-copy="terryxu0515@gmail.com">terryxu0515@gmail.com</a></div>
    <p class="mail-hint rv d1">Click the address to copy it, or <a href="mailto:terryxu0515@gmail.com">open your mail app</a>.</p>
    <div class="btns rv d2" style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn" href="resume.html">Résumé {ARROW}</a><a class="btn" href="{CV_PDF}" download>Résumé PDF ↓</a><a class="btn" href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn {EXT}</a><a class="btn" href="https://github.com/terryboxuanxu" target="_blank" rel="noopener">GitHub {EXT}</a></div>
  </div>
</section>
'''
page("index.html", "Terry Boxuan Xu · Transportation Data Analyst",
     "Terry Boxuan Xu, transportation data analyst: SQL, Python, R and ArcGIS on parking, walking, crash and travel-survey data. Master of Urban Spatial Analytics, University of Pennsylvania, May 2027.", home, "home")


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




# =====================================================================
# PRODUCTS
# =====================================================================
LB = '''<div class="lb" role="dialog" aria-modal="true"><div class="lb-top"><button class="ib lb-close" aria-label="Close"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3l10 10M13 3L3 13"/></svg></button></div><button class="ib lb-nav p" aria-label="Previous"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M10 3L5 8l5 5"/></svg></button><img alt=""><button class="ib lb-nav n" aria-label="Next"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 3l5 5-5 5"/></svg></button><div class="lb-cap"></div></div>'''

def crash_chart():
    # Pedestrian screen (2023-25 test years): share of street-years with a pedestrian crash that the top-5% screen flagged.
    rows = [("High-income tracts", 25.0, "31 of 124"), ("Low-income tracts", 17.9, "36 of 201"), ("District high schools", 27.9, "24 of 86"), ("District K–8 schools", 10.5, "18 of 172")]
    aria = 'role="img" aria-label="Share of street-years with a pedestrian crash that the screen flagged: 25.0% in high-income tracts, 17.9% in low-income tracts, 27.9% at district high schools, 10.5% at district K–8 schools"'
    hi = lambda lab: " hi" if "Low" in lab or "K–8" in lab else ""
    # wide: labels left of the bars
    W, L, R, T, rh = 560, 170, 90, 30, 46
    H = T + rh * len(rows) + 34
    x = lambda v: L + (W - L - R) * v / 40
    g = "".join(f'<line x1="{x(v):.1f}" y1="{T-8}" x2="{x(v):.1f}" y2="{T + rh*len(rows)}" class="gl"/><text x="{x(v):.1f}" y="{T + rh*len(rows) + 22}" class="tk" text-anchor="middle">{v}%</text>' for v in (0, 10, 20, 30, 40))
    b = ""
    for i, (lab, v, n) in enumerate(rows):
        y = T + i * rh + 8
        b += f'<text x="{L-14}" y="{y+17}" class="lb2" text-anchor="end">{lab}</text><rect x="{L}" y="{y}" width="{x(v)-L:.1f}" height="24" rx="3" class="bar{hi(lab)}"/><text x="{x(v)+8:.1f}" y="{y+17}" class="val"><tspan class="num">{v}</tspan>% <tspan class="sub">{n}</tspan></text>'
        if i == 1: b += f'<line x1="{L-150}" y1="{y+rh-3}" x2="{W-10}" y2="{y+rh-3}" class="sep"/>'
    wide = f'<svg class="crash-chart wide" viewBox="0 0 {W} {H}" {aria}>{g}{b}</svg>'
    # narrow (phones): label above each bar
    W2, R2, rh2 = 340, 100, 52
    x2 = lambda v: (W2 - R2) * v / 40
    b2 = ""
    for i, (lab, v, n) in enumerate(rows):
        y = 6 + i * rh2 + (10 if i > 1 else 0)
        b2 += f'<text x="0" y="{y+12}" class="lb2">{lab}</text><rect x="0" y="{y+20}" width="{x2(v):.1f}" height="18" rx="3" class="bar{hi(lab)}"/><text x="{x2(v)+8:.1f}" y="{y+34}" class="val"><tspan class="num">{v}</tspan>% <tspan class="sub">{n}</tspan></text>'
    H2 = 6 + len(rows) * rh2 + 14
    narrow = f'<svg class="crash-chart narrow" viewBox="0 0 {W2} {H2}" {aria}>{b2}</svg>'
    return wide + narrow

def side_card(href, img, small, title, text, d=""):
    slug = href.split("/")[-1].split(".")[0]
    return f'<a class="side-card panel rv {d}" href="{href}" data-vt><div class="im" data-vt-name="vt-img-{slug}"><img src="assets/img2/{img}" alt="" loading="lazy"></div><div class="bd"><small>{small}</small><h4 data-vt-name="vt-{slug}">{title}</h4><p>{text}</p></div><span class="ib">{ARROW}</span></a>'

work = f'''
<header class="page-hero work-hero" id="hero" data-hero>
  <div class="wrap">
    <span class="label rv">Work</span>
    <h1 class="display"><span class="rv-line"><span class="metal">Questions about</span></span><span class="rv-line"><span class="metal">how people <b>move.</b></span></span></h1>
    <p class="lead rv d2">Transportation and mobility first, then air travel, then maps and coursework. Each case study states the question, the data, the result, where the method stops, and which part was mine.</p>
    <nav class="jump rv d3" aria-label="Sections"><a href="#transport"><span>01</span>Transportation &amp; mobility</a><a href="#air"><span>02</span>Air travel &amp; hubs</a><a href="#courses"><span>03</span>Maps &amp; coursework</a><a href="architecture.html"><span>04</span>Architecture</a><a href="#side"><span>+</span>Side projects</a></nav>
  </div>
</header>

<section class="group" id="transport" data-way="01|Transportation &amp; mobility">
  <div class="wrap">
    <div class="group-head"><span class="label rv">01 · Transportation &amp; mobility</span><h2 class="h2 rv d1">Where people park,<br>walk and cross.</h2><p class="rv d2">Street-level questions about land, comfort and safety, measured with one consistent method and drawn so the answer can be checked.</p></div>
    <div class="cover-feature panel rv" data-pv-host data-way-item>
      <div class="cf-in">
        <span class="label">Featured · Web app and data story · MUSA 6950 · Solo</span>
        <h2 class="metal" id="cover-title" data-vt-name="vt-parking">Downtown Parking Footprint</h2>
        <p>How much of America's downtowns is surface parking, and how much of it sits a short walk from rail. Measured lot by lot in 50 cities with one rule, read against rail walk zones and parking policy, screened for redevelopment and checked against the Parking Reform Network's map. A guided story opens in front of the map.</p>
        <div class="cf-stats"><span>{cnt("50")}downtowns</span><span>{cnt("13,346")}lots measured</span><span>{cnt("30%")}within a 5-minute walk of rail</span></div>
        <div class="btns"><a class="btn solid" href="projects/parking.html" data-vt="#cover-title,#cover-shot">Case study {ARROW}</a><a class="btn" href="projects/parking.html#demo">Watch the demo</a><a class="btn ghost" href="https://terryboxuanxu.github.io/downtown-parking-footprint/" target="_blank" rel="noopener">Open the app {EXT}</a></div>
      </div>
      <a class="cf-shot" id="cover-shot" data-vt-name="vt-img-parking" href="projects/parking.html#demo" aria-label="Watch the Downtown Parking Footprint demo">{browser("terryboxuanxu.github.io/downtown-parking-footprint", pv("parking-story.webp", "parking-story.mp4", "The Downtown Parking Footprint story: 5,407 acres of surface parking in 50 downtowns, then St. Louis lot by lot"))}</a>
    </div>

    <article class="show" id="heatscape" data-way-item>
      <div class="show-head">
        <span class="idx rv">02</span>
        <div><h2 class="metal rv d1" id="t-heatscape" data-vt-name="vt-heatscape">HeatScape</h2><p class="rv d2">How much of a downtown walk is in direct sun, and how much a few extra minutes can save. Building heights and tree crowns come from USGS LiDAR for thirty downtowns; a time-aware router compares the shortest walk with the shadiest in summer and the sunniest in winter, and a ten-slide story reads the results across all thirty.</p><div class="chips rv d3" style="margin-top:16px"><span class="chip">Pedestrian routing</span><span class="chip">LiDAR · 3DEP</span><span class="chip">OSMnx</span><span class="chip">Random forest</span><span class="chip">MUSA 5500 · Solo</span></div></div>
        <div class="act rv d2"><a class="btn solid" href="projects/heatscape.html" data-vt="#t-heatscape,#m-heatscape">Case study {ARROW}</a><a class="btn" href="https://terryboxuanxu.github.io/Geospatial-Heatscape/dist/" target="_blank" rel="noopener">Open the app {EXT}</a></div>
      </div>
      <div class="show-grid">
        <a class="rv" href="projects/heatscape.html#demo" data-pv-host aria-label="Watch the HeatScape demo">{browser("terryboxuanxu.github.io/Geospatial-Heatscape", pv("heat-story.webp", "heat-story.mp4", "The HeatScape story: Philadelphia rebuilt in 3D from LiDAR, then shadows swept across it every 15 minutes"), "heatscape")}</a>
        <div class="show-side">
          <div class="shot rv d1" data-lb="heat" data-full="assets/img2/heat-walk.webp" data-cap="Philadelphia, 3 PM on July 15: the fastest walk from the Museum of Art to the Liberty Bell spends 15.7 of its 45 minutes in direct sun"><img src="assets/img2/heat-walk.webp" alt="The fastest walk from the Philadelphia Museum of Art to the Liberty Bell on a 3D map of shade" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
          <div class="shot rv d2" data-lb="heat" data-full="assets/img2/heat-dc.webp" data-cap="Washington, 3 PM in July: Union Station to the National Air and Space Museum, 3.6 minutes less direct sun for 42 seconds more walking"><img src="assets/img2/heat-dc.webp" alt="HeatScape comparing the shadiest and the shortest walk in Washington" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
        </div>
      </div>
      <div class="stats rv"><div><b data-count="30">30</b><span>U.S. downtowns</span></div><div>{cnt("51%")}<span>of sidewalk in direct sun at 3 PM in July with trees counted, 87% without</span></div><div>{cnt("18.6B")}<span>LiDAR points read</span></div><div>{cnt("8.4 min")}<span>less sun for 1.8 min more walking, Philadelphia example</span></div></div>
    </article>

    <article class="show" id="crash" data-way-item>
      <div class="show-head">
        <span class="idx rv">03</span>
        <div><h2 class="metal rv d1">School-Street Crash Screening</h2><p class="rv d2">Which streets around Philadelphia's schools should the city's transportation team look at first? Our team forecast school-hour crashes for 1,826 campus–street pairs around 456 campuses, trained on 2016–22 and tested on 2023–25, then asked which schools the screen would overlook.</p><div class="chips rv d3" style="margin-top:16px"><span class="chip">PennDOT crash records</span><span class="chip">Poisson regression</span><span class="chip">Out-of-time test</span><span class="chip">Equity check</span><span class="chip">MUSA 5080 · Team of four</span></div></div>
        <div class="act rv d2"><a class="btn solid" href="https://dogzzl1xy.github.io/ppa_final/" target="_blank" rel="noopener">Read the report {EXT}</a></div>
      </div>
      <div class="crash-grid">
        <figure class="panel crash-fig rv"><figcaption><small>Pedestrian screen, 2023–25 test years</small><b>Share of streets with a pedestrian crash that the top-5% screen flagged</b></figcaption>{crash_chart()}<p class="src">Source: team report, out-of-time test. The screen caught fewer of the affected streets near K–8 schools and in low-income tracts.</p></figure>
        <div class="note panel rv d1"><div class="bd"><small>My part</small><h4>The equity and camera sections, and the repository.</h4><p>I helped shape the question with the team, organised the project repository with a teammate, and revised the report's sections on equity and speed-camera eligibility. The crash models were built and evaluated by my teammates.</p>
          <div class="hts-stats"><div>{cnt("0.80")}<span>AUC, pedestrian model</span></div><div>{cnt("40.3%")}<span>of flagged streets had a crash (8.8% base rate)</span></div><div>{cnt("22.9%")}<span>of crash streets caught by the top 5%</span></div></div></div></div>
      </div>
    </article>

    <article class="show" id="travel" data-way-item>
      <div class="show-head">
        <span class="idx rv">04</span>
        <div><h2 class="metal rv d1">Who Drives, Who Walks</h2><p class="rv d2">A weighted analysis of the DVRPC household travel survey for the Philadelphia region, joining the household, person and trip tables. Below $10,000 a year, 28% of trips are by car and about two in three are on foot or by transit. From $50,000 up, cars carry more than 80%.</p><div class="chips rv d3" style="margin-top:16px"><span class="chip">Household travel survey</span><span class="chip">Expansion weights</span><span class="chip">R</span><span class="chip">CPLN 5500 · with Yogi Patnaik</span></div></div>
      </div>
      <div class="hts-grid">
        <div class="panel hts-chart rv">{hts_chart()}</div>
        <div class="note panel rv d1"><div class="bd"><small>CPLN 5500 · Introduction to Transportation Planning · Fall 2026</small><h4>Income shapes how a region travels.</h4><p>Trips are weighted to represent the region's residents, so each share is a regional estimate rather than a count of survey answers.</p>
          <div class="hts-stats"><div>{cnt("5.6M")}<span>residents represented</span></div><div>{cnt("75 min")}<span>of travel per person per day</span></div><div>{cnt("0.9%")}<span>of trips by bike</span></div></div></div></div>
      </div>
    </article>
  </div>
</section>

<section class="group" id="air" data-way="02|Air travel &amp; hubs">
  <div class="wrap">
    <div class="group-head"><span class="label rv">02 · Air travel &amp; transit hubs</span><h2 class="h2 rv d1">Where people fly,<br>and where they change.</h2><p class="rv d2">Air travel and transfers from the planner's side: which markets already have the travelers for a nonstop, and how a hub moves people between lines.</p></div>
    <article class="show" id="dusk" data-way-item>
      <div class="show-head">
        <span class="idx rv">05</span>
        <div><h2 class="metal rv d1" id="t-dusk" data-vt-name="vt-dusk">Dusk Till Dawn</h2><p class="rv d2">Where should an airport fly next? A route opportunity study for any of 283 U.S. airports from public U.S. DOT ticket and flight data, told as a 12-slide presentation on a globe. For Philadelphia, seven markets already have the travelers for a nonstop several times a week and none today; a backtest checks the rule against the routes airlines went on to fly.</p><div class="chips rv d3" style="margin-top:16px"><span class="chip">Route demand</span><span class="chip">BTS DB1B · T-100</span><span class="chip">DuckDB SQL</span><span class="chip">Backtest</span><span class="chip">Solo</span></div></div>
        <div class="act rv d2"><a class="btn solid" href="projects/dusk.html" data-vt="#t-dusk,#m-dusk">Case study {ARROW}</a><a class="btn" href="https://terryboxuanxu.github.io/dusk-till-dawn/" target="_blank" rel="noopener">Open the study {EXT}</a></div>
      </div>
      <div class="show-grid">
        <a class="rv" href="projects/dusk.html#demo" data-pv-host aria-label="Watch the Dusk Till Dawn demo">{browser("terryboxuanxu.github.io/dusk-till-dawn", pv("dusk-story.webp", "dusk-story.mp4", "Dusk Till Dawn: where should Philadelphia fly next, answered with three routes drawn on a globe"), "dusk")}</a>
        <div class="show-side">
          <div class="shot rv d1" data-lb="dusk" data-full="assets/img2/dusk-rule.webp" data-cap="Is 98 travelers a day enough for a plane? 98 × 7 ÷ (160 seats × 80% full) = 5.4 flights a week: enough for a nonstop several times a week"><img src="assets/img2/dusk-rule.webp" alt="The rule of thumb for Philadelphia–Sacramento: travelers a week against the seats on a plane" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
          <div class="shot rv d2" data-lb="dusk" data-full="assets/img2/dusk-analysis.webp" data-cap="The analysis page for Philadelphia: 19.3 million local trips a year, 87 nonstop markets and seven markets with the demand and no nonstop"><img src="assets/img2/dusk-analysis.webp" alt="The Dusk Till Dawn analysis page for Philadelphia" loading="lazy" style="aspect-ratio:16/10;object-fit:cover"></div>
        </div>
      </div>
      <div class="stats rv"><div>{cnt("283")}<span>U.S. airports, one method</span></div><div>{cnt("7")}<span>Philadelphia markets with the travelers and no nonstop</span></div><div>{cnt("98")}<span>travelers a day each way, Philadelphia–Sacramento</span></div><div><b>59×</b><span>as likely to get a nonstop when rated daily-sized (17.5% vs 0.3%)</span></div></div>
    </article>

    <a class="hub-card panel rv" href="architecture.html#convergent" data-way-item>
      <div class="im"><img src="assets/img2/convergent-bridge.webp" alt="Convergent Axis: the bridge between the train station and the mall, with subway Line 13 passing underneath" loading="lazy"></div>
      <div class="bd"><span class="idx">06</span><small>Urban design · Syracuse Architecture · 2025 · team of three</small><h3 class="metal">Convergent Axis</h3><p>Xizhimen in Beijing links three subway lines and Beijing North Railway Station through a tangle of elevated bridges. The project reorganises transfers and pedestrian routes between the station, the mall and the subway: architecture as a transportation problem.</p><span class="more">Open the drawings {ARROW}</span></div>
    </a>
  </div>
</section>

<section class="group" id="courses" data-way="03|Maps &amp; coursework">
  <div class="wrap">
    <div class="group-head"><span class="label rv">03 · Maps &amp; coursework</span><h2 class="h2 rv d1">Practice in finishing.</h2><p class="rv d2">Static maps for the 30 Day Map Challenge and shorter analyses from Penn courses. Each card states the question and the answer.</p></div>
    <article class="show" id="maps" data-way-item>
      <div class="show-head">
        <span class="idx rv">07</span>
        <div><h2 class="metal rv d1">30 Day Map Challenge</h2><p class="rv d2">The 2026 #30DayMapChallenge with the MUSA community: static maps in R with ggplot2 and sf. Every map has a question, a palette and a title. Two of the days grew into Dusk Till Dawn.</p></div>
        <div class="act rv d2"><a class="btn" href="https://github.com/terryboxuanxu/dusk-till-dawn" target="_blank" rel="noopener">All maps and code {EXT}</a></div>
      </div>
      <div class="gallery">{gallery}</div>
    </article>
    <div class="course-head rv" id="musa5080" data-way-item><div><h3>MUSA 5080 · Public Policy Analytics</h3><p>Fall 2026 · R, tidycensus, sf · solo except the Chicago model and the Final Challenge (teams)</p></div><a class="btn" href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/" target="_blank" rel="noopener">Course site {EXT}</a></div>
    <div class="notes">
      <a class="note panel rv" href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/assignments/assignment3.html" target="_blank" rel="noopener"><div class="im light"><img src="assets/img2/musa-poverty.webp" alt="" loading="lazy"></div><div class="bd"><small>Verify the claim</small><h4>Did poverty really change in Philadelphia's tracts?</h4><p>Rebuilt a news story's data from ACS 2006–10 and 2013–17. At 90% confidence, 313 of 376 tracts show no detectable change.</p><span class="more">Read the analysis</span></div></a>
      <a class="note panel rv d1" href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/assignments/assignment5.html" target="_blank" rel="noopener"><div class="im light"><img src="assets/img2/musa-chicago.webp" alt="" loading="lazy"></div><div class="bd"><small>Prediction · team</small><h4>What predicts a Chicago house price?</h4><p>Location and crime features with a north/south term and 10-fold cross-validation, checked for errors across neighbourhoods.</p><span class="more">Read the analysis</span></div></a>
      <a class="note panel rv d2" href="https://terryboxuanxu.github.io/MUSA-5080-portfolio/assignments/assignment6.html" target="_blank" rel="noopener"><div class="im light"><img src="assets/img2/musa-parole.webp" alt="" loading="lazy"></div><div class="bd"><small>Algorithmic fairness</small><h4>Is a parole risk model fair if it ignores race?</h4><p>Leaving race out did not equalise errors. I compare thresholds for supervision versus reentry services.</p><span class="more">Read the analysis</span></div></a>
    </div>
  </div>
</section>

<section class="group" id="architecture-link">
  <div class="wrap">
    <a class="door panel wide rv" href="architecture.html"><img src="assets/img2/medilink-facade.webp" alt="" loading="lazy" style="object-position:50% 45%"><div class="in-d"><span class="label">04 · Architecture</span><div><h3 class="metal">Five years of studio work.</h3><p>MediLink, Convergent Axis and eight more projects, each in its original portfolio layout.</p></div><span class="arrow">{ARROW}</span></div></a>
  </div>
</section>

<section class="group side" id="side">
  <div class="wrap">
    <div class="group-head small"><span class="label rv">Side projects</span><p class="rv d1">Two small things I made for myself, outside coursework.</p></div>
    <div class="side-grid">
      {side_card("projects/marketglass.html", "mg-multi.webp", "Paper trading · web app", "MarketGlass", "Ten years of real prices, replayed one session at a time, so every trade is made without hindsight.")}
      {side_card("projects/nocturne.html", "noc-study.webp", "Personal console · Figma", "Nocturne", "A private daily console and its iOS companion, shown as design frames with fictional data.", "d1")}
    </div>
  </div>
</section>
<div class="wayfinder" aria-hidden="true"><span class="wf-n">01</span><span class="wf-name">Transportation &amp; mobility</span><span class="wf-ticks"></span><span class="wf-c"><b>1</b>/<i>4</i></span></div>
{LB}
'''
page("work.html", "Work · Terry Boxuan Xu",
     "Transportation and mobility projects by Terry Boxuan Xu: downtown parking, pedestrian shade routing, school-street crash screening, household travel, flights and transit hubs.", work, "work")

def redirect(path, to, title):
    R = "../" * path.count("/")
    html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title><meta name="robots" content="noindex">
<link rel="canonical" href="{to}"><meta http-equiv="refresh" content="0; url={to}">
<script>location.replace("{to}" + (location.hash && "{to}".indexOf("#") < 0 ? location.hash : ""))</script>
<style>html{{background:#08090a;color:#7c828c;font:14px Helvetica,Arial,sans-serif}}a{{color:#e6e8eb}}</style></head>
<body><p style="padding:40px">This page moved: <a href="{to}">{title}</a>.</p></body></html>
'''
    open(SITE + path, "w").write(html); print("wrote redirect", path, "->", to)

redirect("spatial.html", "work.html", "Work")
redirect("products.html", "work.html#side", "Side projects")
redirect("tools.html", "skills.html", "Skills")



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
<header class="page-hero" id="hero" data-hero>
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
groups = [
    ("Data analysis", [("Parking", "projects/parking.html"), ("HeatScape", "projects/heatscape.html"), ("Policy analytics", "work.html#musa5080"), ("Travel survey", "work.html#travel")], [
        ("SQL", "joins, aggregation, window functions · SQLite, PostgreSQL"),
        ("Python", "pandas, GeoPandas, OSMnx, scikit-learn"),
        ("R", "tidyverse, sf, tidycensus, ggplot2"),
        ("Excel", "PivotTables, lookups, Power Query, scenario analysis"),
    ]),
    ("GIS &amp; spatial analysis", [("Parking", "projects/parking.html"), ("HeatScape", "projects/heatscape.html"), ("Dusk Till Dawn", "projects/dusk.html"), ("Map Challenge", "work.html#maps")], [
        ("ArcGIS Pro", "geoprocessing, spatial joins, map layouts"),
        ("Network analysis", "street graphs and shortest paths with custom costs"),
        ("LiDAR &amp; imagery", "USGS 3DEP elevation, NAIP aerial imagery"),
        ("Web mapping", "MapLibre, interactive maps for the public"),
    ]),
    ("Transportation planning", [("Travel survey", "work.html#travel"), ("Crash screening", "work.html#crash"), ("Parking", "projects/parking.html"), ("HeatScape", "projects/heatscape.html")], [
        ("Travel surveys", "household, person and trip tables, expansion weights"),
        ("Travel demand", "trip generation, mode choice, demand regression"),
        ("Safety analysis", "crash screening and who the screen misses"),
        ("Evaluation", "level of service, cost–benefit, NPV"),
        ("Walking &amp; parking", "pedestrian routes, shade, downtown parking inventories"),
    ]),
    ("Statistics &amp; modelling", [("Policy analytics", "work.html#musa5080"), ("HeatScape", "projects/heatscape.html"), ("Parking", "projects/parking.html"), ("Crash screening", "work.html#crash")], [
        ("Regression", "linear, logistic and count models, cross-validation"),
        ("Uncertainty", "margins of error, confidence tests"),
        ("Machine learning", "random forest, U-Net image segmentation"),
    ]),
    ("Data sources", [("Work", "work.html")], [
        ("Census &amp; jobs", "ACS, tidycensus, LEHD LODES"),
        ("Travel &amp; safety", "DVRPC household travel survey, PennDOT crash records, BTS flight data"),
        ("Open map data", "OpenStreetMap, OurAirports"),
    ]),
    ("Communication", [("Work", "work.html"), ("Architecture", "architecture.html")], [
        ("Maps &amp; charts", "ggplot2, cartography, figures for reports"),
        ("Reports &amp; sites", "Quarto, GitHub Pages"),
        ("Graphic design", "Photoshop, Illustrator, InDesign"),
        ("Figma", "interfaces and prototypes"),
    ]),
    ("Architecture &amp; design", [("Architecture", "architecture.html")], [
        ("3D modelling &amp; drawing", "Rhino, Grasshopper, Revit"),
        ("Rendering", "Enscape, Twinmotion, Unreal"),
        ("Site &amp; circulation", "transfers, pedestrian flow, programme"),
        ("Physical models", "laser cutting, 3D printing"),
    ]),
]
tier_html = ""
for i, (name, used, items) in enumerate(groups):
    rows_ = "".join(f'<div class="sk-row"><h4>{n}</h4><p>{d}</p></div>' for n, d in items)
    links = "".join(f'<a href="{h}">{t}</a>' for t, h in used)
    tier_html += f'<section class="sk-tier rv"><div class="sk-head"><span class="sk-n">{i+1:02d}</span><div><h2 class="metal">{name}</h2><div class="sk-used"><small>Used in</small>{links}</div></div></div><div class="sk-list">{rows_}</div></section>'
skills = f"""
<header class="page-hero" id="hero" data-hero>
  <div class="wrap">
    <span class="label rv">Skills</span>
    <h1 class="display"><span class="rv-line"><span class="metal">What I work</span></span><span class="rv-line"><span class="metal"><b>with.</b></span></span></h1>
    <p class="lead rv d2">Listed the way transportation and planning teams ask for them, each linked to the projects that use it.</p>
  </div>
</header>
<div class="wrap" style="padding-bottom:120px">
  {tier_html}
  <p class="muted rv" style="font-size:13px;margin-top:34px">Languages: Mandarin (native), English (fluent), Italian (elementary).</p>
</div>
"""
page("skills.html", "Skills · Terry Boxuan Xu", "Skills of Terry Boxuan Xu for transportation and spatial analysis: SQL, Python, R, Excel, ArcGIS Pro, travel surveys, travel demand, safety analysis.", skills, "skills", plans=False)

# =====================================================================
# RESUME
# =====================================================================
def item(title, org, when, bullets=()):
    b = "".join(f"<li>{x}</li>" for x in bullets)
    return f'<div class="cv-item"><div class="top"><h4>{title}</h4><span class="when">{when}</span></div><div class="org">{org}</div>{f"<ul>{b}</ul>" if b else ""}</div>'
resume = f'''
<header class="page-hero" id="hero" data-hero>
  <div class="wrap cv-head">
    <div><span class="label rv">Résumé</span><h1 class="display" style="font-size:clamp(44px,6vw,84px)"><span class="rv-line"><span class="metal">Terry Boxuan Xu</span></span></h1>
    <p class="lead rv d2" style="margin:0">terryxu0515@gmail.com · Philadelphia, PA · <a href="{LINKEDIN}" target="_blank" rel="noopener" style="border-bottom:1px solid var(--dim)">LinkedIn</a> · <a href="https://github.com/terryboxuanxu" style="border-bottom:1px solid var(--dim)">github.com/terryboxuanxu</a></p></div>
    <a class="btn solid no-print rv d2" href="{CV_PDF}" download>Download PDF ↓</a>
  </div>
</header>
<div class="wrap" style="padding-bottom:120px">
  <div class="cv">
    <h3>Profile</h3><div class="cv-items"><p style="margin:0;color:var(--text-2);max-width:46em">Master of Urban Spatial Analytics student (Penn, May 2027) with a five-year Bachelor of Architecture. I analyse how people park, walk, ride and fly, using SQL, Python, R and ArcGIS on open transportation data, and I present results as maps, interactive tools and reports. Looking for transportation data analyst roles.</p></div>

    <h3>Transportation &amp; spatial projects</h3><div class="cv-items">
      {item("Downtown Parking Footprint", "Web app · Python, U-Net (TensorFlow.js), MapLibre · MUSA 6950 · solo", "Fall 2026", ["Measured surface parking in 50 U.S. downtowns with one job-density boundary rule: 13,346 lots, 5,407 acres; re-run with the Parking Reform Network's method, ranks agree at 0.86.", "Screened each lot on size, core distance, transit access and surrounding density.", "Trained a U-Net on NAIP imagery (held-out IoU 0.32 vs 0.08 baseline) to find lots missing from OpenStreetMap; after eight rounds of human review, 534 lots (647 acres) were confirmed."])}
      {item("HeatScape", "Web app · OSMnx, USGS LiDAR, scikit-learn · MUSA 5500 · solo", "Fall 2026", ["Walking routes compared by minutes in direct sun across 30 U.S. city centres, on a 2 m shade grid every 15 minutes.", "Building heights from LiDAR, with missing heights predicted by a cross-validated random forest; routing runs in the browser."])}
      {item("Dusk Till Dawn", "Web app · three.js, solar geometry, BTS flight data · solo", "Nov — Dec 2026", ["Window-seat planner for long flights: scores departure times by the light along the route and recommends a side and seat.", "Aircraft drawn from published dimensions (13 types), a walkable 3D cabin and the view from each window; 3,882 airports."])}
      {item("Household travel survey analysis", "CPLN 5500 · R · with Yogi Patnaik", "Fall 2026", ["Weighted analysis of the DVRPC household travel survey: daily travel time, bicycle share and mode choice by household income."])}
      {item("Public policy analytics", "MUSA 5080 · R, tidycensus, sf", "Fall 2026", ["ACS reliability, poverty-change verification with confidence tests, house price prediction (team), and fairness of a parole risk model.", "Final Challenge (team of four): forecast school-hour crashes on 1,826 Philadelphia campus–street pairs; co-developed the question, organised the repository and revised the camera-eligibility and equity sections."])}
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

    <h3>Side projects</h3><div class="cv-items">
      {item("MarketGlass", "Paper-trading simulator · product and design · solo", "Dec 2026", ["Replays real daily prices one session at a time and reveals the next open only after a decision, so practice has no hindsight.", "600-question chart bank in three levels; colour-blind-safe gains and losses; English and Chinese interface."])}
      {item("Nocturne", "Private daily console and iOS companion app · UI and design system in Figma · solo", "2026", ["Seven modules (tasks, goals, workouts, body, meals, study, money) in one design system across desktop and iOS, with a command palette and Figma prototypes."])}
    </div>

    <h3>Honours</h3><div class="cv-items">
      {item("MUSA Program Scholarship", "University of Pennsylvania, Weitzman School of Design", "2026")}
      {item("Nominee, James A. Britton Memorial Award", "Syracuse University", "2026")}
      {item("School of Architecture Dean's List", "Syracuse University", "2021 — 2026")}
      {item("Invest in Success Scholarship", "Syracuse University", "2020 — 2026")}
    </div>

    <h3>Skills</h3><div class="cv-items">
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Data analysis</b> · SQL, Python (pandas, GeoPandas, OSMnx), R (tidyverse, sf, tidycensus), Excel (Power Query)</div></div>
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">GIS &amp; spatial</b> · ArcGIS Pro, network analysis, LiDAR and aerial imagery, MapLibre</div></div>
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Transportation</b> · travel surveys, travel demand, safety analysis, level of service, cost–benefit</div></div>
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Design &amp; communication</b> · Adobe CC, Figma, Quarto, Rhino, Grasshopper, Revit, Enscape, Twinmotion, Unreal</div></div>
      <div class="cv-item"><div class="org"><b style="color:var(--text);font-weight:500">Languages</b> · Mandarin (native), English (fluent), Italian (elementary)</div></div>
    </div>
  </div>
</div>
'''
page("resume.html", "Résumé · Terry Boxuan Xu", "Résumé of Terry Boxuan Xu, transportation data analyst: urban spatial analytics and architecture.", resume, "resume", plans=False)

# =====================================================================
# CASE STUDIES
# =====================================================================
PLAY = '<svg viewBox="0 0 12 12"><path d="M3 1.5v9l7.5-4.5z" fill="currentColor"/></svg>'

def case(slug, name, lead, nums, meta, app, demo, live, toc, body, nxt, back=("../work.html", "← Work"), active="work"):
    """Product case study: hero over the app itself, a guided demo (sticky video that follows the steps),
    the live app on demand, then the written case with a table of contents."""
    path = f"projects/{slug}.html"
    steps = json.load(open(SITE + f"tools/demo-steps/{slug}.json"))["steps"]
    m = "".join(f"<span>{k}<b>{v}</b></span>" for k, v in meta)
    n = "".join(f"<div>{cnt(v)}<span>{l}</span></div>" for v, l in nums)
    st = "".join(f'<li data-at="{x["at"]}"><span class="n">{x["n"]}</span><h3>{x["text"]}</h3><p>{demo["notes"][i]}</p></li>' for i, x in enumerate(steps))
    t = "".join(f'<a href="#{i}">{l}</a>' for i, l in toc)
    live_html = ""
    if live:
        live_html = f'''
<section class="cx-live" id="live"><div class="wrap">
  <div class="sec-head"><div><span class="label rv">Try it live</span><h2 class="h2 rv d1">The real thing,<br>right here.</h2></div><p class="rv d2">{live["note"]}</p></div>
  <div class="browser rv">
    <button class="cx-load" data-embed="{app}" style="background-image:url(../assets/img2/{live["poster"]})"><div><span class="btn solid">Load the live app here {ARROW}</span><small>{live["size"]}</small></div></button></div>
</div></section>'''
    b = f'''
<header class="cx-hero" id="hero" data-hero>
  <div class="cx-bg"><img src="../assets/img2/{demo.get("bg", f"cxbg-{slug}.webp")}" alt=""></div>
  <div class="wrap">
    <a class="label rv" href="{back[0]}">{back[1]}</a>
    <h1 class="metal" data-split style="view-transition-name:vt-{slug}">{name}</h1>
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
    page(path, f"{name} · Terry Boxuan Xu", lead, b, active, plans=False, case_slug=slug)

parking_body = f'''
<h2 id="question"><span class="k">01</span>Question</h2>
<p>How much downtown land do U.S. cities give to surface parking, measured the same way everywhere? How much of it sits a short walk from rail, and which individual lots look like candidates for something else?</p>

<h2 id="data"><span class="k">02</span>Data</h2>
<ul><li><strong>OpenStreetMap</strong> surface parking lots and parking structures, fetched November 2026, and rail stations: metro, light rail, commuter rail and people movers.</li><li><strong>LEHD LODES 8</strong> workplace jobs (2023) to define downtown.</li><li><strong>Parking Reform Network</strong>: its reform map of parking minimums (as of December 2026) and its published downtown parking shares.</li><li><strong>USDA NAIP</strong> aerial imagery for the AI model.</li></ul>

<h2 id="method"><span class="k">03</span>Method</h2>
<div class="flow"><div><small>Step 1</small><b>Downtown boundary</b><span>Jobs on a 250 m grid; the connected area of at least 25 jobs per acre</span></div><div><small>Step 2</small><b>Measure</b><span>Clip OSM lots; share of downtown land; 400 m and 800 m walk zones around rail</span></div><div><small>Step 3</small><b>Screen</b><span>Size, core distance, transit, surrounding coverage</span></div><div><small>Step 4</small><b>Find missing lots</b><span>U-Net on NAIP, then human review</span></div></div>
<p>"Downtown" means different things in different cities, so I used one rule everywhere instead of official boundaries. Each lot is then measured against the rail network, with straight-line walk zones of 400 m and 800 m (about five and ten minutes), and checked against four screening criteria, each with its own slider in the app: size, distance to the downtown core, a transit stop nearby, and surrounding building coverage above the downtown median.</p>

<h2 id="findings"><span class="k">04</span>Result</h2>
<div class="stats" style="margin-top:0"><div><b data-count="13346">13,346</b><span>lots mapped</span></div><div><b data-count="5407">5,407</b><span>acres of surface parking</span></div><div><b>8.9%</b><span>of land in the median downtown</span></div><div><b>30%</b><span>of it within a 5-minute walk of rail</span></div></div>
<p>The median downtown gives 8.9% of its land to surface lots, about one acre in eleven. The highest shares are in mid-sized downtowns: Albuquerque (20%), Birmingham (19%), St. Louis (18%), Buffalo (16%) and Indianapolis (15%). With the default checks on, 98 lots across the 50 downtowns pass all four screens.</p>
<h3>Next to rail</h3>
<p>1,605 acres, 30% of all the surface parking, lie within 400 m of a rail station, and 53% within 800 m; 18 of the 50 downtowns have no such station. Some stations are ringed by parking: around Ball Arena / Elitch Gardens in Denver, 38.5 acres of the 400 m circle are surface lots, 31% of its area, and St. Louis has three of the six station areas with the most parking.</p>
<figure class="fig" data-lb="pk" data-full="../assets/img2/parking-rail.webp" data-cap="From the guided story: the station areas with the most surface parking within 400 m"><img src="../assets/img2/parking-rail.webp" alt="The story slide ranking rail station areas by acres of surface parking within 400 m" loading="lazy"><figcaption>From the guided story: the station areas with the most surface parking within 400 m.</figcaption></figure>
<h3>Policy and patterns</h3>
<p>45 of the 50 downtowns no longer require parking, but ending a requirement does not remove a lot that is already there. Across cities, parking share falls as job density rises (Spearman ρ = −0.50, n = 49). Cities that ended minimums citywide have a median share of 7.8% against 9.4% for the rest, a gap that could be chance (p = 0.20). This is correlation, not cause.</p>
<h3>Checked against the Parking Reform Network</h3>
<p>The Parking Reform Network publishes downtown parking shares for 108 U.S. cities, 49 of them also in this study. Re-running my data with their boundaries and method (surface lots plus above-ground garages) reproduces their published figures closely: a rank correlation of <strong>0.86</strong> and a mean difference of 3 percentage points. St. Louis comes out at 27.2% against their 27%. My own shares are lower, 17.9% for St. Louis, because my downtown is drawn from job density rather than zoning and counts surface lots only. Moving every downtown edge out or in by one grid cell barely changes the ranking (rank correlations of 0.98 and 0.87).</p>
<p>OpenStreetMap undercounts parking in some cities, so these are lower bounds. A U-Net with a MobileNet encoder, run on NAIP imagery in the browser, proposes lots that are missing from the map. Over eight rounds a person accepted, corrected or rejected each of 2,082 proposals, and the share of real lots rose from 43% to 92%: <strong>534 lots (647 acres)</strong> were confirmed. They are drawn dashed and reported as a separate figure, never mixed into the measured share.</p>
<figure class="fig" data-lb="pk" data-full="../assets/img2/parking-review-rounds.webp" data-cap="Model outlines in round 7 (orange) and the accepted outlines in round 8 (blue), from the app's review set"><img src="../assets/img2/parking-review-rounds.webp" alt="Aerial images of four lots with the model's outline in round 7 and the accepted outline in round 8" loading="lazy"><figcaption>From the app's review set: the model's outline in round 7 (orange) and the accepted one in round 8 (blue).</figcaption></figure>

<h2 id="planning"><span class="k">05</span>Why it matters</h2>
<p>Surface parking is the cheapest land to change downtown: it has no buildings to demolish, and almost a third of it is a five-minute walk from rail, where cities aim transit-oriented development. A consistent, lot-level inventory lets a city compare itself to peers, target parking reform where it matters, and shortlist sites for housing or open space, while the screen keeps the claims modest: these are candidates, not recommendations, until zoning and ownership are checked.</p>

<h2 id="limits"><span class="k">06</span>Limits</h2>
<ul><li><strong>Lower bounds.</strong> OpenStreetMap misses some lots, so the measured shares understate parking.</li><li><strong>Straight lines.</strong> Walk zones are circles around stations, not street routes, and train frequency is not considered.</li><li><strong>AI is a proposal, not a measurement.</strong> Lots found by the model count only after a person confirms them, and stay a separate figure.</li><li><strong>One boundary rule.</strong> My job-density downtown differs from official districts, which is why I also report the Parking Reform Network's method.</li><li><strong>Candidates, not sites.</strong> Zoning, ownership, occupancy and market value are not checked.</li></ul>

<h2 id="role"><span class="k">07</span>My part</h2>
<p>Solo project for MUSA 6950: question, data pipeline, model, benchmark, web app, guided story and writing. Python, GeoPandas, TensorFlow.js, MapLibre GL, GitHub Pages.</p>
{LB}
'''
case("parking", "Downtown Parking Footprint",
     "Surface parking in 50 U.S. downtowns, measured lot by lot, read against rail walk zones and parking policy, screened for redevelopment, and checked with an AI model for lots missing from the map.",
     [("13,346", "surface lots measured"), ("30%", "of the parking within a 5-minute walk of rail"), ("534", "missing lots found by AI, confirmed by a person"), ("0.86", "rank agreement with the Parking Reform Network")],
     [("Year", "Fall 2026"), ("Type", "Web app and data story · course final"), ("Role", "Solo"), ("Stack", "Python · TensorFlow.js · MapLibre")],
     "https://terryboxuanxu.github.io/downtown-parking-footprint/",
     dict(video="parking-tour.mp4", poster="parking-tour.webp", url="terryboxuanxu.github.io/downtown-parking-footprint",
          notes=["All 50 downtowns on one map, ranked by the share of their land in surface parking. The ranking can be sorted and filtered by region.",
                 "Search jumps to any city. Denver: 10.8% of downtown land is mapped surface parking, 445 lots and 178.8 acres. Re-measured the Parking Reform Network's way, the same data gives 13.4%.",
                 "The switch draws 5- and 10-minute walk zones around every rail station: 65.4 acres, 37% of Denver's downtown surface parking, lie within 400 m of one, and 65% within 800 m.",
                 "Pick a station to fly there. Around Ball Arena / Elitch Gardens, 22 lots cover 38.5 acres, 31% of the circle.",
                 "Each city also shows its parking rules from the Parking Reform Network's map. Denver ended minimums downtown and citywide in 2025; the lots already built remain.",
                 "Four checks, each with its own threshold. Lower the size rule to 0.75 acres and count only rail stops: 9 lots pass all four, and the map and the list update together.",
                 "A lot card gives the area, the distance to the core, the nearest stop and every check: this one is 2.18 acres, 0.27 miles from the core, and passes 4 of 4.",
                 "The brand button returns to all 50 downtowns."]),
     dict(url="terryboxuanxu.github.io/downtown-parking-footprint", note="The full app runs inside this page: the guided story, all 50 cities, the walk zones, the screening sliders and the lot cards. Each city's lots load when you open it.", size="Loads each city on demand · best on a laptop", poster="parking-live.webp"),
     [("question", "Question"), ("data", "Data"), ("method", "Method"), ("findings", "Result"), ("planning", "Why it matters"), ("limits", "Limits"), ("role", "My part")],
     parking_body, ("heatscape.html", "HeatScape"))

heat_body = f'''
<h2 id="question"><span class="k">01</span>Question</h2>
<p>When you walk across a downtown in July, or in January, how much of the trip is in direct sun, and is there a better route that costs only a minute or two?</p>

<h2 id="data"><span class="k">02</span>Data</h2>
<ul><li><strong>OpenStreetMap</strong> walking network via OSMnx, 57,274 km of streets and paths, offset to both sidewalks.</li><li><strong>USGS 3DEP and NOAA LiDAR</strong>, 18.6 billion points, gridded at 2 m into building and tree-canopy heights: 738,639 buildings and 1.73 million tree crowns.</li><li>Official neighbourhood boundaries clipped to land with Census places.</li></ul>

<h2 id="method"><span class="k">03</span>Method</h2>
<div class="flow"><div><small>Step 1</small><b>Network</b><span>OSM walks, split into two sidewalks</span></div><div><small>Step 2</small><b>Heights</b><span>LiDAR CHM; tree crowns labelled; missing heights by random forest</span></div><div><small>Step 3</small><b>Shade</b><span>Sun position sweeps buildings and trees, every 15 min</span></div><div><small>Step 4</small><b>Route</b><span>Time-dependent Dijkstra in a Web Worker</span></div></div>
<p>Missing building heights are predicted from footprint shape, OSM tags and neighbouring heights with a scikit-learn random forest. City data builds run on GitHub Actions; routing runs entirely in the browser.</p>
<p>Three checks come before any result. A separate Python version of the shade model gives the same sun share as the browser on every street segment tested, in three cities at four sun positions. The random forest's cross-validated error runs from 1.8 to 11.8 m depending on the city. And moving the inputs shows what matters: building heights 10% off move the 3 PM sun share by under a point, tree crowns 1 m off by about six.</p>
<figure class="fig" data-lb="hs" data-full="../assets/img2/heat-checks.webp" data-cap="From the story: how much the 3 PM sun share moves when one input changes, median of the 30 downtowns"><img src="../assets/img2/heat-checks.webp" alt="The story slide with the model checks and a chart of how much the answer moves when each input changes" loading="lazy"><figcaption>How much the answer moves when one input changes.</figcaption></figure>

<h2 id="findings"><span class="k">04</span>Result</h2>
<p>At 3 PM on July 15, buildings alone leave a median of <strong>87%</strong> of sidewalk length in direct sun across the thirty downtowns; with LiDAR trees the median falls to <strong>51%</strong>. In 26 of the 30, trees give more afternoon shade than buildings; only New York, Boston, Philadelphia and Baltimore are the other way round.</p>
<figure class="fig" data-lb="hs" data-full="../assets/img2/heat-trees.webp" data-cap="Share of sidewalk in direct sun at 3 PM in mid-July, buildings only and with trees, for each of the 30 downtowns"><img src="../assets/img2/heat-trees.webp" alt="Dot plot of the share of sidewalk in direct sun in 30 downtowns, with and without trees" loading="lazy"><figcaption>Every downtown, with and without its trees.</figcaption></figure>
<p>On one walk the gain is concrete. From the Philadelphia Museum of Art to the Liberty Bell at 3 PM, the fastest route takes 45.4 minutes and spends 15.7 of them in direct sun. Walking 1.8 minutes more cuts that to 7.3; after that each extra minute buys less, and 9.2 extra minutes still leave 5.7.</p>
<figure class="fig" data-lb="hs" data-full="../assets/img2/heat-tradeoff.webp" data-cap="Philadelphia Museum of Art to the Liberty Bell, 3 PM on July 15: minutes in direct sun against extra walking time"><img src="../assets/img2/heat-tradeoff.webp" alt="Chart of minutes in direct sun against extra walking minutes, beside the two routes on a 3D map" loading="lazy"><figcaption>Two more minutes cut the sun in half.</figcaption></figure>
<p>The planner does the same for any trip in the thirty downtowns: the shortest route, a balanced one and the shadiest within your budget (the sunniest in winter), with minutes in sun, a street-by-street list and the best time to leave.</p>

<h2 id="planning"><span class="k">05</span>Why it matters</h2>
<p>Heat deaths in the U.S. more than doubled between 1999 and 2023. Street trees and building shade are usually discussed as citywide percentages; measured along actual walking routes and hours, they become a question of specific blocks and crossings, which is where cities can plant, add awnings or prioritise sidewalk improvements for people walking in heat.</p>

<h2 id="limits"><span class="k">06</span>Limits</h2>
<ul><li><strong>Shade, not heat.</strong> It models shadows from mapped buildings and trees under a clear sky; it does not measure temperature, clouds or awnings.</li><li><strong>Dated trees.</strong> Most LiDAR is flown before leaf-out, between 2014 and 2022, so summer crowns may be fuller than mapped.</li><li><strong>Estimated sidewalks.</strong> Sidewalk positions are offset from the street centreline, not surveyed.</li><li><strong>Not field-checked.</strong> Route results are model output and have not been compared with shade observed on the street.</li></ul>

<h2 id="role"><span class="k">07</span>My part</h2>
<p>Solo project for MUSA 5500 (Geospatial Python): question, data pipeline, model checks, planner and story. OSMnx, rasterio, scipy, scikit-learn, MapLibre, Web Workers, GitHub Actions.</p>
{LB}
'''
case("heatscape", "HeatScape",
     "Walking routes compared by minutes in direct sun, using LiDAR building heights and tree crowns in thirty U.S. downtowns, with a ten-slide story of what the thirty show.",
     [("30", "U.S. downtowns"), ("51%", "of sidewalk in direct sun at 3 PM in July, 87% without trees"), ("18.6B", "LiDAR points read")],
     [("Year", "Fall 2026"), ("Course", "MUSA 5500"), ("Role", "Solo"), ("Stack", "OSMnx · LiDAR · scikit-learn · MapLibre")],
     "https://terryboxuanxu.github.io/Geospatial-Heatscape/dist/",
     dict(video="heat-tour.mp4", poster="heat-tour.webp", url="terryboxuanxu.github.io/Geospatial-Heatscape",
          notes=["The story ends on the walk it has been following; Open this walk loads it in the planner with the same place, date and time.",
                 "Philadelphia Museum of Art to the Liberty Bell at 3 PM on July 15. The shortest route takes 45 minutes with 16 in direct sun; the shadiest takes 1.8 minutes more, spends 7.3 in the sun and keeps 85% of the way in shade.",
                 "Drag the clock and the shadows move with the sun. At 5:45 PM the shadiest route still saves 8.1 minutes of sun for 1.7 minutes more walking.",
                 "In winter the goal flips to sun. In January at noon, the sunniest route adds 22 minutes of it for 4.6 minutes of walking; leafless trees are not counted."]),
     dict(url="terryboxuanxu.github.io/Geospatial-Heatscape", note="Load the planner here and try your own trip in any of the thirty cities. Each city downloads its own buildings, trees and street network.", size="About 3–20 MB per city · best on a laptop", poster="heat-live.webp"),
     [("question", "Question"), ("data", "Data"), ("method", "Method"), ("findings", "Result"), ("planning", "Why it matters"), ("limits", "Limits"), ("role", "My part")],
     heat_body, ("dusk.html", "Dusk Till Dawn"))

dusk_body = f'''
<h2 id="question"><span class="k">01</span>Question</h2>
<p>Before an airport pitches a new route to an airline, its air service team has to show that the travelers are already there: how many local people fly to that city today, at what price, with no nonstop or too few seats. Consultants are paid for that first pass. This study does it from public data for any of 283 U.S. airports, with Philadelphia as the case.</p>

<h2 id="data"><span class="k">02</span>Data</h2>
<ul><li><strong>BTS DB1B Market</strong>, a 10% sample of U.S. airline tickets (July 2024 to June 2025): local trips between every pair of airports, however many connections they took.</li><li><strong>BTS T-100 Domestic Segment</strong>: every nonstop flown, by month, in the same year and in the latest 12 months (October 2025 to September 2026).</li></ul>

<h2 id="method"><span class="k">03</span>Method</h2>
<div class="flow"><div><small>Step 1</small><b>Demand</b><span>Passengers a day each way (PDEW) from DB1B</span></div><div><small>Step 2</small><b>Supply</b><span>Nonstops flown, from T-100</span></div><div><small>Step 3</small><b>The gap</b><span>Markets over 200 miles with under one nonstop a week</span></div><div><small>Step 4</small><b>Rule of thumb</b><span>PDEW × 7 ÷ (seats × 80%) = flights a week</span></div></div>
<p>Each verdict follows from one line of arithmetic: daily, several a week, weekly or seasonal, or not yet. A plane has 160 seats, 190 on routes over 2,500 miles, or 76 for a regional jet up to 1,200 miles. Ticket spend is PDEW × 2 × 365 × the average fare: the size of a market in what travelers paid, not airline revenue. The SQL runs in DuckDB as seven files in order, and every definition and assumption is on the project's methods page.</p>

<h2 id="findings"><span class="k">04</span>Result</h2>
<p>From Philadelphia, 19.3 million local trips a year go to 237 U.S. airports, and 87 of them have a nonstop. Seven markets have the travelers for a nonstop several times a week or more and have none today. The three largest are Sacramento (98 travelers a day each way, $23M a year in tickets), Honolulu (98, $39M) and Santa Ana (82, $22M). Almost everyone in these markets connects today, and American, which runs a hub at PHL, already sells the most tickets in all three.</p>
<p>Price is the other half of the pitch. Where one airline sells most of the seats, fares sit above the national curve: Philadelphia–Indianapolis costs 38% more than U.S. routes of similar length, and American sells 90% of its tickets.</p>
<figure class="fig" data-lb="dk" data-full="../assets/img2/dusk-fares.webp" data-cap="Each dot is one market from Philadelphia; the line is the average fare by distance across 6,670 U.S. markets"><img src="../assets/img2/dusk-fares.webp" alt="Scatter of average fares by distance for markets from Philadelphia against the U.S. fare curve" loading="lazy"><figcaption>Fares from Philadelphia against the U.S. curve.</figcaption></figure>

<h2 id="checks"><span class="k">05</span>Does the rule work?</h2>
<p>A backtest across every U.S. market with no nonstop in the ticket year: of the markets the rule rated daily-sized, 17.5% had a nonstop in the latest 12 months, against 0.3% of those rated not yet. They were 59 times as likely to get one. Most still have none, so demand is necessary, not sufficient. A second check compares DB1B with T-100 at PHL to estimate how much of its traffic is connecting.</p>
<figure class="fig" data-lb="dk" data-full="../assets/img2/dusk-backtest.webp" data-cap="Share of markets with no nonstop in the ticket year that had one in the latest 12 months, by the rule's verdict"><img src="../assets/img2/dusk-backtest.webp" alt="Bar chart of the backtest: 17.5% of daily-sized markets got a nonstop, 0.3% of those rated not yet" loading="lazy"><figcaption>Markets rated daily-sized were 59 times as likely to get a nonstop.</figcaption></figure>

<h2 id="limits"><span class="k">06</span>Limits</h2>
<ul><li><strong>Airport, not catchment.</strong> People near Philadelphia who drive to EWR, BWI or ABE count at those airports.</li><li><strong>A 10% sample.</strong> Small markets are noisy, so the study only flags routes with real volume.</li><li><strong>No stimulation or connecting flow.</strong> A new nonstop usually grows its market, and hub flights carry connecting passengers; both would raise the verdicts.</li><li><strong>No airline economics.</strong> Aircraft, crews, hub strategy and competitors decide whether a route opens.</li><li><strong>Domestic only.</strong></li></ul>

<h2 id="origin"><span class="k">07</span>Where it started</h2>
<p>Dusk Till Dawn began in the 2026 #30DayMapChallenge as a globe that followed the daylight along one flight, and grew into a window-seat planner. Following a single trip led to the question an airport asks about all of them: where the travelers already are, and where the nonstops are missing.</p>

<h2 id="role"><span class="k">08</span>My part</h2>
<p>Solo project: I set the question, the scope and the Philadelphia case study, and reviewed every result. Data from the U.S. DOT Bureau of Transportation Statistics; DuckDB SQL and Python, with GSAP and a WebGL globe for the presentation.</p>
{LB}
'''
case("dusk", "Dusk Till Dawn",
     "Where should your airport fly next? A route opportunity study for 283 U.S. airports from public ticket and flight data, with Philadelphia as the case and a backtest of the rule.",
     [("283", "U.S. airports, one method"), ("7", "Philadelphia markets with the travelers and no nonstop"), ("98", "travelers a day each way, PHL–Sacramento"), ("59×", "as likely to get a nonstop when rated daily-sized")],
     [("Year", "Dec 2026"), ("Began as", "30 Day Map Challenge"), ("Role", "Solo"), ("Data", "BTS DB1B · T-100"), ("Tools", "DuckDB SQL · Python")],
     "https://terryboxuanxu.github.io/dusk-till-dawn/",
     dict(video="dusk-tour.mp4", poster="dusk-tour.webp", url="terryboxuanxu.github.io/dusk-till-dawn", rec="Recorded in the live presentation.",
          notes=["Philadelphia is the case study, and any of the other 282 airports can take its place: type a city or a code and the presentation rebuilds from the same data.",
                 "Syracuse: three markets have the travelers for a nonstop several times a week and none today. Los Angeles leads with 79 travelers a day each way, then San Francisco and Phoenix with 61 each.",
                 "Demand comes from a 10% sample of airline tickets: 2.6 million local trips a year start or end at Syracuse, going to 166 U.S. airports.",
                 "Supply comes from the flights actually flown: Syracuse has a nonstop to 27 of those airports, at least twice a week.",
                 "The gap: about 79 people a day fly between Syracuse and Los Angeles with no regular nonstop. Almost all of them change planes, and they pay $344 on average.",
                 "The rule of thumb: 79 a day is 551 travelers a week each way; a 160-seat plane 80% full carries 128, so 4.3 flights a week, enough for a nonstop several times a week.",
                 "The analysis page shows the same study as tables and charts, with each finding sourced to the SQL.",
                 "The methods page lists every definition, check and limit."]),
     None,
     [("question", "Question"), ("data", "Data"), ("method", "Method"), ("findings", "Result"), ("checks", "Does it work?"), ("limits", "Limits"), ("origin", "Where it started"), ("role", "My part")],
     dusk_body, ("marketglass.html", "MarketGlass"))


# ---------- Product case studies ----------
mg_body = f'''
<h2 id="why"><span class="k">01</span>Why I built it</h2>
<p>I wanted practice at a decision made under uncertainty: buy, sell or wait, without real money and without hindsight. Most simulators show the whole chart at once, and the moment you can see what happened next, the exercise stops being a decision. MarketGlass hides the future until you commit.</p>

<h2 id="who"><span class="k">02</span>Who it's for</h2>
<p>Students and new investors (me first) who want repetitions, not a brokerage. It runs in the browser with no account; progress stays in that browser on the published version, or in a local database when run on your own machine.</p>

<h2 id="decisions"><span class="k">03</span>Design decisions</h2>
<ul>
<li><strong>The next open stays hidden until you commit.</strong> A buy or sell fills at the next session's open, which is revealed only afterwards. Skipping a day is also a decision.</li>
<li><strong>Glass only on the controls.</strong> Charts and numbers sit on a quiet dark ground; the frosted glass is kept for buttons, tabs and the navigation, so the eye knows where to act.</li>
<li><strong>Red and green are never alone.</strong> Every gain and loss also carries ▲ or ▼, so the direction reads without colour.</li>
<li><strong>Judged against the market, not against zero.</strong> When you sell, a scorecard sets your return beside the S&amp;P 500 ETF over the same sessions, with the excess return and the maximum drawdown. Making money in a rising market is not the same as deciding well.</li>
<li><strong>Honest about what is simulated.</strong> Replay and quiz prices are real, split-adjusted history. Live pages show the source and time of every quote, and the minute-by-minute day used offline is synthetic and says so on screen. Orders are labelled as paper orders everywhere.</li>
<li><strong>Keyboard first.</strong> B to buy, S to sell, → for the next session; A–D to answer a question, ← and → to move between questions.</li>
</ul>

<h2 id="inside"><span class="k">04</span>What's inside</h2>
<div class="flow"><div><small>Practice</small><b>Historical replay</b><span>22 stocks and ETFs, ten years of daily bars; a random start or seven moments from 2018 to 2025</span></div><div><small>Practice</small><b>Question bank</b><span>600 questions in three levels: 120 on concepts, 480 read from real charts, every answer explained</span></div><div><small>Markets</small><b>Live pages</b><span>Overview, markets and a multi-chart grid, with quotes every minute in market hours</span></div><div><small>Data</small><b>Scheduled updates</b><span>A GitHub Actions job saves minute and daily bars every five minutes while the market is open</span></div></div>
<div class="show-grid two" style="margin:26px 0">
  <figure class="fig" style="margin:0" data-lb="mgc" data-full="../assets/img2/mg-quiz.webp" data-cap="An expert chart question: Costco against the S&amp;P 500 ETF, both indexed to 100, explained after the answer"><img src="../assets/img2/mg-quiz.webp" alt="MarketGlass expert question comparing Costco with the S&amp;P 500 ETF, answered and explained" loading="lazy"><figcaption>An expert question: Costco against the S&amp;P 500 ETF, both indexed to 100.</figcaption></figure>
  <figure class="fig" style="margin:0" data-lb="mgc" data-full="../assets/img2/mg-overview.webp" data-cap="Overview: three index ETFs, the paper account and the day&#39;s screened picks"><img src="../assets/img2/mg-overview.webp" alt="MarketGlass overview with index ETFs, the paper account and daily picks" loading="lazy"><figcaption>Overview: three index ETFs, the paper account and the day's picks.</figcaption></figure>
</div>

<h2 id="cut"><span class="k">05</span>What I left out</h2>
<p>No real orders, no broker connection, no price predictions and no news feed in the practice modes. Each would make the tool feel more like an app for trading and less like a place to practise, which is the point.</p>

<h2 id="role"><span class="k">06</span>My role &amp; tools</h2>
<p>Solo side project: the problem, the interaction and visual design, and the build. It runs as a static web page that reads quotes from Finnhub and price history from a data branch that a scheduled GitHub Actions job keeps up to date; a small local server adds storage when it runs on your own machine. The interface switches between English and Chinese.</p>
<div class="callout">A learning tool, not investment advice. Replay and quiz prices are historical; the offline minute simulation is generated, not real quotes.</div>
{LB}
'''
case("marketglass", "MarketGlass",
     "A paper-trading simulator that replays ten years of real daily prices one session at a time, so every buy or sell is a decision made without hindsight.",
     [("22", "stocks and ETFs, ten years of daily prices"), ("600", "questions in three levels, each explained"), ("$0", "real money: paper trading only")],
     [("Year", "Dec 2026"), ("Type", "Side project · web app"), ("Role", "Solo: product and design"), ("Runs", "In the browser · no account")],
     "https://terryboxuanxu.github.io/personal_stock_trader/",
     dict(video="mg-tour.mp4", poster="mg-tour.webp", url="terryboxuanxu.github.io/personal_stock_trader",
          notes=["Eight drills from the last ten years: a random start, or a moment such as January 2023, just after ChatGPT launched. You start with $1,000 of paper money and see only the past.",
                 "Pick an amount and press Buy (or B): the order fills at the next session's open, which stays hidden until you commit.",
                 "Skip ahead one session at a time (→). Equity, cash and the position update with every new daily bar.",
                 "Sell everything at the next open. The scorecard compares your return with the S&P 500 ETF over the same sessions: here +5.32% against +2.80%.",
                 "Three levels of 200 questions. In each level, 40 are concepts and 160 are read from real charts: trends, volume, support and resistance, RSI, Bollinger Bands, position sizing.",
                 "Every answer comes with the reason it is right, what is wrong with each other option, and the steps to solve it."]),
     dict(url="terryboxuanxu.github.io/personal_stock_trader", note="The published version runs inside this page: historical replay, the question bank, the live market pages and paper orders, with progress kept in your browser.", size="Static version · no account needed", poster="mg-live.webp"),
     [("why", "Why"), ("who", "Who it's for"), ("decisions", "Decisions"), ("inside", "What's inside"), ("cut", "What I left out"), ("role", "Role &amp; tools")],
     mg_body, ("nocturne.html", "Nocturne"), back=("../work.html#side", "← Side projects"), active="work")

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
         dict(video="nocturne-demo.mp4", poster="nocturne-demo.webp", rec="Desktop console and iOS prototype, with fictional demo data.",
              notes=["The console opens on a word, a classical statue and a quote, chosen fresh each day, before any numbers.",
                     "Tasks with due dates and priorities. Checking one off moves the ring; overdue and upcoming counts sit beside it.",
                     "The month's income, spending and net, spending by category and every transaction, with transfers between your own accounts left out.",
                     "A command palette: type a few letters to jump to a page or create a record.",
                     "The companion keeps the same ink, glass and type, redrawn for a 390-point screen. The lock-screen widget opens Today.",
                     "Four tabs, with a raised button in the middle for anything new. Each screen is a Figma frame, linked as a prototype.",
                     "The transaction sheet slides up over any tab with its own keypad, and the new entry lands at the top of the list."]),
         None,
         [("why", "Why"), ("privacy", "How it is shown"), ("system", "The system"), ("desktop", "Desktop console"), ("ios", "iOS companion"), ("role", "Role")],
         noc_body, ("parking.html", "Downtown Parking Footprint"), back=("../work.html#side", "← Side projects"), active="work")

# MediLink now lives in the flipbook; keep the old URL working
open(SITE + "projects/medilink.html", "w").write('<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=../architecture.html#medilink"><link rel="canonical" href="../architecture.html#medilink"><title>MediLink</title><a href="../architecture.html#medilink">MediLink</a>')
print("done")

# Share-preview source (tools/og.html -> assets/img2/og.jpg, see tools/PROJECT-UPDATES.md): same numbers as the home page.
_og = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "og-template.html"), encoding="utf-8").read()
_og = _og.replace("<!--PROOF-->", "".join(f'<div class="proof-row"><b>{n}</b><span>{t}</span><small>{p}</small></div>' for h, n, t, p in PROOF))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "og.html"), "w", encoding="utf-8").write(_og)
print("wrote tools/og.html")
