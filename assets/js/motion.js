// Motion v6 · loaded after main.js.
// Vendor: GSAP 3.15 core, ScrollTrigger and SplitText (assets/vendor/gsap-3.15.1, GSAP's free standard licence).
// What moves: headings rise line by line out of a mask; leads fade up line by line; pictures open like a
// curtain inside their frames and drift a little with the scroll; charts draw themselves; a ring cursor and
// magnetic buttons on mouse pointers; a wayfinder on the Work page. The e-mail address copies on click.
// Rules: only transform, opacity and clip-path move. Nothing animates with prefers-reduced-motion. The full
// hero intro plays once per visit (html.seen afterwards). The background shader keeps pausing while the page
// scrolls (bg.js), so no layer redraws under moving text.
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const html = document.documentElement;
  const reduce = html.classList.contains('rm') || html.classList.contains('t-calm') || matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const seen = html.classList.contains('seen');
  const viaVT = html.classList.contains('vt-nav');
  // Arrived from another page of the site with a page transition (Back included): what is already on screen
  // when the triggers first run is simply there, so nothing re-opens under a picture or title that is morphing in.
  const T0 = performance.now();
  const arrived = html.classList.contains('xvt') && !!(window.navigation && navigation.activation && navigation.activation.from);
  const early = () => arrived && performance.now() - T0 < 1200;
  const G = window.gsap, ST = window.ScrollTrigger, Split = window.SplitText;

  // ---------- Click to copy the e-mail address (no GSAP needed) ----------
  $$('[data-copy]').forEach((a) => {
    let t = 0;
    a.addEventListener('click', (e) => {
      if (!navigator.clipboard || !window.isSecureContext || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; // plain mailto
      e.preventDefault();
      navigator.clipboard.writeText(a.dataset.copy).then(() => {
        let tip = a.parentElement.querySelector('.copied');
        if (!tip) { tip = document.createElement('span'); tip.className = 'copied'; tip.setAttribute('role', 'status'); a.parentElement.appendChild(tip); }
        tip.textContent = 'Copied to clipboard';
        requestAnimationFrame(() => tip.classList.add('on'));
        clearTimeout(t); t = setTimeout(() => tip.classList.remove('on'), 1900);
      }, () => { location.href = a.href; });
    });
  });

  if (reduce || !G || !ST || !Split) { $$('[data-split]').forEach((el) => el.classList.add('split-ready')); return; }
  html.classList.add('motion');
  G.registerPlugin(ST, Split);
  ST.config({ ignoreMobileResize: true });
  const EXPO = 'expo.out';
  const heroOf = (el) => el.closest('[data-hero]');

  // ---------- Lines: headings rise out of a mask, leads fade up ----------
  $$('[data-split]').forEach((el) => {
    const inHero = !!heroOf(el);
    if (inHero && (seen || viaVT)) { el.classList.add('split-ready'); return; } // the hero is simply there on later pages
    const fade = el.dataset.split === 'fade';
    const metal = el.classList.contains('metal');
    const opts = {
      type: 'lines', linesClass: 'sl', autoSplit: true,
      onSplit(self) {
        // the metal gradient is clipped to text, so it has to sit on each moving line, not on the parent
        if (metal) { el.classList.remove('metal'); self.lines.forEach((l) => l.classList.add('metal')); }
        el.classList.add('split-ready');
        const v = fade ? { yPercent: 55, opacity: 0, duration: 1.1, ease: 'power3.out', stagger: 0.08 }
                       : { yPercent: 112, duration: 1.2, ease: EXPO, stagger: 0.1 };
        if (inHero) v.delay = fade ? 0.42 : 0.12;
        else v.scrollTrigger = { trigger: el, start: 'top 90%', once: true, onEnter: (st) => { if (early()) st.animation.progress(1); } };
        return G.from(self.lines, v);
      },
    };
    if (!fade) opts.mask = 'lines';
    Split.create(el, opts);
  });

  // ---------- Pictures open like a curtain inside their frames ----------
  const DRIFT = '.cf-shot .browser > .pv, .show-grid > a .browser > .pv, .hub-card .im > img';
  $$('.cf-shot .browser > .pv, .show-grid > a .browser > .pv, .show-side .shot > img, .hub-card .im > img, .side-card .im > img, .notes .note .im > img, .door > img, .lived .map-in')
    .forEach((m) => {
      if (heroOf(m)) return;
      const drift = fine && m.matches(DRIFT);
      G.set(m, { clipPath: 'inset(100% 0% 0% 0%)', scale: drift ? 1.2 : 1.14, transformOrigin: '50% 60%' });
      ST.create({
        trigger: m.parentElement, start: 'top 94%', once: true,
        onEnter: () => {
          if (early()) { G.set(m, { clipPath: 'none', scale: drift ? 1.08 : 1 }); if (!drift) G.set(m, { clearProps: 'scale,transform' }); return; }
          // fast start so a quick scroll never meets an empty frame, long soft finish
          G.to(m, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.2, ease: 'power4.out', clearProps: 'clipPath' });
          G.to(m, { scale: drift ? 1.08 : 1, duration: 1.8, ease: EXPO, clearProps: drift ? '' : 'scale,transform' });
        },
      });
      // a slow drift inside the frame while it crosses the screen (mouse and trackpad only)
      if (drift) G.fromTo(m, { yPercent: -3 }, { yPercent: 3, ease: 'none', scrollTrigger: { trigger: m.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } });
    });

  // ---------- Charts draw themselves ----------
  // School-street crash screen: bars grow from zero, the percentages count with them.
  $$('svg.crash-chart').forEach((svg) => {
    const bars = $$('.bar', svg), vals = $$('.val', svg), grid = $$('.gl, .tk, .sep', svg);
    G.set(bars, { scaleX: 0, transformOrigin: '0% 50%' }); G.set(vals, { opacity: 0, x: -6 });
    ST.create({
      trigger: svg, start: 'top 82%', once: true,
      onEnter: () => {
        const tl = G.timeline();
        tl.from(grid, { opacity: 0, duration: 0.6, stagger: 0.02 }, 0)
          .to(bars, { scaleX: 1, duration: 1.1, ease: 'power3.out', stagger: 0.12 }, 0.1)
          .to(vals, { opacity: 1, x: 0, duration: 0.6, ease: 'power2.out', stagger: 0.12 }, 0.3);
        vals.forEach((v, i) => {
          const n = $('.num', v); if (!n) return;
          const end = parseFloat(n.textContent), o = { v: 0 };
          tl.to(o, { v: end, duration: 1.1, ease: 'power3.out', onUpdate: () => { n.textContent = o.v.toFixed(1); } }, 0.1 + i * 0.12);
        });
      },
    });
  });
  // Who drives, who walks: both lines are plotted left to right, each point lands as the line reaches it.
  $$('svg.hts').forEach((svg) => {
    const lines = $$('polyline.s1, polyline.s2', svg), dots = $$('circle.d1, circle.d2', svg), labels = $$('.dl', svg);
    if (!lines.length) return;
    lines.forEach((l) => { const len = l.getTotalLength(); l.style.strokeDasharray = len; l.style.strokeDashoffset = len; });
    const xs = dots.map((d) => +d.getAttribute('cx')), x0 = Math.min(...xs), x1 = Math.max(...xs);
    G.set(dots, { scale: 0, transformOrigin: '50% 50%' }); G.set(labels, { opacity: 0 });
    ST.create({
      trigger: svg, start: 'top 80%', once: true,
      onEnter: () => {
        const D = 1.5, tl = G.timeline();
        tl.to(lines, { strokeDashoffset: 0, duration: D, ease: 'none' }, 0);
        dots.forEach((d, i) => tl.to(d, { scale: 1, duration: 0.4, ease: 'back.out(2.2)' }, ((xs[i] - x0) / (x1 - x0 || 1)) * D));
        tl.to(labels, { opacity: 1, duration: 0.6, stagger: 0.08 }, D - 0.2);
      },
    });
  });

  // ---------- Ring cursor and magnetic buttons (mouse and trackpad only) ----------
  if (fine) {
    const cur = document.createElement('div');
    cur.className = 'cursor'; cur.setAttribute('aria-hidden', 'true');
    cur.innerHTML = '<div class="ring"><span></span></div>';
    document.body.appendChild(cur);
    const lab = $('span', cur);
    const xTo = G.quickTo(cur, 'x', { duration: 0.4, ease: 'power3.out' }), yTo = G.quickTo(cur, 'y', { duration: 0.4, ease: 'power3.out' });
    const PLAIN = '.btn, nav a, .toc a, .jump a, .mail-hint a, .doors-more a, .cx-steps li, .cx-ctl, .chips a, .sk-used a';
    const LABELS = [['.big-mail', 'Copy'], ['.cf-shot, .show-grid > a[data-pv-host]', 'Play'], ['[data-lb], .gallery figure', 'Open'],
                    ['.door, .hub-card, .side-card, .proof-row, .next-case, .notes .note, .w-item', 'View']];
    let on = false;
    addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return;
      if (!on) { G.set(cur, { x: e.clientX, y: e.clientY }); cur.classList.add('on'); on = true; }
      xTo(e.clientX); yTo(e.clientY);
    }, { passive: true });
    addEventListener('mouseout', (e) => { if (!e.relatedTarget) { cur.classList.remove('on'); on = false; } });
    addEventListener('pointerdown', () => cur.classList.add('is-down'));
    addEventListener('pointerup', () => cur.classList.remove('is-down'));
    document.addEventListener('pointerover', (e) => {
      const t = e.target; if (!(t instanceof Element)) return;
      let label = '';
      if (!t.closest(PLAIN)) for (const [sel, l] of LABELS) { if (t.closest(sel)) { label = l; break; } }
      const link = !label && t.closest('a, button, summary, label, select, [role="button"], .hx, [tabindex="0"]');
      if (label) lab.textContent = label;
      cur.classList.toggle('has-label', !!label);
      cur.classList.toggle('is-link', !!link);
      cur.style.visibility = t.closest('iframe, input, textarea') ? 'hidden' : '';
    });

    $$('.btn').forEach((b) => {
      if (b.closest('.lb, .book, .cx-ctl, .cx-load')) return;
      b.classList.add('mag');
      const bx = G.quickTo(b, 'x', { duration: 0.6, ease: 'power3.out' }), by = G.quickTo(b, 'y', { duration: 0.6, ease: 'power3.out' });
      b.addEventListener('pointermove', (e) => {
        if (e.pointerType !== 'mouse') return;
        const r = b.getBoundingClientRect();
        bx((e.clientX - r.left - r.width / 2) * 0.26); by((e.clientY - r.top - r.height / 2) * 0.38);
      });
      b.addEventListener('pointerleave', () => { bx(0); by(0); });
    });
  }

  // ---------- Work: the wayfinder shows the group and the project in view ----------
  const wf = $('.wayfinder'), groups = $$('[data-way]');
  if (wf && groups.length) {
    const nEl = $('.wf-n', wf), nameEl = $('.wf-name', wf), ticks = $('.wf-ticks', wf), cB = $('.wf-c b', wf), cI = $('.wf-c i', wf);
    const gTr = [], iTr = [];
    let gCur = -1, kCur = -1, queued = false;
    const goTo = (el) => { const y = el.getBoundingClientRect().top + scrollY - 96; window.__lenis ? window.__lenis.scrollTo(y, { duration: 1.2 }) : scrollTo({ top: y, behavior: 'smooth' }); };
    const setGroup = (gi) => {
      if (gi === gCur) return; gCur = gi; kCur = -1;
      const [n, name] = groups[gi].dataset.way.split('|'), items = $$('[data-way-item]', groups[gi]);
      nEl.textContent = n; nameEl.textContent = name; cI.textContent = items.length;
      ticks.replaceChildren(...items.map((it) => { const b = document.createElement('button'); b.type = 'button'; b.tabIndex = -1; b.innerHTML = '<i></i>'; b.addEventListener('click', () => goTo(it)); return b; }));
    };
    const update = () => {
      queued = false;
      const act = iTr.find((t) => t.st.isActive), gi = act ? act.gi : gTr.findIndex((t) => t.isActive);
      wf.classList.toggle('on', gi >= 0);
      if (gi < 0) return;
      setGroup(gi);
      const k = act ? act.k : 0;
      if (k !== kCur) { kCur = k; $$('button', ticks).forEach((b, j) => b.classList.toggle('on', j === k)); cB.textContent = k + 1; }
    };
    const queue = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };
    groups.forEach((g, gi) => {
      gTr.push(ST.create({ trigger: g, start: 'top 55%', end: 'bottom 55%', onToggle: queue }));
      $$('[data-way-item]', g).forEach((it, k) => iTr.push({ gi, k, st: ST.create({ trigger: it, start: 'top 55%', end: 'bottom 55%', onToggle: queue }) }));
    });
    update();
  }

  // ---------- Keep trigger positions true while lazy images load and fonts settle ----------
  let rT = 0;
  const refresh = () => { clearTimeout(rT); rT = setTimeout(() => ST.refresh(), 250); };
  if ('ResizeObserver' in window) new ResizeObserver(refresh).observe(document.body);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(refresh);
  addEventListener('load', refresh);
})();
