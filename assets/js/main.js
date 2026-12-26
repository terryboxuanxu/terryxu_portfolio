// Site interactions · motion v3 (v6 additions live in motion.js).
// Vendor: Lenis 1.3.8 (assets/vendor, loaded just before this file) for smooth wheel scrolling.
// Rules: only transform and opacity move; everything respects prefers-reduced-motion.
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const html = document.documentElement;
  const H = document.documentElement;
  const osReduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // ?test=calm: no scroll animations; ?test=native: the browser's own scrolling (see the head script)
  const reduce = osReduce || H.classList.contains('t-calm');
  const smooth = !osReduce && !H.classList.contains('t-native');
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const ROOT = document.body.dataset.root || '';
  const cssv = getComputedStyle(html);
  const ms = (name, d) => { const v = parseFloat(cssv.getPropertyValue(name)); return isNaN(v) ? d : v; };
  const T = { fast: ms('--t-fast', 120), mid: ms('--t-mid', 500), slow: ms('--t-slow', 1000), stagger: ms('--stagger', 70) };
  const EASE = 'cubic-bezier(.16,1,.3,1)', EASE_IO = 'cubic-bezier(.65,0,.35,1)';
  const canVT = typeof document.startViewTransition === 'function' && !reduce;
  const crossDocVT = html.classList.contains('xvt');
  const pad = (k) => String(k).padStart(2, '0');

  // ---------- Smooth scroll ----------
  let lenis = null;
  if (smooth && typeof window.Lenis === 'function') {
    try {
      lenis = new window.Lenis({
        lerp: 0.095, wheelMultiplier: 0.95, smoothWheel: true, autoRaf: true,
        anchors: { offset: -96 },
        prevent: (node) => node.classList && (node.classList.contains('book') || node.classList.contains('zoom') || node.classList.contains('lb')),
      });
    } catch (e) { lenis = null; }
  }
  window.__lenis = lenis;
  if (lenis && window.ScrollTrigger) lenis.on('scroll', window.ScrollTrigger.update); // keep GSAP's scroll triggers in step with Lenis
  const scrollToY = (y) => (lenis ? lenis.scrollTo(y, { duration: 1.2 }) : scrollTo({ top: y, behavior: reduce ? 'auto' : 'smooth' }));
  let locks = 0;
  const lock = (on) => {
    locks = Math.max(0, locks + (on ? 1 : -1));
    const l = locks > 0; html.classList.toggle('is-locked', l);
    if (lenis) (l ? lenis.stop() : lenis.start());
  };

  // ---------- Page transitions (fallback when cross-document View Transitions are unavailable) ----------
  if (!crossDocVT && !reduce) {
    $$('a[href]').forEach((a) => {
      const href = a.getAttribute('href');
      if (!href || href.startsWith('#') || href.startsWith('mailto:') || a.target === '_blank' || /^https?:/.test(href)) return;
      a.addEventListener('click', (e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button || e.defaultPrevented) return;
        e.preventDefault(); document.body.classList.add('leaving');
        setTimeout(() => (location.href = href), 260);
      });
    });
    addEventListener('pageshow', (e) => { if (e.persisted) document.body.classList.remove('leaving'); });
  }

  // ---------- Scroll-linked chrome: progress, back-to-top, nav that hides going down ----------
  const bar = $('.progress'), toTop = $('.to-top'), nav = $('.nav');
  let lastY = scrollY, run = 0, navHidden = false, navHover = false, ticking = false;
  const setNav = (h) => { if (h !== navHidden) { navHidden = h; document.body.classList.toggle('nav-hidden', h); } };
  if (nav) {
    nav.addEventListener('pointerenter', () => { navHover = true; setNav(false); });
    nav.addEventListener('pointerleave', () => (navHover = false));
    nav.addEventListener('focusin', () => setNav(false));
  }
  // show the nav when the pointer comes near the top edge
  if (finePointer) addEventListener('pointermove', (e) => { if (navHidden && e.clientY < 70) setNav(false); }, { passive: true });
  function onFrame() {
    ticking = false;
    const y = scrollY, max = html.scrollHeight - innerHeight;
    if (bar) bar.style.transform = `scaleX(${max > 0 ? Math.min(1, y / max) : 0})`;
    if (toTop) toTop.classList.toggle('is-visible', y > innerHeight * 0.8);
    const dy = y - lastY; lastY = y;
    run = (dy > 0) === (run > 0) ? run + dy : dy; // distance travelled in the current direction
    if (y < 120) setNav(false);
    else if (run > 48 && !navHover && !locks) setNav(true);
    else if (run < -24) setNav(false);
    if (window.__bgParallax) window.__bgParallax(y);
  }
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onFrame); } }, { passive: true });
  onFrame();
  if (toTop) toTop.addEventListener('click', () => scrollToY(0));

  // ---------- Cursor glow (pointer devices only) ----------
  const glow = $('.cursor-light');
  if (glow && finePointer && !reduce) {
    let x = innerWidth / 2, y = innerHeight / 2, cx = x, cy = y, looping = false;
    const loop = () => {
      cx += (x - cx) * 0.12; cy += (y - cy) * 0.12;
      glow.style.transform = `translate3d(${cx - 260}px, ${cy - 260}px, 0)`;
      if (Math.abs(x - cx) + Math.abs(y - cy) > 0.4) requestAnimationFrame(loop); else looping = false;
    };
    addEventListener('pointermove', (e) => {
      x = e.clientX; y = e.clientY; document.body.classList.add('has-pointer');
      if (!looping) { looping = true; requestAnimationFrame(loop); }
    }, { passive: true });
    document.addEventListener('pointerleave', () => document.body.classList.remove('has-pointer'));
  }

  // ---------- Reveal on enter, staggered by batch ----------
  const settle = (el) => {
    // after the reveal, hand the element back to its own transitions
    const m = el.className.match(/\bd(\d)\b/);
    const delay = m ? m[1] * T.stagger : (parseFloat(el.style.getPropertyValue('--rd')) || 0);
    let done = false;
    const fin = () => { if (done) return; done = true; el.removeEventListener('transitionend', onEnd); el.classList.remove('rv', 'in'); el.style.removeProperty('--rd'); };
    const onEnd = (e) => { if (e.target === el && e.propertyName === 'transform') fin(); };
    el.addEventListener('transitionend', onEnd);
    setTimeout(fin, T.slow + delay + 400);
  };
  const reveal = (el, k) => {
    if (el.classList.contains('rv') && !/\bd\d\b/.test(el.className) && k) el.style.setProperty('--rd', Math.min(k, 6) * T.stagger + 'ms');
    el.classList.add('in');
    if (el.classList.contains('rv')) settle(el);
  };
  if (reduce || !('IntersectionObserver' in window)) {
    $$('.rv, .rv-line').forEach((el) => { el.classList.add('in'); el.classList.remove('rv'); });
  } else {
    const io = new IntersectionObserver((entries) => {
      const ins = entries.filter((e) => e.isIntersecting)
        .sort((a, b) => (a.boundingClientRect.top - b.boundingClientRect.top) || (a.boundingClientRect.left - b.boundingClientRect.left));
      let k = 0;
      ins.forEach((e) => { io.unobserve(e.target); reveal(e.target, e.target.classList.contains('rv') ? k++ : 0); });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    $$('.rv, .rv-line').forEach((el) => io.observe(el));
  }

  // ---------- Signature path lengths ----------
  $$('.sig .draw').forEach((p) => p.style.setProperty('--len', Math.ceil(p.getTotalLength()) + 2));

  // ---------- Count up once, when visible ----------
  if (!reduce && 'IntersectionObserver' in window) {
    const cio = new IntersectionObserver((es) => es.forEach((e) => {
      if (!e.isIntersecting) return; cio.unobserve(e.target);
      const el = e.target, raw = el.dataset.count, end = parseFloat(raw), dec = (raw.split('.')[1] || '').length;
      const pre = el.dataset.pre || '', suf = el.dataset.suf || '', t0 = performance.now(), dur = 1400;
      const fmt = (v) => pre + v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + suf;
      const f = (t) => {
        const p = Math.max(0, Math.min(1, (t - t0) / dur)), k = p === 1 ? 1 : 1 - Math.pow(2, -10 * p);
        el.textContent = fmt(end * k); if (p < 1) requestAnimationFrame(f);
      };
      requestAnimationFrame(f);
    }), { threshold: 0.6 });
    $$('[data-count]').forEach((el) => { if (!isNaN(parseFloat(el.dataset.count))) cio.observe(el); });
  }

  // ---------- Footer observation ----------
  const obs = $('#obs');
  if (obs) {
    const facts = [
      'St. Louis has 3.3 acres of surface parking for every 1,000 downtown jobs.',
      'Surface parking covers 20% of downtown Albuquerque, the highest share of 50 U.S. downtowns.',
      'Across 50 U.S. downtowns, 5,407 acres are surface parking lots.',
      'Around Philadelphia, households under $10,000 a year make 28% of their trips by car; from $50,000 up, more than 80%.',
      'A shaded walking route is often only a minute longer than the fastest one.'
    ];
    obs.textContent = facts[Math.floor(Math.random() * facts.length)];
  }

  // ---------- Featured wheel ----------
  // One step per wheel gesture (not per event), spring settle, hover to bring an item forward (debounced),
  // the page keeps scrolling past the first and last item, auto-advance pauses on hover and off-screen.
  const wheel = $('.wheel');
  if (wheel) {
    const items = $$('.w-item', wheel), n = items.length, dots = $('.wheel-ui', wheel);
    let cur = 0, timer = 0, hoverT = 0, hovering = false, visible = true, lastGo = 0;
    items.forEach((it, i) => {
      const b = document.createElement('button'); b.type = 'button';
      b.setAttribute('aria-label', 'Show ' + (($('b', it) || {}).textContent || 'item ' + (i + 1)));
      b.addEventListener('click', () => go(i)); dots.appendChild(b);
    });
    const off = (i) => { let k = (i - cur) % n; if (k > n / 2) k -= n; if (k < -n / 2) k += n; return k; };
    function layout() {
      const H = wheel.clientHeight, gap = Math.min(170, H * 0.27);
      items.forEach((el, i) => {
        const k = off(i), a = Math.abs(k), vis = a <= 2;
        el.style.transform = `translate3d(-50%, -50%, 0) translateY(${k * gap}px) translateZ(${-a * 160}px) rotateX(${-k * 16}deg) scale(${1 - a * 0.14})`;
        el.style.opacity = vis ? (a === 0 ? 1 : a === 1 ? 0.55 : 0.18) : 0;
        el.style.zIndex = 10 - a; el.style.pointerEvents = vis ? 'auto' : 'none';
        el.classList.toggle('side', a !== 0); el.tabIndex = a === 0 ? 0 : -1;
        const v = $('video', el);
        if (v) { if (a === 0 && visible && !reduce) v.play().catch(() => {}); else v.pause(); }
      });
      $$('button', dots).forEach((b, i) => b.classList.toggle('on', i === cur));
    }
    function go(i) { cur = (i + n) % n; lastGo = performance.now(); layout(); restart(); }
    function restart() {
      clearInterval(timer);
      if (!reduce) timer = setInterval(() => { if (!hovering && visible && !document.hidden) { cur = (cur + 1) % n; lastGo = performance.now(); layout(); } }, 5600);
    }
    // hover: only after the wheel has settled and the pointer has actually moved, so items never chain-rotate
    let pend = null;
    wheel.addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return;
      hovering = true;
      const it = e.target.closest('.w-item'); const i = items.indexOf(it);
      if (i < 0 || off(i) === 0 || performance.now() - lastGo < 900) { clearTimeout(hoverT); pend = null; return; }
      if (pend === i) return;
      pend = i; clearTimeout(hoverT); hoverT = setTimeout(() => { pend = null; go(i); }, 260);
    });
    wheel.addEventListener('pointerleave', () => { hovering = false; pend = null; clearTimeout(hoverT); });
    items.forEach((el, i) => el.addEventListener('click', (e) => { if (off(i) !== 0) { e.preventDefault(); clearTimeout(hoverT); go(i); } }));
    // wheel gestures: step once, then swallow the rest of the gesture (inertia) until it goes quiet
    let gestureEnd = 0, stepAt = 0, inGesture = false;
    wheel.addEventListener('wheel', (e) => {
      const dy = Math.abs(e.deltaY) >= Math.abs(e.deltaX) ? e.deltaY : 0;
      if (!dy) return;
      const now = performance.now();
      if (inGesture && now - gestureEnd > 200 && now - stepAt > 420) inGesture = false;
      const dir = dy > 0 ? 1 : -1;
      if (!inGesture && ((dir > 0 && cur === n - 1) || (dir < 0 && cur === 0))) return; // let the page scroll on
      e.preventDefault(); e.stopPropagation(); gestureEnd = now;
      if (inGesture || Math.abs(dy) < 4) return;
      inGesture = true; stepAt = now; go(cur + dir);
    }, { passive: false });
    wheel.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowRight') { e.preventDefault(); go(cur + 1); items[cur].focus({ preventScroll: true }); }
      if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') { e.preventDefault(); go(cur - 1); items[cur].focus({ preventScroll: true }); }
    });
    if ('IntersectionObserver' in window) new IntersectionObserver(([e]) => { visible = e.isIntersecting; layout(); }, { threshold: 0.2 }).observe(wheel);
    document.addEventListener('visibilitychange', layout);
    addEventListener('resize', layout); layout(); restart();
  }

  // ---------- Segmented filter with layout animation ----------
  const seg = $('.seg');
  if (seg) {
    const pill = $('.pill', seg), btns = $$('button', seg), count = $('.filter-bar .count'), barEl = $('.filter-bar');
    const place = (b) => {
      pill.style.width = b.offsetWidth + 'px'; pill.style.height = b.offsetHeight + 'px';
      pill.style.transform = `translate3d(${b.offsetLeft}px, ${b.offsetTop}px, 0)`;
    };
    const apply = (tag, animate) => {
      const els = $$('[data-tags]');
      const before = new Map();
      if (animate) els.forEach((el) => { if (!el.classList.contains('hide')) before.set(el, el.getBoundingClientRect().top); });
      let shown = 0;
      els.forEach((el) => {
        const ok = tag === 'all' || el.dataset.tags.split(' ').includes(tag);
        el.classList.toggle('hide', !ok);
        if (ok && el.dataset.tally !== 'no') shown++;
      });
      if (count) count.textContent = shown + (shown === 1 ? ' project' : ' projects');
      if (!animate || reduce) return;
      // FLIP: what stays slides to its new place, what arrives fades up
      let k = 0;
      els.forEach((el) => {
        if (el.classList.contains('hide') || el.closest('.hide') !== el && el.closest('.hide')) return;
        const top = el.getBoundingClientRect().top;
        if (top > innerHeight * 1.2) return;
        const was = before.get(el);
        if (was !== undefined && Math.abs(was - top) > 1 && Math.abs(was - top) < innerHeight) {
          el.animate([{ transform: `translate3d(0, ${was - top}px, 0)` }, { transform: 'none' }], { duration: 700, easing: EASE });
        } else if (was === undefined) {
          el.classList.remove('rv', 'in'); // this fade replaces its scroll reveal
          el.animate([{ opacity: 0, transform: 'translate3d(0, 18px, 0)' }, { opacity: 1, transform: 'none' }], { duration: 700, delay: 60 + k++ * T.stagger, easing: EASE, fill: 'backwards' });
        }
      });
    };
    btns.forEach((b) => b.addEventListener('click', () => {
      if (b.classList.contains('on')) return;
      btns.forEach((x) => { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', x === b); });
      place(b); apply(b.dataset.f, true);
      // keep the results in view: bring the list top up under the bar if we are far below it
      if (barEl) { const r = barEl.parentElement.getBoundingClientRect(); if (r.top < -innerHeight * 0.5) scrollToY(scrollY + r.top - 20); }
    }));
    const first = btns.find((b) => b.classList.contains('on')) || btns[0];
    requestAnimationFrame(() => { pill.style.transition = 'none'; place(first); pill.offsetWidth; pill.style.transition = ''; });
    addEventListener('resize', () => place(btns.find((b) => b.classList.contains('on'))));
    apply(first.dataset.f, false);
  }

  // ---------- Lightbox (image grows out of its thumbnail where View Transitions exist) ----------
  const lb = $('.lb');
  if (lb) {
    const img = $('img', lb), cap = $('.lb-cap', lb);
    let group = [], gi = 0, origin = null;
    const srcOf = (el) => el.dataset.full || ($('img', el) || {}).src || '';
    const load = (u) => { img.src = u; return img.decode ? img.decode().catch(() => {}) : Promise.resolve(); };
    const setCap = () => { cap.textContent = group[gi].dataset.cap || ''; };
    function openLB(el) {
      group = $$(`[data-lb="${el.dataset.lb}"]`); gi = group.indexOf(el); origin = $('img', el);
      const show = () => { lb.classList.add('open'); setCap(); };
      lock(true);
      if (canVT && origin) {
        lb.classList.add('via-vt'); origin.style.viewTransitionName = 'lb-img';
        const t = document.startViewTransition(async () => {
          origin.style.viewTransitionName = ''; img.style.viewTransitionName = 'lb-img';
          await Promise.race([load(srcOf(el)), new Promise((r) => setTimeout(r, 700))]); show();
        });
        t.finished.finally(() => { img.style.viewTransitionName = ''; lb.classList.remove('via-vt'); });
      } else { load(srcOf(el)); show(); }
    }
    function closeLB() {
      if (!lb.classList.contains('open')) return;
      const back = origin && group[gi] && $('img', group[gi]) === origin && origin.getBoundingClientRect().bottom > 0 && origin.getBoundingClientRect().top < innerHeight;
      const hide = () => lb.classList.remove('open', 'via-vt');
      if (canVT && back) {
        img.style.viewTransitionName = 'lb-img';
        const t = document.startViewTransition(() => { img.style.viewTransitionName = ''; origin.style.viewTransitionName = 'lb-img'; hide(); });
        t.finished.finally(() => { origin.style.viewTransitionName = ''; });
      } else hide();
      lock(false);
    }
    const step = (d) => {
      gi = (gi + d + group.length) % group.length;
      img.classList.add('swap');
      setTimeout(() => { load(srcOf(group[gi])).then(() => img.classList.remove('swap')); setCap(); }, 160);
    };
    $$('[data-lb]').forEach((el) => el.addEventListener('click', () => openLB(el)));
    $('.lb-close', lb).addEventListener('click', closeLB);
    $('.lb-nav.p', lb).addEventListener('click', () => step(-1));
    $('.lb-nav.n', lb).addEventListener('click', () => step(1));
    lb.addEventListener('click', (e) => { if (e.target === lb) closeLB(); });
    addEventListener('keydown', (e) => {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') closeLB(); if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1);
    });
  }

  // ---------- Before / after slider ----------
  $$('.compare').forEach((c) => {
    const set = (x) => { const r = c.getBoundingClientRect(); c.style.setProperty('--x', Math.max(0, Math.min(100, (x - r.left) / r.width * 100)) + '%'); };
    let on = false;
    c.addEventListener('pointerdown', (e) => { on = true; c.setPointerCapture(e.pointerId); set(e.clientX); });
    c.addEventListener('pointermove', (e) => { if (on) set(e.clientX); });
    c.addEventListener('pointerup', () => (on = false));
  });

  // ---------- Case-study TOC highlight ----------
  const toc = $$('.toc a');
  if (toc.length) {
    const tio = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting) toc.forEach((a) => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
    }), { rootMargin: '-30% 0px -60% 0px' });
    toc.forEach((a) => { const s = $(a.getAttribute('href')); if (s) tio.observe(s); });
  }

  // ---------- Click-to-load embeds ----------
  $$('[data-embed]').forEach((el) => el.addEventListener('click', () => {
    const f = document.createElement('iframe'); f.src = el.dataset.embed; f.loading = 'lazy'; f.allow = 'fullscreen';
    f.style.cssText = 'width:100%;aspect-ratio:16/10;border:0;display:block;background:#0d0e10';
    f.setAttribute('data-lenis-prevent', '');
    el.replaceWith(f);
  }));

  // ---------- Flipbook ----------
  // Clean page turn (no shadow): drag the page and let go, click an edge, or use the keyboard.
  // Thumbnail strip, full screen, ±2 pages preloaded, sharp zoom from the -z files.
  const book = $('.book');
  if (book && window.BOOKS) {
    const BOOKS = window.BOOKS;
    const stage = $('.stage', book), spread = $('.spread', book), pg = $('.pg', spread), cnt = $('.cnt', book);
    const title = $('.t', book), strip = $('.book-bottom', book), fullBtn = $('.b-full', book);
    let n = 0, i = 0, key = '', busy = false, queued = 0, fromEl = null, suppressClick = false;
    const AV = document.body.dataset.av || '1';
    const file = (p, sz) => `${ROOT}assets/arch/${key}/${pad(p + 1)}${sz}.webp?v=${AV}`;
    const hi = (p) => file(p, ''), lo = (p) => file(p, '-s'), zz = (p) => file(p, '-z');
    const bgOf = (p) => `url("${hi(p)}"), url("${lo(p)}")`;
    const cache = new Map();
    const pre = (p) => { if (p < 0 || p >= n) return null; const u = hi(p); if (!cache.has(u)) { const im = new Image(); im.decoding = 'async'; im.src = u; cache.set(u, im); } return cache.get(u); };
    const ready = (p) => { const im = pre(p); return im && im.decode ? Promise.race([im.decode().catch(() => {}), new Promise((r) => setTimeout(r, 600))]) : Promise.resolve(); };
    const mk = (tag, cls) => { const e = document.createElement(tag); e.className = cls; return e; };
    book.tabIndex = -1;

    function size() {
      if (!key) return;
      // whole pixels everywhere: an even width puts the spine on a pixel boundary, and the box is nudged so its
      // edges land on pixels too, so the turning leaf and the page beneath it line up exactly
      const ar = BOOKS[key].ar || 2481 / 1754;
      let w = Math.floor(Math.min(stage.clientWidth, stage.clientHeight * ar)); w -= w % 2;
      spread.style.aspectRatio = ''; spread.style.width = w + 'px'; spread.style.height = Math.round(w / ar) + 'px'; spread.style.translate = '';
      const r = spread.getBoundingClientRect(), dx = Math.round(r.left) - r.left, dy = Math.round(r.top) - r.top;
      if (dx || dy) spread.style.translate = `${dx}px ${dy}px`;
    }
    // counter, thumbnails and edge state follow the target page as soon as a turn starts
    function meta(p) {
      cnt.textContent = `${pad(p + 1)} / ${pad(n)}`;
      const bs = $$('button', strip);
      bs.forEach((b, k) => { b.classList.toggle('on', k === p); if (k === p) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
      const on = bs[p];
      if (on) strip.scrollTo({ left: on.offsetLeft - strip.clientWidth / 2 + on.offsetWidth / 2, behavior: reduce ? 'auto' : 'smooth' });
      for (let d = 1; d <= 2; d++) { pre(p + d); pre(p - d); }
      book.classList.toggle('first', p === 0); book.classList.toggle('last', p === n - 1);
    }
    function paint() { pg.style.backgroundImage = bgOf(i); meta(i); }
    function build() {
      strip.innerHTML = '';
      for (let j = 0; j < n; j++) {
        const b = mk('button', ''); b.type = 'button'; b.setAttribute('aria-label', 'Page ' + (j + 1));
        const im = mk('img', ''); im.alt = ''; im.loading = 'lazy'; im.decoding = 'async'; im.src = lo(j);
        b.appendChild(im); b.addEventListener('click', () => jump(j)); strip.appendChild(b);
      }
    }
    function open(k, start = 0, src = null) {
      const B = BOOKS[k]; if (!B) return;
      key = k; n = B.n; i = Math.max(0, Math.min(start, n - 1)); fromEl = src;
      title.innerHTML = `<b>${B.title}</b><span class="sub">${B.sub || ''}</span>`;
      build();
      const show = () => { book.classList.add('open'); size(); paint(); };
      lock(true);
      const img = src && $('img', src);
      if (canVT && img) {
        book.classList.add('via-vt'); img.style.viewTransitionName = 'book-spread';
        const t = document.startViewTransition(async () => {
          img.style.viewTransitionName = ''; spread.style.viewTransitionName = 'book-spread';
          show(); await Promise.race([ready(i), new Promise((r) => setTimeout(r, 350))]);
        });
        t.finished.finally(() => { spread.style.viewTransitionName = ''; book.classList.remove('via-vt'); });
      } else { pre(i); show(); }
      history.replaceState(null, '', '#' + k);
      setTimeout(() => book.focus({ preventScroll: true }), 50);
    }
    function close() {
      if (!book.classList.contains('open')) return;
      if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
      const img = fromEl && $('img', fromEl);
      const inView = img && img.getBoundingClientRect().bottom > 0 && img.getBoundingClientRect().top < innerHeight;
      if (canVT && img && inView && i === 0) {
        spread.style.viewTransitionName = 'book-spread';
        const t = document.startViewTransition(() => { spread.style.viewTransitionName = ''; img.style.viewTransitionName = 'book-spread'; book.classList.remove('open'); });
        t.finished.finally(() => { img.style.viewTransitionName = ''; });
      } else if (!reduce) {
        book.classList.add('closing');
        setTimeout(() => book.classList.remove('open', 'closing'), 320);
      } else book.classList.remove('open');
      lock(false);
      history.replaceState(null, '', location.pathname + location.search);
      if (fromEl) fromEl.focus && fromEl.focus({ preventScroll: true });
    }

    // a leaf: current page's outer half on the front, next page's inner half on the back,
    // with the next page's outer half revealed underneath
    function makeLeaf(dir, j) {
      spread.style.setProperty('--sw', spread.getBoundingClientRect().width + 'px'); // faces size the page in px, not % of their own box
      const leaf = mk('div', 'leaf ' + (dir > 0 ? 'fwd' : 'back'));
      const fr = mk('div', 'face front'), bk = mk('div', 'face backf');
      fr.style.backgroundImage = bgOf(i); bk.style.backgroundImage = bgOf(j);
      bk.style.opacity = 0;
      leaf.append(fr, bk);
      const under = mk('div', 'pg under');
      under.style.backgroundImage = bgOf(j);
      under.style.clipPath = dir > 0 ? 'inset(0 0 0 50%)' : 'inset(0 50% 0 0)';
      spread.append(under, leaf);
      return { leaf, under, dir, j };
    }
    // GPUs draw an edge-on layer as a dark hairline at the spine, so neither face is shown within a degree of 90°
    const EDGE = 1;
    function faces(L, ang) { const a = Math.abs(ang); L.leaf.children[0].style.opacity = a < 90 - EDGE ? 1 : 0; L.leaf.children[1].style.opacity = a > 90 + EDGE ? 1 : 0; }
    function faceFade(L, from, to, opts) {
      const A = Math.abs(from), B = Math.abs(to), [fr, bk] = L.leaf.children;
      if (Math.max(A, B) <= 90 - EDGE || Math.min(A, B) >= 90 + EDGE || A === B) { faces(L, to); return; }
      const off = (ang) => Math.min(1, Math.max(0, (ang - A) / (B - A)));
      const lo = off(90 - EDGE), hi = off(90 + EDGE);
      const step = (v0, at, v1) => [{ opacity: v0, offset: 0 }, { opacity: v0, offset: at }, { opacity: v1, offset: at }, { opacity: v1, offset: 1 }];
      fr.style.opacity = ''; bk.style.opacity = '';
      fr.animate(A < B ? step(1, lo, 0) : step(0, lo, 1), opts);
      bk.animate(A < B ? step(0, hi, 1) : step(1, hi, 0), opts);
    }
    function finishLeaf(L, from, complete, dur) {
      const to = complete ? (L.dir > 0 ? -180 : 180) : 0;
      meta(complete ? L.j : i);
      const opts = { duration: dur, easing: complete ? 'cubic-bezier(.45,.05,.25,1)' : EASE, fill: 'forwards' };
      faceFade(L, from, to, opts);
      const a = L.leaf.animate([{ transform: `rotateY(${from}deg)` }, { transform: `rotateY(${to}deg)` }], opts);
      return a.finished.catch(() => {}).then(() => {
        if (complete) { i = L.j; paint(); }
        L.leaf.remove(); L.under.remove(); busy = false;
        if (queued) { const d = queued; queued = 0; turn(d); }
      });
    }
    const nudge = (dir) => { if (!reduce) spread.animate([{ transform: 'none' }, { transform: `translate3d(${-dir * 10}px,0,0)` }, { transform: 'none' }], { duration: 360, easing: EASE_IO }); };
    function turn(dir) {
      const j = i + dir;
      if (j < 0 || j >= n) { nudge(dir); return; }
      if (busy) { queued = dir; return; }
      if (reduce) { i = j; paint(); return; }
      busy = true;
      finishLeaf(makeLeaf(dir, j), 0, true, 820); // thumbnails already hold every page's small image underneath
    }
    function jump(j) { if (j === i || busy) return; if (Math.abs(j - i) === 1) return turn(j - i); i = j; pg.animate && !reduce && pg.animate([{ opacity: 0.4 }, { opacity: 1 }], { duration: 360, easing: EASE }); paint(); }

    // drag to turn: the leaf follows the pointer; let go past halfway (or flick) to finish
    let drag = null;
    spread.addEventListener('pointerdown', (e) => {
      if (busy || e.button !== 0 || reduce) return;
      drag = { x: e.clientX, id: e.pointerId, L: null, ang: 0, v: 0, lx: e.clientX, lt: performance.now() };
    });
    spread.addEventListener('pointermove', (e) => {
      if (!drag || e.pointerId !== drag.id) return;
      const dx = e.clientX - drag.x;
      if (!drag.L) {
        if (Math.abs(dx) < 10) return;
        const dir = dx < 0 ? 1 : -1, j = i + dir;
        if (j < 0 || j >= n) { drag = null; nudge(dir); return; }
        spread.setPointerCapture(e.pointerId); spread.classList.add('dragging');
        busy = true; drag.L = makeLeaf(dir, j); pre(j);
      }
      const half = spread.clientWidth / 2, p = Math.max(0, Math.min(1, (drag.L.dir > 0 ? -dx : dx) / (half * 1.15)));
      drag.ang = p * 180 * (drag.L.dir > 0 ? -1 : 1);
      drag.L.leaf.style.transform = `rotateY(${drag.ang}deg)`; faces(drag.L, drag.ang);
      const now = performance.now(); drag.v = (e.clientX - drag.lx) / Math.max(1, now - drag.lt); drag.lx = e.clientX; drag.lt = now;
    });
    const endDrag = () => {
      if (!drag) return; const d = drag; drag = null;
      if (!d.L) return;
      spread.classList.remove('dragging'); suppressClick = true; setTimeout(() => (suppressClick = false), 50);
      const p = Math.abs(d.ang) / 180, flick = (d.L.dir > 0 ? -d.v : d.v) > 0.45;
      const complete = p > 0.5 || (flick && p > 0.06);
      d.L.leaf.style.transform = '';
      finishLeaf(d.L, d.ang, complete, 240 + (complete ? 1 - p : p) * 560);
    };
    spread.addEventListener('pointerup', endDrag); spread.addEventListener('pointercancel', endDrag);

    $$('[data-book]').forEach((el) => el.addEventListener('click', (e) => { e.preventDefault(); open(el.dataset.book, 0, el); }));
    $('.hot.r', book).addEventListener('click', () => { if (!suppressClick) turn(1); });
    $('.hot.l', book).addEventListener('click', () => { if (!suppressClick) turn(-1); });
    $('.b-close', book).addEventListener('click', close);
    $('.b-zoom', book).addEventListener('click', () => zoomOpen(zz(i)));
    spread.addEventListener('dblclick', () => zoomOpen(zz(i)));
    if (fullBtn && document.fullscreenEnabled) {
      fullBtn.hidden = false;
      fullBtn.addEventListener('click', () => (document.fullscreenElement ? document.exitFullscreen() : book.requestFullscreen()).catch(() => {}));
      document.addEventListener('fullscreenchange', () => requestAnimationFrame(size));
    }
    addEventListener('resize', size);
    addEventListener('keydown', (e) => {
      if (!book.classList.contains('open') || zoom.classList.contains('open')) return;
      if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') { e.preventDefault(); turn(1); }
      else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); turn(-1); }
      else if (e.key === 'Home') jump(0);
      else if (e.key === 'End') jump(n - 1);
      else if (e.key === 'Escape' && !document.fullscreenElement) close();
      else if ((e.key === 'f' || e.key === 'F') && fullBtn && !fullBtn.hidden) fullBtn.click();
    });
    const h = location.hash.slice(1);
    if (h && BOOKS[h]) setTimeout(() => open(h, 0, null), 350);

    // ---------- Zoom viewer: full-resolution spread, wheel to zoom, drag to pan ----------
    const zoom = $('.zoom'), zimg = $('img', zoom);
    zoom.setAttribute('data-lenis-prevent', '');
    let s = 1, tx = 0, ty = 0, zdrag = null;
    const apply = () => (zimg.style.transform = `translate3d(${tx}px, ${ty}px, 0) scale(${s})`);
    function fit() { const k = Math.min(innerWidth / zimg.naturalWidth, innerHeight / zimg.naturalHeight); s = k; tx = (innerWidth - zimg.naturalWidth * k) / 2; ty = (innerHeight - zimg.naturalHeight * k) / 2; apply(); }
    function zoomOpen(u) { zimg.onload = fit; zimg.src = u; zoom.classList.add('open'); if (zimg.complete && zimg.naturalWidth) fit(); }
    function zoomAt(f, cx, cy) { const ns = Math.max(0.2, Math.min(4, s * f)); tx = cx - (cx - tx) * ns / s; ty = cy - (cy - ty) * ns / s; s = ns; apply(); }
    zoom.addEventListener('wheel', (e) => { e.preventDefault(); zoomAt(e.deltaY < 0 ? 1.12 : 1 / 1.12, e.clientX, e.clientY); }, { passive: false });
    zoom.addEventListener('dblclick', (e) => zoomAt(s < 1 ? 1 / s : 1 / 2, e.clientX, e.clientY));
    zoom.addEventListener('pointerdown', (e) => { if (e.target.closest('.z-ui')) return; zdrag = [e.clientX - tx, e.clientY - ty]; zoom.setPointerCapture(e.pointerId); zoom.style.cursor = 'grabbing'; });
    zoom.addEventListener('pointermove', (e) => { if (zdrag) { tx = e.clientX - zdrag[0]; ty = e.clientY - zdrag[1]; apply(); } });
    zoom.addEventListener('pointerup', () => { zdrag = null; zoom.style.cursor = ''; });
    $('.z-close', zoom).addEventListener('click', () => zoom.classList.remove('open'));
    $('.z-in', zoom).addEventListener('click', () => zoomAt(1.4, innerWidth / 2, innerHeight / 2));
    $('.z-out', zoom).addEventListener('click', () => zoomAt(1 / 1.4, innerWidth / 2, innerHeight / 2));
    addEventListener('keydown', (e) => { if (zoom.classList.contains('open') && e.key === 'Escape') zoom.classList.remove('open'); });
  }

  // ---------- Guided demo: the sticky video follows the step in view ----------
  // Scrolling (or clicking) a step seeks the video to that step and loops it; "play" runs the whole demo and
  // the highlighted step follows the video instead.
  $$('.cx-demo').forEach((demo) => {
    const video = $('video', demo), steps = $$('.cx-steps li', demo), bar = $('.cx-ctl .bar', demo), fill = $('.cx-ctl .bar i', demo);
    const playBtn = $('.cx-ctl .play', demo), tEl = $('.cx-ctl .t', demo), capEl = $('.cx-ctl .cap', demo);
    if (!video || !steps.length) return;
    const at = steps.map((li) => parseFloat(li.dataset.at) || 0);
    let cur = -1, full = false, ready = false, inView = false;
    const fmt = (x) => `${Math.floor(x / 60)}:${String(Math.floor(x % 60)).padStart(2, '0')}`;
    const ICON_PLAY = '<svg viewBox="0 0 12 12"><path d="M3 1.5v9l7.5-4.5z" fill="currentColor"/></svg>', ICON_PAUSE = '<svg viewBox="0 0 12 12"><path d="M2.5 1.5h2.5v9H2.5zM7 1.5h2.5v9H7z" fill="currentColor"/></svg>';
    const endOf = (k) => (k + 1 < at.length ? at[k + 1] : video.duration || 1e9);
    const mark = (k) => { cur = k; steps.forEach((li, j) => li.classList.toggle('on', j === k)); if (capEl) capEl.textContent = k >= 0 ? $('h3', steps[k]).textContent : ''; };
    const load = () => { if (!ready) { video.preload = 'auto'; ready = true; } };
    function goStep(k, play = true) {
      load(); full = false; mark(k);
      const seek = () => { try { video.currentTime = at[k] + 0.05; } catch (e) { /* not seekable yet */ } if (play && !reduce) video.play().catch(() => {}); };
      if (video.readyState >= 1) seek(); else video.addEventListener('loadedmetadata', seek, { once: true });
    }
    video.addEventListener('timeupdate', () => {
      const t = video.currentTime, d = video.duration || 1;
      if (fill) fill.style.transform = `scaleX(${t / d})`;
      if (tEl) tEl.textContent = `${fmt(t)} / ${fmt(d)}`;
      if (full) { let k = 0; at.forEach((a, j) => { if (t >= a - 0.05) k = j; }); if (k !== cur) mark(k); }
      else if (cur >= 0 && t >= endOf(cur) - 0.08) { video.currentTime = at[cur] + 0.05; } // loop the current step
    });
    video.addEventListener('loadedmetadata', () => {
      if (!bar) return; $$('u', bar).forEach((u) => u.remove());
      at.forEach((a, j) => { if (!j) return; const u = document.createElement('u'); u.style.left = (a / video.duration * 100) + '%'; bar.appendChild(u); });
    });
    const sync = () => { playBtn.innerHTML = video.paused ? ICON_PLAY : ICON_PAUSE; playBtn.setAttribute('aria-label', video.paused ? 'Play the demo' : 'Pause'); };
    video.addEventListener('play', sync); video.addEventListener('pause', sync); sync();
    playBtn.addEventListener('click', () => { load(); if (video.paused) { full = true; if (cur < 0) mark(0); video.play().catch(() => {}); } else video.pause(); });
    if (bar) bar.addEventListener('click', (e) => { load(); const r = bar.getBoundingClientRect(), d = video.duration || 0; if (!d) return; full = true; video.currentTime = (e.clientX - r.left) / r.width * d; video.play().catch(() => {}); });
    steps.forEach((li, k) => li.addEventListener('click', () => goStep(k)));
    video.addEventListener('ended', () => { if (full) { full = false; mark(steps.length - 1); } });
    // the step closest to the middle of the screen drives the video (until "play" takes over)
    const sio = new IntersectionObserver((es) => es.forEach((e) => {
      if (!e.isIntersecting) return; const k = steps.indexOf(e.target);
      if (!full && k !== cur) goStep(k, inView);
    }), { rootMargin: '-45% 0px -45% 0px' });
    steps.forEach((li) => sio.observe(li));
    new IntersectionObserver(([e]) => { inView = e.isIntersecting; if (!inView && !video.paused) video.pause(); else if (inView && cur >= 0 && !reduce && video.paused && !full) video.play().catch(() => {}); }, { threshold: 0.25 }).observe(video);
  });

  // ---------- Hover previews (spatial page): play a short clip on hover, or while in view on touch screens ----------
  $$('.pv').forEach((pv) => {
    const v = $('video', pv); if (!v || reduce) return;
    const on = () => { if (!v.src && v.dataset.src) v.src = v.dataset.src; v.play().then(() => pv.classList.add('playing')).catch(() => {}); };
    const off = () => { v.pause(); pv.classList.remove('playing'); };
    if (finePointer) {
      const host = pv.closest('[data-pv-host]') || pv;
      host.addEventListener('pointerenter', on); host.addEventListener('pointerleave', off);
    } else if ('IntersectionObserver' in window) {
      new IntersectionObserver(([e]) => (e.isIntersecting ? on() : off()), { threshold: 0.6 }).observe(pv);
    }
  });

  // ---------- Videos: play only when visible ----------
  if ('IntersectionObserver' in window) {
    const vio = new IntersectionObserver((es) => es.forEach((e) => {
      const v = e.target; if (v.closest('.w-item')) return;
      if (e.isIntersecting && !reduce) v.play().catch(() => {}); else v.pause();
    }), { threshold: 0.25 });
    $$('video[data-auto]').forEach((v) => vio.observe(v));
  }
})();
