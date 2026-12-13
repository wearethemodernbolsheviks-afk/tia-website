/* Drift: the plates, one after another, each printed a different way by a shader, with a sentence from the archive.
   Self-running. Click a sentence to read it in place. Space pauses, arrows skip. */
(function () {
  var cv = document.getElementById('dft-cv'); if (!cv) return;
  var gl = cv.getContext('webgl', { antialias: false, preserveDrawingBuffer: false });
  var PLATES = window.DFT_PLATES || [], LINES = [], DUR = 11, FADE = 1.8;
  var cap = document.getElementById('dft-cap'), q = document.getElementById('dft-q'), src = document.getElementById('dft-src'), nfo = document.getElementById('dft-n');
  if (!gl) { document.documentElement.classList.add('dft-nogl'); return; }
  var VS = 'attribute vec2 p; varying vec2 v; void main(){ v = p * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }';
  var FS = [
    'precision highp float; varying vec2 v; uniform sampler2D A, B; uniform vec2 ra, rb, res; uniform float t, mix_, ma, mb, ka, kb;',
    'float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }',
    'float b2(vec2 a){ a = floor(a); return fract(dot(a, vec2(0.5, a.y * 0.75))); } float b8(vec2 a){ return b2(0.25 * a) * 0.0625 + b2(0.5 * a) * 0.25 + b2(a); }',
    'float lum(vec3 c){ return dot(c, vec3(0.3, 0.59, 0.11)); }',
    'vec2 cover(vec2 uv, vec2 r, float k){ float ar = res.x / res.y, ir = r.x / r.y; vec2 s = ar > ir ? vec2(1.0, ir / ar) : vec2(ar / ir, 1.0);',
    '  float z = 1.0 + 0.10 * k; vec2 d = vec2(sin(k * 1.7), cos(k * 1.3)) * 0.035 * k; return (uv - 0.5) * s / z + 0.5 + d; }',
    'vec3 RED = vec3(1.0, 0.15, 0.12), INK = vec3(0.03), PAPER = vec3(0.93, 0.9, 0.85);',
    // five ways to print a plate
    'vec3 look(sampler2D T, vec2 r, float k, float m){',
    '  vec2 uv = cover(v, r, k); vec2 px = v * res;',
    '  if (m < 0.5) { vec2 g = mat2(0.707, -0.707, 0.707, 0.707) * px / 7.0; vec2 c = fract(g) - 0.5; float L = lum(texture2D(T, uv).rgb);',   // halftone
    '    return mix(INK, RED, step(length(c), sqrt(L) * 0.62)); }',
    '  if (m < 1.5) { float L = lum(texture2D(T, uv).rgb); float y = px.y + 3.0 * sin(px.x / 37.0 + px.y / 210.0);',              // engraving
    '    float ink = step(L * 0.95, abs(fract(y / 6.0) - 0.5) * 2.0); return mix(INK, RED * (0.4 + 0.6 * L), 1.0 - ink); }',
    '  if (m < 2.5) { float L = lum(texture2D(T, uv).rgb); return mix(INK, mix(RED, PAPER, smoothstep(0.55, 0.95, L)), smoothstep(0.05, 0.6, L)); }',  // duotone
    '  if (m < 3.5) { float b = fract(b8(px / 2.0)); float L = lum(texture2D(T, uv).rgb);',  // ordered dither
    '    return mix(INK, RED, step(b, L * 1.15)); }',
    '  float row = floor(px.y / 3.0); float s = 0.5 + 0.5 * sin(row * 0.07 + t * 0.4); float cx = 0.48;',                          // slit-scan
    '  vec2 u2 = uv; if (v.x > cx) u2.x = mix(cover(vec2(cx, v.y), r, k).x, uv.x, 1.0 - s * 0.85); vec3 c = texture2D(T, u2).rgb;',
    '  return mix(c, vec3(lum(c)) * vec3(1.0, 0.35, 0.3) * 1.3, 0.55); }',
    'void main(){',
    '  float n = h(floor(v * res / 6.0)); float w = smoothstep(n - 0.08, n + 0.08, mix_ * 1.16 - 0.08 + (v.y - 0.5) * 0.15);',
    '  vec3 c = mix(look(A, ra, ka, ma), look(B, rb, kb, mb), w);',
    '  c += (h(v * res + t) - 0.5) * 0.06; float vg = smoothstep(1.25, 0.35, length(v - 0.5) * 1.6); c *= 0.55 + 0.45 * vg;',
    '  gl_FragColor = vec4(c, 1.0); }'].join('\n');
  function sh(type, s) { var o = gl.createShader(type); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; }
  var P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); gl.useProgram(P);
  var buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  var loc = gl.getAttribLocation(P, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  var U = {}; ['A', 'B', 'ra', 'rb', 'res', 't', 'mix_', 'ma', 'mb', 'ka', 'kb'].forEach(function (k) { U[k] = gl.getUniformLocation(P, k); });
  gl.uniform1i(U.A, 0); gl.uniform1i(U.B, 1); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  function tex(img) { var t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); return t; }
  var cache = {};
  function load(name) { if (cache[name]) return cache[name]; cache[name] = new Promise(function (ok) { var im = new Image(); im.onload = function () { ok({ t: tex(im), r: [im.width, im.height] }); }; im.onerror = function () { ok(null); }; im.src = '/assets/plates/' + name + '.webp'; }); return cache[name]; }
  // a fixed shuffle, different each visit
  var order = PLATES.slice().sort(function () { return Math.random() - 0.5; }), i = 0, cur = null, nxt = null, t0 = 0, paused = false, pauseAt = 0;
  var modes = [0, 1, 2, 3, 4], mi = Math.floor(Math.random() * 5);
  function scene(k) { return { name: order[k % order.length], mode: modes[(mi + k) % 5] }; }
  function say(k) { if (!LINES.length) return; var L = LINES[k % LINES.length]; cap.classList.remove('on');
    setTimeout(function () { q.textContent = L[0]; src.textContent = L[2] + ', ' + L[1]; cap.href = L[3]; nfo.textContent = 'Nº ' + String(k % order.length + 1).padStart(2, '0') + ' / ' + order.length; cap.classList.add('on'); }, 700); }
  function begin(k) { return Promise.all([load(scene(k).name), load(scene(k + 1).name)]).then(function (r) { cur = r[0] && { s: scene(k), d: r[0] }; nxt = r[1] && { s: scene(k + 1), d: r[1] }; }); }
  function size() { var d = Math.min(2, window.devicePixelRatio || 1) * 0.75; cv.width = Math.round(cv.clientWidth * d); cv.height = Math.round(cv.clientHeight * d); gl.viewport(0, 0, cv.width, cv.height); }
  window.addEventListener('resize', size); size();
  function draw(now) {
    requestAnimationFrame(draw); if (!cur || !nxt || document.hidden) return;
    if (paused) return;
    var e = (now - t0) / 1000;
    if (e > DUR) { i++; t0 = now; cur = nxt; nxt = null; say(i); load(scene(i + 1).name).then(function (d) { nxt = d && { s: scene(i + 1), d: d }; }); load(scene(i + 2).name); return; }
    var f = Math.max(0, (e - (DUR - FADE)) / FADE);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, cur.d.t); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, nxt.d.t);
    gl.uniform2f(U.ra, cur.d.r[0], cur.d.r[1]); gl.uniform2f(U.rb, nxt.d.r[0], nxt.d.r[1]); gl.uniform2f(U.res, cv.width, cv.height);
    gl.uniform1f(U.t, now / 1000); gl.uniform1f(U.mix_, f * f * (3 - 2 * f)); gl.uniform1f(U.ma, cur.s.mode); gl.uniform1f(U.mb, nxt.s.mode);
    gl.uniform1f(U.ka, Math.min(1.2, e / DUR + 0.0)); gl.uniform1f(U.kb, Math.max(0, e - (DUR - FADE)) / DUR);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
  fetch('/assets/drift.json').then(function (r) { return r.json(); }).then(function (d) { LINES = d.sort(function () { return Math.random() - 0.5; }); say(0); }).catch(function () {});
  begin(0).then(function () { document.documentElement.classList.add('dft-ready'); t0 = performance.now(); requestAnimationFrame(draw); });
  function skip(n) { i = Math.max(0, i + n - 1); begin(i).then(function () { t0 = performance.now(); say(i); }); }
  document.addEventListener('keydown', function (ev) {
    if (ev.target.closest && ev.target.closest('input,textarea')) return;
    if (ev.key === ' ') { ev.preventDefault(); paused = !paused; if (paused) pauseAt = performance.now(); else t0 += performance.now() - pauseAt; document.documentElement.classList.toggle('dft-paused', paused); }
    if (ev.key === 'ArrowRight') skip(1); if (ev.key === 'ArrowLeft') skip(-1);
  });
  var fs = document.getElementById('dft-fs'); if (fs) fs.addEventListener('click', function () { var el = document.getElementById('dft'); (document.fullscreenElement ? document.exitFullscreen() : (el.requestFullscreen ? el.requestFullscreen() : Promise.resolve())).catch(function () {}); });
})();
