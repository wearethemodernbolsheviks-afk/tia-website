/* Plates: the site's photographs and paintings, shown as numbered plates through one WebGL grade.
   Everything is turned to ink on black, and only what was red stays red; then a slow drift (a little mouse parallax),
   a faint barrel and chromatic aberration at the edges, a scanning line, fine grain and a vignette.
   A plate with several images crossfades between them. Images load only when the plate comes near the screen.
   Without WebGL2 the plain image shows, greyed; people who ask for less motion get one still frame. */
(function () {
  'use strict';
  var STILL = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var VS = '#version 300 es\nin vec2 p; out vec2 uv; void main(){ uv = p * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }';
  var FS = '#version 300 es\nprecision highp float; in vec2 uv; out vec4 o;\n' +
    'uniform sampler2D A, B; uniform vec2 res, ra, rb, fa, fb; uniform float t, mixv, seed, fit, beat; uniform vec2 m;\n' +
    'float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + t * 7.0) * 43758.5453); }\n' +
    'vec2 cover(vec2 q, vec2 ir, vec2 f){ float s = fit > 0.5 ? min(res.x / ir.x, res.y / ir.y) : max(res.x / ir.x, res.y / ir.y); vec2 sz = ir * s / res; vec2 hw = 0.5 / sz; return (q - 0.5) / sz + (fit > 0.5 ? vec2(0.5) : clamp(f, hw, 1.0 - hw)); }\n' +
    'vec3 grade(vec3 c){ float l = dot(c, vec3(0.299, 0.587, 0.114)); float r = clamp((c.r - max(c.g, c.b)) * 2.4 - 0.08, 0.0, 1.0);\n' +
    '  vec3 ink = vec3(0.945, 0.933, 0.918) * pow(l, 1.12) * 1.06; vec3 red = vec3(1.0, 0.165, 0.165) * (0.25 + l * 1.5); return mix(ink, red, r); }\n' +
    'vec3 samp(sampler2D T, vec2 ir, vec2 f, vec2 q, float k){ vec2 c = q - 0.5; float d = dot(c, c);\n' +
    '  vec2 z = 0.5 + c * (1.0 - 0.06 * d) / k; z = cover(z, ir, f); vec2 off = c * 0.004 * (1.0 + beat * 2.5);\n' +
    '  if (any(lessThan(z, vec2(0.0))) || any(greaterThan(z, vec2(1.0)))) return vec3(0.0);\n' +
    '  return grade(vec3(texture(T, z + off).r, texture(T, z).g, texture(T, z - off).b)); }\n' +
    'void main(){ float k = 1.08 + 0.035 * sin(t * 0.045 + seed);\n' +
    '  vec2 pan = vec2(sin(t * 0.031 + seed), cos(t * 0.027 + seed * 2.0)) * 0.018 + m * 0.012;\n' +
    '  vec2 q = vec2(uv.x, 1.0 - uv.y) + pan;\n' +
    '  vec3 col = mix(samp(A, ra, fa, q, k), samp(B, rb, fb, q, k), mixv);\n' +
    '  float sy = fract(t * 0.06 + seed); float band = exp(-pow((1.0 - uv.y - sy) * 90.0, 2.0)); col += vec3(0.9, 0.92, 0.95) * band * 0.06;\n' +
    '  col *= 0.94 + 0.06 * sin(uv.y * res.y * 1.6);\n' +
    '  vec2 c = uv - 0.5; col *= (1.0 - dot(c, c) * 0.9) * (1.0 + beat * 0.3);\n' +
    '  col += (h(uv * res) - 0.5) * 0.06;\n' +
    '  o = vec4(clamp(col, 0.0, 1.0), 1.0); }';

  function tc(s) { var f = Math.floor(s * 24) % 24, ss = Math.floor(s) % 60, mm = Math.floor(s / 60) % 60, hh = Math.floor(s / 3600); return [hh, mm, ss, f].map(function (n) { return String(n).padStart(2, '0'); }).join(':'); }

  function plate(fig) {
    var srcs = (fig.getAttribute('data-seq') || fig.getAttribute('data-src')).split('|'), caps = (fig.getAttribute('data-caps') || '').split('|'), nos = (fig.getAttribute('data-nos') || '').split('|'), fys = (fig.getAttribute('data-fy') || '').split('|').map(function (v) { return parseFloat(v) || 0.5; });
    var cv = fig.querySelector('canvas'), fb = fig.querySelector('.s-pl-fb'), capEl = fig.querySelector('[data-cap]'), tcEl = fig.querySelector('[data-tc]'), noEl = fig.querySelector('[data-no]');
    var gl = null; try { gl = cv.getContext('webgl2', { antialias: false, alpha: false }); } catch (e) {}
    if (!gl) { fig.classList.add('s-pl-nogl'); return; }
    function sh(t, s) { var x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; }
    var pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.bindAttribLocation(pr, 0, 'p'); gl.linkProgram(pr); gl.useProgram(pr);
    var U = function (n) { return gl.getUniformLocation(pr, n); };
    var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    var tex = [], sizes = [], ready = 0, seed = Math.random() * 10, cur = 0, nxt = 0, fade = 1, hold = 0, mx = 0, my = 0, tmx = 0, tmy = 0;
    function mk() { var t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; }
    function load(i, s, done) {
      if (!tex[i]) { tex[i] = mk(); sizes[i] = [1, 1]; }
      var im = new Image(); im.decoding = 'async'; im.onload = function () { gl.bindTexture(gl.TEXTURE_2D, tex[i]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); sizes[i] = [im.naturalWidth, im.naturalHeight]; ready++; if (i === 0) fig.classList.add('s-pl-on'); if (done) done(); }; im.src = s;
    }
    srcs.forEach(function (s, i) { load(i, s); });
    // a viewer plate (the plates page) is told what to show: the new picture fades in over the old one in the grade
    var manual = false;
    fig.__show = function (src, cap, no, fy) {
      manual = true; var slot = cur === 0 ? 1 : 0;
      load(slot, src, function () {
        fys[slot] = fy || 0.5; nxt = slot; fade = STILL ? 1 : 0;
        if (capEl) capEl.textContent = cap; if (noEl) noEl.textContent = no;
        var fb = fig.querySelector('.s-pl-fb'); if (fb) fb.src = src;
        if (STILL || !run) { run = true; last = 0; requestAnimationFrame(frame); }
      });
    };
    var W = 0, H = 0, run = true, t0 = null, last = 0;
    function size() { var r = cv.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); W = Math.max(2, r.width * d | 0); H = Math.max(2, r.height * d | 0); cv.width = W; cv.height = H; }
    fig.addEventListener('pointermove', function (e) { var r = fig.getBoundingClientRect(); tmx = (e.clientX - r.left) / r.width - 0.5; tmy = (e.clientY - r.top) / r.height - 0.5; });
    fig.addEventListener('pointerleave', function () { tmx = tmy = 0; });
    function frame(now) {
      if (!run) return; if (t0 === null) t0 = now;
      var t = STILL ? 12 : (now - t0) / 1000, dt = Math.min(0.05, (now - (last || now)) / 1000); last = now;
      if (manual) { if (cur !== nxt) { fade = Math.min(1, fade + dt / 0.9); if (fade >= 1) { cur = nxt; fade = 0; } } }
      else if (srcs.length > 1 && !STILL) { if (fade < 1) fade = Math.min(1, fade + dt / 1.6); else { hold += dt; if (hold > 6 && ready >= 2) { hold = 0; cur = nxt; nxt = (nxt + 1) % srcs.length; fade = 0; if (capEl && caps[nxt]) capEl.textContent = caps[nxt]; if (noEl && nos[nxt]) noEl.textContent = nos[nxt]; } } }
      mx += (tmx - mx) * 0.05; my += (tmy - my) * 0.05;
      gl.viewport(0, 0, W, H);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex[cur]); gl.uniform1i(U('A'), 0);
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tex[nxt]); gl.uniform1i(U('B'), 1);
      gl.uniform2f(U('res'), W, H); gl.uniform2f(U('ra'), sizes[cur][0], sizes[cur][1]); gl.uniform2f(U('rb'), sizes[nxt][0], sizes[nxt][1]); gl.uniform2f(U('fa'), 0.5, fys[cur] || 0.5); gl.uniform2f(U('fb'), 0.5, fys[nxt] || 0.5);
      gl.uniform1f(U('t'), t); gl.uniform1f(U('mixv'), cur !== nxt ? fade : 0); gl.uniform1f(U('seed'), seed); gl.uniform1f(U('beat'), window.TIABeat || 0); gl.uniform1f(U('fit'), fig.getAttribute('data-fit') === 'contain' ? 1 : 0); gl.uniform2f(U('m'), mx, my);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      if (tcEl) tcEl.textContent = tc(t);
      if (!STILL) requestAnimationFrame(frame);
      else setTimeout(function () { if (ready) { requestAnimationFrame(frame); } }, 300);
    }
    size(); addEventListener('resize', size);
    new IntersectionObserver(function (es) { var v = es[0].isIntersecting; if (v && !run) { run = true; last = 0; requestAnimationFrame(frame); } else if (!v) run = false; }).observe(fig);
    document.addEventListener('visibilitychange', function () { if (document.hidden) run = false; else if (!run && !STILL) { run = true; last = 0; requestAnimationFrame(frame); } });
    requestAnimationFrame(frame);
  }
  // the plates page: the contact sheet drives the viewer
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-show]'); if (!b) return;
    var v = document.querySelector('.s-pl-view'); if (!v) return;
    document.querySelectorAll('[data-show]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    var cap = b.getAttribute('data-cap'), no = b.getAttribute('data-no'), src = b.getAttribute('data-show'), fy = parseFloat(b.getAttribute('data-fy'));
    if (v.__show) v.__show(src, cap, no, fy);
    else { var fb = v.querySelector('.s-pl-fb'); if (fb) { fb.src = src; fb.style.objectPosition = '50% ' + Math.round(fy * 100) + '%'; } var c = v.querySelector('[data-cap]'); if (c) c.textContent = cap; var n = v.querySelector('[data-no]'); if (n) n.textContent = no; }
    if (v.getBoundingClientRect().top < 0) v.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  });
  // start each plate when it first comes near the screen, so pictures far down the page cost nothing until then
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); plate(e.target); } }); }, { rootMargin: '300px' }) : null;
  // a hidden plate (the classic look) never intersects, so it never starts; switching to Palantir brings it in
  Array.prototype.forEach.call(document.querySelectorAll('[data-plate]'), function (f) { if (io) io.observe(f); else plate(f); });
})();
