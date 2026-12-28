/* The galaxy: 30,000 paragraphs placed in 3D by meaning (latent semantic analysis + t-SNE, worked out ahead of time).
   Drag to turn, scroll or pinch to zoom, click a star to read it. Search by meaning runs here too, on this device. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var cv = $('gx-cv'); if (!cv) return;
  var g = cv.getContext('2d'), side = $('gx-side');
  // stop drawing while the canvas is off screen or the tab is hidden
  var onScr = true, parked = false;
  function awake() { return onScr && !document.hidden; }
  function wake() { if (parked && awake()) { parked = false; requestAnimationFrame(loop); } }
  if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { onScr = e[0].isIntersecting; wake(); }).observe(cv);
  document.addEventListener('visibilitychange', wake);
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var M = null, N = 0, X, Y, Z, T, P, C, col = [], hit = null, sel = -1, found = null;
  var rot = { a: 0.6, b: -0.35 }, zoom = 1, spin = true, W = 0, H = 0, dpr = 1, proj = null, mode = 'author';
  var PAL = ['#FF2A2A', '#F2C14E', '#34CFB0', '#4DA3FF', '#B48CFF', '#FF6B3D', '#FF4FA3', '#EDE6DC', '#8CC4FF', '#9CE37D', '#FF9F43', '#5FE0C4', '#E87BC4', '#C9824A', '#8A93B8', '#F7E36D', '#7FE3FF', '#FFB08A', '#B9E2A0', '#D0A0FF', '#A0C4FF', '#FF8080'];

  function fit() { var r = cv.parentNode.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px'; }
  addEventListener('resize', function () { fit(); draw(); }); fit();

  Promise.all([fetch('/assets/galaxy/meta.json').then(function (r) { return r.json(); }), fetch('/assets/galaxy/points.bin').then(function (r) { return r.arrayBuffer(); })]).then(function (res) {
    M = res[0]; var dv = new DataView(res[1]); N = M.n;
    X = new Float32Array(N); Y = new Float32Array(N); Z = new Float32Array(N); T = new Uint16Array(N); P = new Uint16Array(N); C = new Uint8Array(N);
    for (var i = 0; i < N; i++) { var o = i * 11; X[i] = dv.getInt16(o, true) / 32000; Y[i] = dv.getInt16(o + 2, true) / 32000; Z[i] = dv.getInt16(o + 4, true) / 32000; T[i] = dv.getUint16(o + 6, true); P[i] = dv.getUint16(o + 8, true); C[i] = dv.getUint8(o + 10); }
    colours();
    $('gx-load').hidden = true;
    var by = {}; M.texts.forEach(function (t) { by[t[1]] = (by[t[1]] || 0) + 1; });
    $('gx-count').textContent = N.toLocaleString() + ' paragraphs from ' + M.texts.length + ' texts';
    legend();
    requestAnimationFrame(loop);
  }).catch(function () { $('gx-load').textContent = 'The galaxy could not be loaded.'; });

  function colours() { col = []; for (var i = 0; i < N; i++) col.push(mode === 'author' ? M.texts[T[i]][3] : PAL[C[i] % PAL.length]); }
  function legend() {
    $('gx-legend').innerHTML = mode === 'topic' ? M.clusters.map(function (c, k) { return '<span style="--c:' + PAL[k % PAL.length] + '"><i></i>' + esc(c.split(' · ').slice(0, 3).join(', ')) + '</span>'; }).join('')
      : (function () { var by = {}, order = []; M.texts.forEach(function (t) { if (!by[t[3]]) { by[t[3]] = []; order.push(t[3]); } if (by[t[3]].indexOf(t[1]) < 0) by[t[3]].push(t[1]); });
          return order.map(function (c) { var a = by[c]; return '<span style="--c:' + c + '"><i></i>' + esc(a.slice(0, 3).join(', ') + (a.length > 3 ? ' and ' + (a.length - 3) + ' more' : '')) + '</span>'; }).join(''); })();
  }
  Array.prototype.forEach.call(document.querySelectorAll('[data-mode]'), function (b) {
    b.addEventListener('click', function () { mode = b.getAttribute('data-mode'); document.querySelectorAll('[data-mode]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }); colours(); legend(); draw(); });
  });

  // projection
  var sx = new Float32Array(0), sy = new Float32Array(0), sd = new Float32Array(0);
  function project() {
    if (sx.length !== N) { sx = new Float32Array(N); sy = new Float32Array(N); sd = new Float32Array(N); }
    var ca = Math.cos(rot.a), sa = Math.sin(rot.a), cb = Math.cos(rot.b), sb = Math.sin(rot.b), R = Math.min(W, H) * 0.42 * zoom;
    for (var i = 0; i < N; i++) {
      var x = X[i] * ca - Z[i] * sa, z = X[i] * sa + Z[i] * ca, y = Y[i] * cb - z * sb; z = Y[i] * sb + z * cb;
      var f = 2.6 / (2.6 + z); sx[i] = W / 2 + x * R * f; sy[i] = H / 2 + y * R * f; sd[i] = z;
    }
  }
  function draw() {
    if (!M) return;
    project();
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = '#030203'; g.fillRect(0, 0, W, H);
    var s = Math.max(1.8, 2.2 * Math.sqrt(zoom));
    g.globalCompositeOperation = 'lighter';
    for (var i = 0; i < N; i++) {
      var a = 0.45 + 0.5 * (1 - (sd[i] + 1) / 2);
      if (found && !found.has(i)) a *= 0.15;
      g.globalAlpha = a; g.fillStyle = col[i]; g.fillRect(sx[i] - s / 2, sy[i] - s / 2, s, s);
    }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    if (found) found.forEach(function (i) { g.fillStyle = '#FFFFFF'; g.beginPath(); g.arc(sx[i], sy[i], 3, 0, 7); g.fill(); });
    // topic names at the centre of each cluster
    var ca = Math.cos(rot.a), sa = Math.sin(rot.a), cb = Math.cos(rot.b), sb = Math.sin(rot.b), R = Math.min(W, H) * 0.42 * zoom;
    g.font = '11px Invariance Text, ui-monospace, monospace'; g.textAlign = 'center';
    M.cpos.forEach(function (p, k) {
      var x = p[0] * ca - p[2] * sa, z = p[0] * sa + p[2] * ca, y = p[1] * cb - z * sb; z = p[1] * sb + z * cb;
      var f = 2.6 / (2.6 + z), px = W / 2 + x * R * f, py = H / 2 + y * R * f;
      g.globalAlpha = 0.35 + 0.55 * (1 - (z + 1) / 2); g.fillStyle = '#FFFFFF';
      g.fillText(M.clusters[k].split(' · ').slice(0, 2).join(' · ').toUpperCase(), px, py);
    });
    g.globalAlpha = 1;
    [hit, sel].forEach(function (i, k) { if (i == null || i < 0) return; g.strokeStyle = k ? '#FFFFFF' : '#FFE9A8'; g.lineWidth = 2; g.beginPath(); g.arc(sx[i], sy[i], 7, 0, 7); g.stroke(); });
  }
  function loop() { if (!awake()) { parked = true; return; } if (spin && !drag) rot.a += 0.0012; draw(); requestAnimationFrame(loop); }

  // interaction
  var drag = null, pts = {};
  cv.addEventListener('pointerdown', function (e) { pts[e.pointerId] = [e.clientX, e.clientY]; cv.setPointerCapture(e.pointerId); drag = { x: e.clientX, y: e.clientY, a: rot.a, b: rot.b, moved: false }; spin = false; });
  cv.addEventListener('pointermove', function (e) {
    var ids = Object.keys(pts);
    if (pts[e.pointerId] && ids.length === 2) {
      var o = pts[ids[0]], q = pts[ids[1]], d0 = Math.hypot(o[0] - q[0], o[1] - q[1]); pts[e.pointerId] = [e.clientX, e.clientY]; o = pts[ids[0]]; q = pts[ids[1]];
      zoom = Math.max(0.5, Math.min(8, zoom * Math.hypot(o[0] - q[0], o[1] - q[1]) / (d0 || 1))); if (drag) drag.moved = true; return;
    }
    if (pts[e.pointerId]) pts[e.pointerId] = [e.clientX, e.clientY];
    if (drag) { var dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 4) drag.moved = true; rot.a = drag.a + dx * 0.006; rot.b = Math.max(-1.5, Math.min(1.5, drag.b + dy * 0.006)); return; }
    var r = cv.getBoundingClientRect(); hit = nearest(e.clientX - r.left, e.clientY - r.top, 9);
    cv.style.cursor = hit != null ? 'pointer' : 'grab';
    if (hit != null) tip(hit, e.clientX - r.left, e.clientY - r.top); else $('gx-tip').hidden = true;
  });
  function up(e) {
    delete pts[e.pointerId];
    if (drag && !drag.moved) { var r = cv.getBoundingClientRect(), i = nearest(e.clientX - r.left, e.clientY - r.top, 14); if (i != null) open(i); }
    drag = null;
  }
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', function (e) { delete pts[e.pointerId]; drag = null; });
  cv.addEventListener('wheel', function (e) { e.preventDefault(); zoom = Math.max(0.5, Math.min(8, zoom * Math.exp(-e.deltaY * 0.0015))); spin = false; }, { passive: false });
  cv.addEventListener('pointerleave', function () { hit = null; $('gx-tip').hidden = true; });
  function nearest(x, y, rad) {
    var best = null, bd = rad * rad;
    for (var i = 0; i < N; i++) { if (found && !found.has(i)) continue; var dx = sx[i] - x, dy = sy[i] - y, d = dx * dx + dy * dy; if (d < bd) { bd = d; best = i; } }
    return best;
  }
  function tip(i, x, y) { var t = M.texts[T[i]], el = $('gx-tip'); el.hidden = false; el.innerHTML = '<b>' + esc(t[1]) + '</b>' + esc(t[0]) + (t[4] ? ', ' + (t[4] < 0 ? -t[4] + ' BC' : t[4]) : ''); el.style.left = Math.min(W - 220, x + 14) + 'px'; el.style.top = (y + 14) + 'px'; }

  // reading a star: fetch the paragraph from its text
  var cache = {};
  function open(i) {
    sel = i; var t = M.texts[T[i]], pid = 'p' + P[i];
    side.innerHTML = '<p class="gx-k" style="color:' + t[3] + '">' + esc(t[1]) + '</p><h2>' + esc(t[0]) + '</h2><p class="gx-topic">Topic: ' + esc(M.clusters[C[i]].split(' · ').join(', ')) + '</p><blockquote>Loading…</blockquote>';
    (cache[t[2]] || (cache[t[2]] = fetch(t[2]).then(function (r) { return r.text(); }))).then(function (h) {
      var d = new DOMParser().parseFromString(h, 'text/html'), p = d.getElementById(pid);
      side.querySelector('blockquote').textContent = p ? p.textContent.trim() : '';
      side.insertAdjacentHTML('beforeend', '<p><a class="dk-btn alt" href="' + esc(t[2]) + '#' + pid + '">Read it in the text →</a></p>' + near(i));
    });
  }
  function near(i) { // the closest stars in 3D: what sits next to this passage
    var d = []; for (var k = 0; k < N; k++) if (k !== i) d.push([(X[k] - X[i]) ** 2 + (Y[k] - Y[i]) ** 2 + (Z[k] - Z[i]) ** 2, k]);
    d.sort(function (a, b) { return a[0] - b[0]; });
    var seen = {}, out = [];
    for (var q = 0; q < d.length && out.length < 5; q++) { var k2 = d[q][1], key = T[k2]; if (key === T[i] || seen[key]) continue; seen[key] = 1; out.push(k2); }
    return '<h3>Nearby, from other texts</h3><ul class="gx-near">' + out.map(function (k3) { var t = M.texts[T[k3]]; return '<li><button type="button" data-i="' + k3 + '"><b style="color:' + t[3] + '">' + esc(t[1]) + '</b> ' + esc(t[0]) + '</button></li>'; }).join('') + '</ul>';
  }
  side.addEventListener('click', function (e) { var b = e.target.closest('[data-i]'); if (b) open(+b.getAttribute('data-i')); });

  // search by meaning: the query goes through the same TF-IDF and SVD as the paragraphs, then cosine similarity
  var S = null;
  function loadSearch() {
    if (S) return S;
    return S = Promise.all([fetch('/assets/galaxy/proj.bin').then(function (r) { return r.arrayBuffer(); }), fetch('/assets/galaxy/vecs.bin').then(function (r) { return r.arrayBuffer(); })]).then(function (b) {
      var idx = {}; M.vocab.forEach(function (w, k) { idx[w] = k; });
      return { proj: new Int8Array(b[0]), vecs: new Int8Array(b[1]), idx: idx };
    });
  }
  $('gx-f').addEventListener('submit', function (e) {
    e.preventDefault();
    var q = $('gx-q').value.toLowerCase().trim(); if (!q) { found = null; $('gx-res').innerHTML = ''; return; }
    $('gx-res').textContent = 'Searching…';
    loadSearch().then(function (s) {
      var D = M.dims, v = new Float32Array(D), toks = q.match(/[a-z][a-z\-]{2,}/g) || [], tf = {}, used = 0;
      toks.forEach(function (w) { if (s.idx[w] != null) tf[w] = (tf[w] || 0) + 1; });
      var norm = 0; Object.keys(tf).forEach(function (w) { var wt = (1 + Math.log(tf[w])) * M.idf[s.idx[w]]; norm += wt * wt; tf[w] = wt; });
      norm = Math.sqrt(norm) || 1;
      Object.keys(tf).forEach(function (w) { used++; var k = s.idx[w], wt = tf[w] / norm; for (var d = 0; d < D; d++) v[d] += wt * s.proj[k * D + d]; });
      if (!used) { $('gx-res').textContent = 'None of those words are in the archive\'s vocabulary.'; found = null; return; }
      var vn = 0; for (var d2 = 0; d2 < D; d2++) vn += v[d2] * v[d2]; vn = Math.sqrt(vn) || 1;
      var sc = [];
      for (var i = 0; i < N; i++) { var dot = 0, o = i * D; for (var d3 = 0; d3 < D; d3++) dot += v[d3] * s.vecs[o + d3]; sc.push([dot / vn / 127, i]); }
      sc.sort(function (a, b) { return b[0] - a[0]; });
      var top = sc.slice(0, 60); found = new Set(top.map(function (x) { return x[1]; }));
      var seen = {}, list = top.filter(function (x) { var k = T[x[1]]; if (seen[k] >= 2) return false; seen[k] = (seen[k] || 0) + 1; return true; }).slice(0, 10);
      $('gx-res').innerHTML = '<p class="gx-n">The 60 closest passages are lit. The best:</p><ul class="gx-near">' + list.map(function (x) { var t = M.texts[T[x[1]]]; return '<li><button type="button" data-i="' + x[1] + '"><b style="color:' + t[3] + '">' + esc(t[1]) + '</b> ' + esc(t[0]) + '</button></li>'; }).join('') + '</ul><button type="button" class="gx-clear">Clear</button>';
      open(list[0][1]);
    });
  });
  $('gx-res').addEventListener('click', function (e) { var b = e.target.closest('[data-i]'); if (b) open(+b.getAttribute('data-i')); if (e.target.closest('.gx-clear')) { found = null; $('gx-res').innerHTML = ''; $('gx-q').value = ''; } });
  Array.prototype.forEach.call(document.querySelectorAll('[data-q]'), function (b) { b.addEventListener('click', function () { $('gx-q').value = b.getAttribute('data-q'); $('gx-f').requestSubmit(); }); });
})();
