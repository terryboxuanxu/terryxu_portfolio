// Background: a slow sheet of liquid metal, drawn by a small WebGL shader.
// - Kept dark and low in contrast so it never competes with the content; it calms further as you scroll.
// - Its clock is the wall clock, so the surface carries on unbroken from page to page.
// - The pointer presses a soft dent into it; arriving on a page sends one gentle wave down the sheet.
// - Rendered at reduced resolution (the surface is soft anyway), paused when the tab is hidden,
//   a single still frame with reduced motion, and a CSS gradient if WebGL is missing.
(function () {
  const host = document.querySelector('.bg');
  if (!host) return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const coarse = matchMedia('(pointer: coarse)').matches;
  const canvas = document.createElement('canvas');
  host.appendChild(canvas);
  const gl = canvas.getContext('webgl', { antialias: false, alpha: false, depth: false, stencil: false, premultipliedAlpha: false, powerPreference: 'low-power', preserveDrawingBuffer: false });
  if (!gl) { host.classList.add('no-gl', 'drawn'); return; }

  const hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT);
  const P = hp && hp.precision > 0 ? 'highp' : 'mediump';
  const VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  const FS = `precision ${P} float;
uniform vec2 R;uniform float T;uniform vec3 M;uniform float S;uniform float W;uniform float K;
float h21(vec2 p){p=fract(p*vec2(233.34,851.73));p+=dot(p,p+23.45);return fract(p.x*p.y);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*f*(f*(f*6.-15.)+10.);
 return mix(mix(h21(i),h21(i+vec2(1.,0.)),u.x),mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),u.x),u.y);}
float fbm(vec2 p){float v=0.,a=.5;mat2 m=mat2(1.6,1.2,-1.2,1.6);for(int i=0;i<4;i++){v+=a*n2(p);p=m*p;a*=.36;}return v;}
float hgt(vec2 p){
 vec2 q=vec2(fbm(p+vec2(0.,T*.020)),fbm(p+vec2(5.2,1.3)-T*.016));
 float h=fbm(p+1.35*q+vec2(1.7,9.2)+T*.012);
 vec2 d=(gl_FragCoord.xy/R.y-M.xy);float r=length(d);
 h-=M.z*.11*exp(-r*r*18.);
 float y=1.-gl_FragCoord.y/R.y;
 h+=W*.07*exp(-pow((y-(1.25-W*1.5))*5.,2.));
 return h;}
void main(){
 vec2 uv=gl_FragCoord.xy/R.y;vec2 p=uv*.92;
 float e=1.5/R.y,h=hgt(p);
 vec3 n=normalize(vec3((h-hgt(p+vec2(e,0.)))/e*.85,(h-hgt(p+vec2(0.,e)))/e*.85,1.));
 vec3 r=reflect(vec3(0.,0.,-1.),n);
 vec3 L1=normalize(vec3(.35,.55,.76)),L2=normalize(vec3(-.6,.1,.8));
 float sh=clamp((dot(n,L1)-.62)*2.6,0.,1.);
 float s1=pow(max(dot(r,L1),0.),48.),s2=pow(max(dot(r,L2),0.),14.);
 float fr=pow(1.-n.z,1.5);
 float env=.011+.11*sh*sh+.38*s1+.08*s2+.13*fr;
 vec2 s=gl_FragCoord.xy/R;
 float vig=smoothstep(1.25,.2,length((s-vec2(.62,.78))*vec2(1.,1.25)));
 float c=env*(.45+.55*vig)*K;
 vec3 col=mix(vec3(.031,.035,.039),vec3(.80,.86,.94),c);
 col+=(h21(gl_FragCoord.xy+fract(T))-.5)/255.;
 gl_FragColor=vec4(col,1.);}`;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
  let prog;
  try {
    const fs = document.documentElement.classList.contains('t-light') ? FS.replace('vec3(.031,.035,.039)', 'vec3(.078,.082,.094)') : FS;   // ?test=light
    prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
  } catch (e) { console.warn('bg', e); host.classList.add('no-gl', 'drawn'); canvas.remove(); return; }
  gl.useProgram(prog);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const U = {}; ['R', 'T', 'M', 'S', 'W', 'K'].forEach((k) => (U[k] = gl.getUniformLocation(prog, k)));

  // resolution: the surface is soft, so a fraction of the screen's pixels is plenty
  const SCALE = coarse ? 0.34 : 0.42;
  let w = 0, h = 0;
  function size() {
    const nw = Math.max(1, Math.round(innerWidth * SCALE)), nh = Math.max(1, Math.round(innerHeight * SCALE));
    if (nw === w && nh === h) return;
    w = nw; h = nh; canvas.width = w; canvas.height = h; gl.viewport(0, 0, w, h);
  }
  size();

  // state
  const t0 = Date.now() % 3600000;                       // wall clock: continuous across pages
  let mx = .9, my = .7, tx = mx, ty = my, amp = 0, tamp = 0;  // pointer dent (in surface units)
  let scroll = 0, sTarget = 0;
  const arrived = document.documentElement.classList.contains('vt-nav');
  let wave = arrived && !reduce ? 1 : 0;
  const start = performance.now();

  if (!coarse && !reduce) {
    addEventListener('pointermove', (e) => { tx = e.clientX / innerHeight; ty = 1 - e.clientY / innerHeight; tamp = 1; }, { passive: true });
    document.addEventListener('pointerleave', () => { tamp = 0; });
  }
  window.__bgParallax = (y) => { sTarget = y / Math.max(innerHeight, 1); };
  window.__bgWave = () => { if (!reduce) wave = 1; };
  addEventListener('pagereveal', (e) => { if (e.viewTransition && !reduce) wave = 1; });

  // The surface moves slowly, so 30 fps is plenty. While the page is scrolling it holds still (it is fixed,
  // so nothing looks wrong) and the GPU is left entirely to the scroll: no dropped frames, no doubled text.
  let raf = 0, lastF = 0, scrolling = false, st = 0;
  const minDt = 1000 / 30;
  const onScroll = () => { scrolling = true; clearTimeout(st); st = setTimeout(() => { scrolling = false; }, 220); };
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('wheel', onScroll, { passive: true });
  addEventListener('touchmove', onScroll, { passive: true });
  function frame(now) {
    raf = requestAnimationFrame(frame);
    if (scrolling) { lastF = now; return; }
    if (now - lastF < minDt) return;
    const dt = Math.min(64, now - (lastF || now)); lastF = now;
    const k = 1 - Math.pow(0.001, dt / 1000);               // frame-rate independent easing
    mx += (tx - mx) * k * 2.2; my += (ty - my) * k * 2.2; amp += (tamp - amp) * k * 1.4;
    scroll += (sTarget - scroll) * Math.min(1, k * 3);
    if (wave > 0) wave = Math.max(0, wave - dt / 1500);
    draw(now);
  }
  function draw(now) {
    const t = (t0 + (reduce ? 0 : now)) / 1000;
    const calm = 1 - 0.6 * Math.min(1, scroll / 1.0);        // quieter once you are reading
    gl.uniform2f(U.R, w, h); gl.uniform1f(U.T, t % 3600);
    gl.uniform3f(U.M, mx, my, amp);
    gl.uniform1f(U.S, scroll); gl.uniform1f(U.W, wave); gl.uniform1f(U.K, calm);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  function run() { if (!raf && !reduce && !document.hidden) { lastF = 0; raf = requestAnimationFrame(frame); } }
  function stop() { cancelAnimationFrame(raf); raf = 0; }
  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : run()));
  let rt;
  addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { size(); if (reduce || !raf) draw(performance.now()); }, 120); });
  draw(start);
  host.classList.add('drawn');
  run();
})();
