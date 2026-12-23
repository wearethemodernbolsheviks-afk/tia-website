/* Masses: every page of the site is a shape made of the same 30,000 paragraphs.
   Each dot is one paragraph of the archive. The dots never leave: they pour from one arrangement into the next,
   on the home page, down its chapters, and from page to page. Data: assets/mass.json and assets/galaxy/points.bin. */
(function () {
  'use strict';
  var root = document.documentElement; if (!root.hasAttribute('data-mass')) return;
  var V = (document.currentScript && document.currentScript.src.split('?v=')[1]) || '1';
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches, small = matchMedia('(max-width: 760px)').matches;
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function num(n) { return n.toLocaleString('en-GB'); }
  function yr(y) { return y < 0 ? -y + ' BC' : String(y); }

  /* ---------------------------------------------------------------- the data */
  var D = null, N = 0, X, Y, Z, T, P, C, U, W, Q, last, TAU = Math.PI * 2;
  function load() {
    return Promise.all([fetch('/assets/mass.json?v=' + V).then(function (r) { return r.json(); }), fetch('/assets/galaxy/points.bin').then(function (r) { return r.arrayBuffer(); })]).then(function (res) {
      D = res[0]; var dv = new DataView(res[1]), all = D.n, step = small ? 2 : 1; N = Math.floor(all / step);
      X = new Float32Array(N); Y = new Float32Array(N); Z = new Float32Array(N); T = new Uint16Array(N); P = new Uint16Array(N); C = new Uint8Array(N); U = new Float32Array(N); W = new Float32Array(N); Q = new Float32Array(N);
      last = new Uint16Array(D.texts.length); var s = 1848;
      function rnd() { s = (s + 0x6D2B79F5) | 0; var t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
      for (var i = 0; i < N; i++) { var o = i * step * 11; X[i] = dv.getInt16(o, true) / 32000; Y[i] = -dv.getInt16(o + 2, true) / 32000; Z[i] = dv.getInt16(o + 4, true) / 32000; T[i] = dv.getUint16(o + 6, true); P[i] = dv.getUint16(o + 8, true); C[i] = dv.getUint8(o + 10); U[i] = rnd(); W[i] = rnd(); Q[i] = rnd(); if (P[i] > last[T[i]]) last[T[i]] = P[i]; }
      D.byYear = Array.from({ length: N }, function (_, i) { return i; }).sort(function (a, b) { return D.texts[T[a]][3] - D.texts[T[b]][3] || T[a] - T[b] || P[a] - P[b]; });
      return D;
    });
  }

  /* ---------------------------------------------------------------- grouping and colour */
  var ERAS = [['Before 1600', -9999, 1600], ['1600 to 1799', 1600, 1800], ['1800 to 1847', 1800, 1848], ['1848 to 1870', 1848, 1871], ['1871 to 1899', 1871, 1900], ['1900 to 1916', 1900, 1917], ['1917 to 1929', 1917, 1930], ['After 1930', 1930, 9999]];
  var KEYS = {
    writer: { n: 'Writer', of: function (i) { return D.texts[T[i]][1]; }, name: function (k) { return D.authors[k][0]; } },
    tradition: { n: 'Tradition', of: function (i) { return D.authors[D.texts[T[i]][1]][2]; }, name: function (k) { return D.trads[k]; } },
    subject: { n: 'Subject', of: function (i) { return C[i]; }, name: function (k) { return D.topics[k]; } },
    period: { n: 'Period', of: function (i) { var y = D.texts[T[i]][3]; for (var k = 0; k < ERAS.length; k++) if (y >= ERAS[k][1] && y < ERAS[k][2]) return k; return 7; }, name: function (k) { return ERAS[k][0]; } },
    text: { n: 'Text', of: function (i) { return T[i]; }, name: function (k) { return D.texts[k][0]; } }
  };
  var groups = {};
  /* {of: point -> rank, list: [{id, name, n}]} with the biggest group first */
  function by(key) {
    if (groups[key]) return groups[key];
    var K = KEYS[key], n = {}, i, raw = new Uint16Array(N); for (i = 0; i < N; i++) { raw[i] = K.of(i); n[raw[i]] = (n[raw[i]] || 0) + 1; }
    var ids = Object.keys(n).map(Number).sort(function (a, b) { return key === 'period' ? a - b : n[b] - n[a]; }), rank = {}; ids.forEach(function (d, r) { rank[d] = r; });
    var of = new Uint16Array(N); for (i = 0; i < N; i++) of[i] = rank[raw[i]];
    return (groups[key] = { of: of, list: ids.map(function (d) { return { id: d, name: K.name(d), n: n[d] }; }) });
  }
  var PAL = [[142, 82, 255], [206, 180, 255], [86, 40, 246], [228, 36, 214], [236, 232, 246], [122, 116, 148], [172, 120, 255], [112, 255, 186], [120, 52, 200], [255, 140, 244], [176, 172, 196], [70, 70, 214]];
  function shade(k) { return PAL[k % PAL.length]; }
  function css(k) { var c = shade(k); return 'rgb(' + c.join(',') + ')'; }
  function colours(key, hot) {
    var g = by(key), c = new Float32Array(N * 3);
    for (var i = 0; i < N; i++) { var p = shade(g.of[i]), j = 0.6 + 0.5 * Q[i], w = Q[i] > 0.9 ? 0.6 : 0, m = hot && !hot(i) ? 0.13 : 1; for (var q = 0; q < 3; q++) c[i * 3 + q] = Math.min(1, (p[q] / 255 * (1 - w) + w) * j) * m; }
    return c;
  }

  /* ---------------------------------------------------------------- the forms. Space runs from -1 to 1 down the box and -ar to ar across it */
  function mk() { return { p: new Float32Array(N * 3), labels: [], lines: [], d3: false }; }
  function put(f, i, x, y, z) { f.p[i * 3] = x; f.p[i * 3 + 1] = y; f.p[i * 3 + 2] = z || 0; }
  function fold(g, max) { return g.list.length <= max ? g.list : g.list.slice(0, max - 1).concat([{ id: -1, name: (g.list.length - max + 1) + ' more', n: g.list.slice(max - 1).reduce(function (a, x) { return a + x.n; }, 0) }]); }
  function squarify(items, x, y, w, h) {
    var out = [], sum = items.reduce(function (a, b) { return a + b.v; }, 0), k = w * h / sum, i = 0; items = items.map(function (o) { return { o: o, a: o.v * k }; });
    while (i < items.length) {
      var side = Math.min(w, h), row = [], s = 0, worst = 1e9;
      while (i < items.length) { var a = items[i].a, ns = s + a, mx = Math.max(row.length ? row[0].a : a, a), mn = a, nw = Math.max(side * side * mx / (ns * ns), ns * ns / (side * side * mn)); if (nw > worst) break; row.push(items[i++]); s = ns; worst = nw; }
      var t = s / side, q = 0; row.forEach(function (r) { var l = r.a / t; out.push(w >= h ? { o: r.o, x: x, y: y + q, w: t, h: l } : { o: r.o, x: x + q, y: y, w: l, h: t }); q += l; });
      if (w >= h) { x += t; w -= t; } else { y += t; h -= t; }
    }
    return out;
  }
  function sampled(draw, size, depth) { // points spread over whatever is drawn, by its brightness
    var c = document.createElement('canvas'); c.width = c.height = size; var g = c.getContext('2d', { willReadFrequently: true }); g.fillStyle = g.strokeStyle = '#fff'; draw(g, size);
    var d = g.getImageData(0, 0, size, size).data, cum = new Float32Array(size * size), s = 0, i; for (i = 0; i < cum.length; i++) { s += d[i * 4 + 3] / 255 * Math.pow(Math.max(d[i * 4], d[i * 4 + 1], d[i * 4 + 2]) / 255, 1.4); cum[i] = s; }
    var f = mk(); f.d3 = true; f.sway = true;
    for (i = 0; i < N; i++) { var r = (i + U[i]) / N * s, lo = 0, hi = cum.length - 1; while (lo < hi) { var m = (lo + hi) >> 1; if (cum[m] < r) lo = m + 1; else hi = m; } var j = (i * 7919) % N; put(f, j, ((lo % size) + U[j]) / size * 2 - 1, 1 - (Math.floor(lo / size) + W[j]) / size * 2, (U[(j * 31) % N] - 0.5) * depth); }
    return f;
  }
  var IMG = {};
  function picture(src) { return IMG[src] || (IMG[src] = new Promise(function (ok, no) { var im = new Image(); im.onload = function () { ok(im); }; im.onerror = no; im.src = src; })); }
  var yearTicks = function (f, place) { // where the calendar falls when paragraphs are laid out in order of writing
    var seen = {}; [-380, 1677, 1776, 1848, 1867, 1880, 1894, 1905, 1917, 1925, 1939].forEach(function (y) { for (var q = 0; q < N; q++) if (D.texts[T[D.byYear[q]]][3] >= y) { var u = q / N; for (var s in seen) if (Math.abs(seen[s] - u) < 0.05) return; seen[y] = u; place(u, yr(y)); return; } });
  };
  var FORMS = {
    galaxy: { n: 'Galaxy', q: 'What is it all about?', k: 'subject', a: function (g) { return g.list.length + ' subjects, found by comparing the words. Paragraphs about the same thing sit together, whoever wrote them.'; }, f: function () {
      var f = mk(); f.d3 = true; for (var i = 0; i < N; i++) put(f, i, X[i] * 1.08, Y[i] * 1.08, Z[i] * 1.08); D.cpos.forEach(function (c, k) { f.labels.push({ x: c[0] * 1.08, y: -c[1] * 1.08, z: c[2] * 1.08, t: D.topics[k], w: 0.6 }); }); return f; } },
    clusters: { n: 'Clusters', q: 'Who takes up the most room?', a: function (g) { return g.list[0].name + ', with ' + num(g.list[0].n) + ' of the ' + num(N) + ' paragraphs. ' + g.list.length + ' groups in all.'; }, f: function (key, ar) {
      var g = by(key), L = fold(g, 64), f = mk(), pad = 0.012, k = Math.sqrt(1.9 * ar / (Math.PI * N)), B = [];
      L.forEach(function (o, n) { var r = Math.max(0.016, k * Math.sqrt(o.n)), x = 0, y = 0; if (n) for (var a = n * 2.4, q = 0; ; q += 0.0035, a += 0.11) { x = Math.cos(a) * q * ar * 0.92; y = Math.sin(a) * q * 0.92; var ok = true; for (var b = 0; b < B.length && ok; b++) { var dx = B[b].x - x, dy = B[b].y - y, dd = B[b].r + r + pad + (n < 14 ? 0.03 : 0); if (dx * dx + dy * dy < dd * dd) ok = false; } if (ok || q > 3) break; } B.push({ x: x, y: y, r: r }); });
      var mx = 0; B.forEach(function (b) { mx = Math.max(mx, (Math.abs(b.x) + b.r) / ar, Math.abs(b.y) + b.r); }); mx = 0.97 / mx;
      for (var i = 0; i < N; i++) { var b = B[Math.min(g.of[i], L.length - 1)], r = b.r * Math.sqrt(U[i]) * mx, an = W[i] * TAU; put(f, i, b.x * mx + Math.cos(an) * r, b.y * mx + Math.sin(an) * r); }
      L.forEach(function (o, n) { f.labels.push({ x: B[n].x * mx, y: (B[n].y - B[n].r) * mx, t: o.name, w: n < 8 ? 1 : 0.35, dy: 10, n: o.n }); }); return f; } },
    spheres: { n: 'Spheres', q: 'How do they stand to each other?', a: function (g) { return g.list[0].name + ' in the middle, the other ' + (g.list.length - 1) + ' around it. Drag to turn it.'; }, f: function (key, ar) {
      var g = by(key), L = fold(g, 40), f = mk(), k = 0.52 / Math.cbrt(L[0].n), B = []; f.d3 = true;
      L.forEach(function (o, n) { var r = Math.max(0.03, k * Math.cbrt(o.n)), v = [0, 0, 0]; if (n) for (var t = 0; ; t++) { var h = 1 - 2 * ((n * 0.618 + t * 0.137) % 1), a = n * 2.39996 + t * 0.7, q = B[0].r + r + 0.05 + Math.floor(t / 26) * 0.05, s = Math.sqrt(1 - h * h); v = [Math.cos(a) * s * q, h * q, Math.sin(a) * s * q]; if (t > 900 || B.every(function (b) { return Math.hypot(b.v[0] - v[0], b.v[1] - v[1], b.v[2] - v[2]) > b.r + r + 0.02; })) break; } B.push({ v: v, r: r }); });
      for (var i = 0; i < N; i++) { var b = B[Math.min(g.of[i], L.length - 1)], h = 1 - 2 * W[i], a = U[i] * TAU, s = Math.sqrt(1 - h * h), r = b.r * (0.86 + 0.14 * U[(i * 17) % N]); put(f, i, b.v[0] + Math.cos(a) * s * r, b.v[1] + h * r, b.v[2] + Math.sin(a) * s * r); }
      var far = 0; B.forEach(function (b) { far = Math.max(far, Math.hypot(b.v[0], b.v[1], b.v[2]) + b.r); }); far = 1.02 * Math.min(1, ar * 1.05) / far; for (i = 0; i < N * 3; i++) f.p[i] *= far; B.forEach(function (b) { b.r *= far; b.v = b.v.map(function (x) { return x * far; }); });
      L.forEach(function (o, n) { f.labels.push({ x: B[n].v[0], y: B[n].v[1] - B[n].r, z: B[n].v[2], t: o.name, w: n < 9 ? 1 : 0.4, dy: 9, n: o.n }); }); return f; } },
    wheel: { n: 'Wheel', q: 'Who was writing when?', a: function (g) { return 'Time runs clockwise from ' + yr(D.texts[T[D.byYear[0]]][3]) + ' to ' + yr(D.texts[T[D.byYear[N - 1]]][3]) + '. Each ring is one group; ' + g.list[0].name + ' is the innermost.'; }, f: function (key) {
      var g = by(key), L = fold(g, 9), f = mk(), rk = new Float32Array(N), r0 = 0.3, tot = 0, R = []; D.byYear.forEach(function (i, q) { rk[i] = q / N; }); L.forEach(function (o) { tot += Math.sqrt(o.n); });
      L.forEach(function (o) { var w = 0.56 * Math.sqrt(o.n) / tot; R.push([r0, w * 0.86]); r0 += w; });
      for (var i = 0; i < N; i++) { var b = R[Math.min(g.of[i], L.length - 1)], a = Math.PI / 2 - (0.02 + rk[i] * 0.96) * TAU, r = b[0] + b[1] * U[i]; put(f, i, Math.cos(a) * r, Math.sin(a) * r); }
      f.lines.push({ c: [0, 0, 0.885] }); f.lines.push({ c: [0, 0, 0.285] }); yearTicks(f, function (u, t) { var a = Math.PI / 2 - (0.02 + u * 0.96) * TAU; f.lines.push([Math.cos(a) * 0.885, Math.sin(a) * 0.885, Math.cos(a) * 0.92, Math.sin(a) * 0.92]); f.labels.push({ x: Math.cos(a) * 0.965, y: Math.sin(a) * 0.965, t: t, w: 0.7, bare: 1 }); }); return f; } },
    bands: { n: 'Bands', q: 'How does each one run through time?', a: function (g) { return Math.min(14, g.list.length) + ' bands, oldest on the left. Gaps are years when nobody in the group was writing, or nothing we have.'; }, f: function (key, ar) {
      var g = by(key), L = fold(g, 14), f = mk(), rk = new Float32Array(N), y = 0.93, tot = 0, R = [], lx = -ar + Math.min(0.46, ar * 0.5); D.byYear.forEach(function (i, q) { rk[i] = q / N; }); L.forEach(function (o) { tot += Math.pow(o.n, 0.55); });
      L.forEach(function (o, n) { var h = 1.78 * Math.pow(o.n, 0.55) / tot; R.push([y, h * 0.7]); f.labels.push({ x: lx - 0.03, y: y - h * 0.35, t: o.name, w: 0.8, bare: 1, al: 'right' }); y -= h; });
      for (var i = 0; i < N; i++) { var b = R[Math.min(g.of[i], L.length - 1)]; put(f, i, lx + rk[i] * (ar - lx) * 0.98, b[0] - b[1] * U[i]); }
      f.lines.push([lx, -0.88, ar, -0.88]); yearTicks(f, function (u, t) { f.labels.push({ x: lx + u * (ar - lx) * 0.98, y: -0.94, t: t, w: 0.7, bare: 1 }); }); return f; } },
    columns: { n: 'Columns', q: 'When was most of it written?', a: function () { var b = decades(), m = b.slice().sort(function (p, q) { return q.n - p.n; })[0]; return 'The tallest column is ' + m.t.replace('Before', 'before') + ', with ' + num(m.n) + ' paragraphs. The line adds them all up.'; }, f: function (key, ar) {
      var g = by(key), B = decades(), f = mk(), mx = Math.max.apply(null, B.map(function (b) { return b.n; })), w = 1.92 * ar / B.length, off = {}, cum = 0, line = [];
      B.forEach(function (b, n) { var c = {}; b.ii.forEach(function (i) { c[g.of[i]] = (c[g.of[i]] || 0) + 1; }); var s = 0; Object.keys(c).map(Number).sort(function (p, q) { return p - q; }).forEach(function (k) { off[n + '/' + k] = [s, c[k]]; s += c[k]; });
        var x0 = -0.96 * ar + n * w; b.ii.forEach(function (i) { var o = off[n + '/' + g.of[i]]; put(f, i, x0 + w * (0.12 + 0.76 * W[i]), -0.86 + 1.74 * (o[0] + o[1] * U[i]) / mx); }); cum += b.n; line.push([x0 + w / 2, -0.86 + 1.74 * cum / N]); if (B.length < 16 || n % 2 === 0) f.labels.push({ x: x0 + w / 2, y: -0.92, t: b.t, w: 0.7, bare: 1 }); });
      f.lines.push([-0.96 * ar, -0.865, 0.96 * ar, -0.865]); for (var q = 1; q < line.length; q++) f.lines.push([line[q - 1][0], line[q - 1][1], line[q][0], line[q][1]]); return f; } },
    shelves: { n: 'Shelves', q: 'What does the library look like?', a: function () { return D.texts.length + ' texts, one block each, kept with their group. A bigger block has more paragraphs in it.'; }, f: function (key, ar) {
      var g = by(key), f = mk(), tx = by('text'), per = {}, box = {}, i; for (i = 0; i < N; i++) { var k = g.of[i], m = per[k] || (per[k] = {}); m[T[i]] = (m[T[i]] || 0) + 1; }
      squarify(g.list.map(function (o, n) { return { v: o.n, k: n, name: o.name }; }), -ar * 0.98, -0.96, ar * 1.96, 1.92).forEach(function (r) { var z = 0.008; squarify(Object.keys(per[r.o.k]).map(function (t) { return { v: per[r.o.k][t], t: t }; }).sort(function (a, b) { return b.v - a.v; }), r.x + z, r.y + z, Math.max(0.002, r.w - 2 * z), Math.max(0.002, r.h - 2 * z)).forEach(function (q) { box[r.o.k + '/' + q.o.t] = q; }); if (r.w > 0.16 && r.h > 0.08) f.labels.push({ x: r.x + r.w / 2, y: r.y + r.h / 2, t: r.o.name, w: r.w * r.h > 0.08 ? 1 : 0.5 }); });
      for (i = 0; i < N; i++) { var b = box[g.of[i] + '/' + T[i]], e = Math.min(0.004, b.w * 0.12, b.h * 0.12); put(f, i, b.x + e + U[i] * (b.w - 2 * e), b.y + e + W[i] * (b.h - 2 * e)); } return f; } },
    lifelines: { n: 'Lifelines', q: 'How long does a book hold its subject?', k: 'subject', a: function () { return 'Each line is a text, first page on the left, last on the right. The colour is what it is talking about.'; }, f: function (key, ar) {
      var f = mk(), L = by('text').list.slice(0, 84), row = {}; L.forEach(function (o, n) { row[o.id] = n; }); var h = 1.88 / L.length;
      for (var i = 0; i < N; i++) { var r = row[T[i]]; if (r == null) { put(f, i, (U[i] * 2 - 1) * ar * 1.5, -1.6 - W[i]); continue; } put(f, i, -ar * 0.97 + P[i] / last[T[i]] * ar * 1.94, 0.94 - (r + 0.2 + 0.45 * U[i]) * h); } return f; } },
    rings: { n: 'Rings', q: 'Where in the book does it come?', a: function (g) { return 'Each ring is a group. Go clockwise and you go from first pages to last.'; }, f: function (key) {
      var g = by(key), L = fold(g, 22), f = mk(), w = 0.72 / L.length; for (var i = 0; i < N; i++) { var k = Math.min(g.of[i], L.length - 1), r = 0.94 - k * w - U[i] * w * (0.35 + 0.35 * (L[k].n / L[0].n)), a = Math.PI / 2 - (0.03 + 0.94 * P[i] / (last[T[i]] + 1)) * TAU; put(f, i, Math.cos(a) * r, Math.sin(a) * r); }
      L.forEach(function (o, k) { f.labels.push({ x: -0.02, y: 0.94 - k * w - w * 0.3, t: o.name, w: 0.7, al: 'right' }); }); return f; } },
    emblem: { n: 'Emblem', shape: 1, q: '', a: function () { return ''; }, f: function () { return sampled(function (g, s) {
      g.translate(s / 2, s / 2); g.scale(s / 200, s / 200); g.lineCap = 'butt';
      g.beginPath(); g.arc(8, -8, 72, -2.05, 2.02, false); g.arc(-6, -14, 58, 1.72, -1.72, true); g.closePath(); g.fill();                    // the blade
      g.save(); g.translate(-28, 56); g.rotate(0.78); g.fillRect(-8, -6, 16, 46); g.restore();                                                // its handle
      g.save(); g.rotate(-0.785); g.globalCompositeOperation = 'destination-out'; g.fillRect(-13, -42, 26, 130); g.globalCompositeOperation = 'source-over'; g.fillRect(-8, -40, 16, 122); g.beginPath(); g.moveTo(-34, -72); g.lineTo(24, -72); g.lineTo(36, -40); g.lineTo(-34, -40); g.closePath(); g.fill(); g.restore(); }, 420, 0.16); } },
    star: { n: 'Star', shape: 1, q: '', a: function () { return ''; }, f: function () { return sampled(function (g, s) { g.beginPath(); for (var i = 0; i < 10; i++) { var r = (i % 2 ? 0.382 : 1) * s * 0.49, a = -Math.PI / 2 + i * Math.PI / 5; g[i ? 'lineTo' : 'moveTo'](s / 2 + Math.cos(a) * r, s * 0.53 + Math.sin(a) * r); } g.closePath(); g.fill(); }, 400, 0.24); } },
    marx: { n: 'Marx', shape: 1, need: '/assets/marx_hex.webp', q: '', a: function () { return ''; }, f: function () { var im = IMG['/assets/marx_hex.webp'].im; return sampled(function (g, s) { var h = s * 0.98, w = h * im.width / im.height; g.filter = 'grayscale(1) brightness(1.5) contrast(1.5)'; g.drawImage(im, (s - w) / 2, s * 0.01, w, h); }, 620, 0.1); } },
    globe: { n: 'Globe', shape: 1, land: 1, q: '', a: function () { return ''; }, f: function () { var f = mk(); f.d3 = f.solid = true; for (var i = 0; i < N; i++) { var l = LAND[(i * 7) % LAND.length], lo = (l[0] + (U[i] - 0.5) * 2.4) * Math.PI / 180, la = (l[1] + (W[i] - 0.5) * 1.6) * Math.PI / 180; if (i % 9 === 0) { la = Math.asin(2 * U[i] - 1); lo = W[i] * TAU; } put(f, i, Math.cos(la) * Math.sin(lo) * 0.95, Math.sin(la) * 0.95, -Math.cos(la) * Math.cos(lo) * 0.95); } return f; } }
  };
  var LAND = null;
  function decades() {
    if (D.dec) return D.dec; var m = {}, B = [];
    for (var i = 0; i < N; i++) { var y = D.texts[T[i]][3], k = y < 1600 ? -1 : y < 1800 ? 0 : y < 1840 ? 1 : y >= 1930 ? 1930 : Math.floor(y / 10) * 10; (m[k] = m[k] || []).push(i); }
    Object.keys(m).map(Number).sort(function (a, b) { return a - b; }).forEach(function (k) { B.push({ k: k, t: k === -1 ? 'Before 1600' : k === 0 ? '1600–1799' : k === 1 ? '1800–39' : k === 1930 ? '1930 on' : k + 's', n: m[k].length, ii: m[k] }); }); return (D.dec = B);
  }
  /* one writer, or one text, pulled out of the crowd */
  function focus(test) { return function () { var f = mk(), n = 0, i, q = 0; f.d3 = true; for (i = 0; i < N; i++) if (test(i)) n++; var R = Math.min(0.78, 0.2 + 0.62 * Math.cbrt(n / 3500)); for (i = 0; i < N; i++) { var h = 1 - 2 * W[i], a = U[i] * TAU, s = Math.sqrt(1 - h * h), r = R * (0.3 + 0.7 * Math.sqrt(U[(i * 13) % N])); if (!test(i)) { r = 1.02 + 0.5 * U[(i * 13) % N] * U[(i * 7) % N]; h *= 0.13; } put(f, i, Math.cos(a) * s * r, h * r, Math.sin(a) * s * r); } return f; }; }
  function ready(form) { var F = FORMS[form]; if (F && F.need) return picture(F.need).then(function (im) { IMG[F.need].im = im; }); if (F && F.land && !LAND) return fetch('/assets/atlas_land.json').then(function (r) { return r.json(); }).then(function (l) { LAND = l; }); return Promise.resolve(); }

  /* ---------------------------------------------------------------- the stage: draws the dots and moves them */
  var VS = 'attribute vec3 a,b,ca,cb;attribute vec2 r;attribute float g;uniform float t,tm,px,al,cu;uniform vec2 sc,of;uniform mat3 m0,m1;varying vec4 c;' +
    'void main(){float e=clamp(t*1.4-r.x*.4,0.,1.);e=e*e*e*(e*(e*6.-15.)+10.);vec3 p=mix(m0*a,m1*b,e);float s=sin(3.14159*e);' +
    'p+=s*s*.2*vec3(sin(r.y*40.+p.y*3.),cos(r.x*40.+p.x*3.),sin((r.x+r.y)*31.));p.xy+=.0022*vec2(sin(tm+r.x*50.),cos(tm*.8+r.y*50.));' +
    'float f=3.4/(3.4+p.z);gl_Position=vec4(p.xy*f*sc+of,0.,1.);gl_PointSize=max(1.,px*g*(.65+.8*r.y)*f);c=vec4(mix(ca,cb,e),al*(1.-.35*s)*clamp(1.15-p.z*.45,.25,1.)*(1.-cu*smoothstep(-.02,.12,p.z)));}';
  var FS = 'precision mediump float;varying vec4 c;void main(){vec2 q=gl_PointCoord-.5;float d=dot(q,q);if(d>.25)discard;gl_FragColor=vec4(c.rgb,c.a);}';
  function rot(a, b) { var ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b); return [ca, sa * sb, sa * cb, 0, cb, -sb, -sa, ca * sb, ca * cb]; } // column-major
  function Stage(host, opt) {
    this.host = host; this.opt = opt || {}; this.cv = el('canvas', 'mx-gl'); this.ov = el('canvas', 'mx-ov'); this.cv.setAttribute('aria-hidden', 'true'); this.ov.setAttribute('aria-hidden', 'true'); host.prepend(this.cv, this.ov);
    this.g2 = this.ov.getContext('2d'); this.t = 1; this.ang = [0, 0]; this.from = [0, 0]; this.dim = 1; this.dur = this.opt.dur || 1150; this.key = 'tradition'; this.col = 'tradition'; this.on = true; this.hot = null; this.pick = -1;
    var gl = this.gl = this.cv.getContext('webgl', { alpha: true, antialias: false, premultipliedAlpha: false, powerPreference: 'high-performance' }); if (gl) this.setup();
    var me = this; this.fit(); new ResizeObserver(function () { me.fit(); if (me.form) me.relay(); }).observe(host);
    new IntersectionObserver(function (e) { me.on = e[0].isIntersecting; me.wake(); }).observe(host); document.addEventListener('visibilitychange', function () { me.wake(); });
  }
  var S = Stage.prototype;
  S.setup = function () {
    var gl = this.gl, pr = gl.createProgram(); [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]].forEach(function (s) { var h = gl.createShader(s[0]); gl.shaderSource(h, s[1]); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(pr, h); });
    gl.linkProgram(pr); gl.useProgram(pr); this.u = {}; var me = this; ['t', 'tm', 'px', 'al', 'cu', 'sc', 'of', 'm0', 'm1'].forEach(function (n) { me.u[n] = gl.getUniformLocation(pr, n); }); this.buf = {};
    [['a', 3], ['b', 3], ['ca', 3], ['cb', 3], ['r', 2], ['g', 1]].forEach(function (x) { var l = gl.getAttribLocation(pr, x[0]), b = gl.createBuffer(); me.buf[x[0]] = b; gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, x[1], gl.FLOAT, false, 0, 0); });
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE); gl.clearColor(0, 0, 0, 0);
  };
  S.fill = function (n, d) { if (!this.gl) return; this.gl.bindBuffer(this.gl.ARRAY_BUFFER, this.buf[n]); this.gl.bufferData(this.gl.ARRAY_BUFFER, d, this.gl.DYNAMIC_DRAW); };
  S.fit = function () {
    var r = this.host.getBoundingClientRect(), dpr = Math.min(small ? 2 : 1.75, devicePixelRatio || 1); this.w = Math.max(1, r.width); this.h = Math.max(1, r.height); this.dpr = dpr;
    [this.cv, this.ov].forEach(function (c) { c.width = Math.round(this.w * dpr); c.height = Math.round(this.h * dpr); }, this); if (this.gl) this.gl.viewport(0, 0, this.cv.width, this.cv.height);
    var b = this.opt.box ? this.opt.box(this.w, this.h) : [0, 0, this.w, this.h]; this.box = b; this.ar = Math.max(0.6, Math.min(2.2, b[2] / b[3])); this.k = Math.min(b[2] / this.ar, b[3]) / 2; this.cx = b[0] + b[2] / 2; this.cy = b[1] + b[3] / 2; this.draw();
  };
  S.data = function () { this.A = new Float32Array(N * 3); this.CA = new Float32Array(N * 3); var r = new Float32Array(N * 2); for (var i = 0; i < N; i++) { r[i * 2] = U[i]; r[i * 2 + 1] = Q[i]; } this.fill('r', r); };
  function ease(t, u) { var e = Math.max(0, Math.min(1, t * 1.4 - u * 0.4)); return e * e * e * (e * (e * 6 - 15) + 10); }
  S.mat = function () { return rot(this.ang[0], this.ang[1]); };
  S.freeze = function () { // where every dot is this instant, so a change of mind mid-flight starts from there
    var A = new Float32Array(N * 3), K = new Float32Array(N * 3), m0 = rot(this.from[0], this.from[1]), m1 = this.mat(), a = this.A, b = this.F.p, q;
    for (var i = 0; i < N; i++) { var j = i * 3, e = ease(this.t, U[i]); for (q = 0; q < 3; q++) { A[j + q] = (m0[q] * a[j] + m0[3 + q] * a[j + 1] + m0[6 + q] * a[j + 2]) * (1 - e) + (m1[q] * b[j] + m1[3 + q] * b[j + 1] + m1[6 + q] * b[j + 2]) * e; K[j + q] = this.CA[j + q] * (1 - e) + this.CB[j + q] * e; } }
    this.A = A; this.CA = K; this.from = [0, 0];
  };
  /* a small group has to be seen among 30,000: the fewer dots are lit, the bigger they are */
  S.size = function () { var g = new Float32Array(N), n = 0, i; if (this.hot) for (i = 0; i < N; i++) if (this.hot(i)) n++; var b = n ? Math.max(1.4, Math.min(3.4, Math.sqrt(5200 / n))) : 1; for (i = 0; i < N; i++) g[i] = this.hot && this.hot(i) ? b : 1; this.fill('g', g); };
  S.make = function (form, key) { var F = typeof form === 'string' ? FORMS[form] : form; return F.f(key || this.key, this.ar); };
  S.go = function (form, o) {
    o = o || {}; var me = this, my = (this.seq = (this.seq || 0) + 1); if (o.key) this.key = o.key; if (o.col) this.col = o.col; if ('hot' in o) this.hot = o.hot;
    return ready(form).then(function () {
      if (my !== me.seq) return; var F = me.make(form), first = !me.F; if (!first) me.freeze(); me.form = form; me.F = F; me.CB = colours(me.col, me.hot);
      if (first) { me.A = o.start || F.p.slice(); if (!o.start && !calm) for (var i = 0; i < N * 3; i++) me.A[i] = me.A[i] * 2.4 + (U[i % N] - 0.5) * 1.2; me.CA = me.CB; }
      me.ang = F.d3 ? (o.ang || [form === 'globe' ? 0.2 : 0, form === 'globe' ? -0.35 : F.sway ? 0 : -0.25]) : [0, 0]; me.fill('a', me.A); me.fill('b', F.p); me.fill('ca', me.CA); me.fill('cb', me.CB); me.size(); me.pick = -1;
      me.t = calm || o.still ? 1 : 0; me.t0 = performance.now(); me.d = o.dur || me.dur; me.wake(true); if (me.t === 1) me.draw(); if (me.opt.change) me.opt.change(form);
    }).catch(function () {});
  };
  S.relay = function () { if (this.t < 1 || !this.F) return; this.F = this.make(this.form); this.fill('b', this.F.p); this.draw(); };   // the window changed size
  S.tint = function () { if (!this.F) return; this.freeze(); this.CA = this.CA; this.CB = colours(this.col, this.hot); this.fill('a', this.A); this.fill('ca', this.CA); this.fill('cb', this.CB); this.size(); this.t = calm ? 1 : 0; this.t0 = performance.now(); this.d = 420; this.wake(true); if (calm) this.draw(); };
  S.wake = function () { if (this.run || !this.on || document.hidden) return; this.run = true; var me = this; requestAnimationFrame(function f(n) { if (!me.on || document.hidden || !me.F) { me.run = false; return; } var go = me.tick(n); if (go) requestAnimationFrame(f); else me.run = false; }); };
  S.tick = function (n) {
    if (this.t < 1) this.t = Math.min(1, (n - this.t0) / this.d); var turning = this.F.d3 && !calm && !this.drag;
    if (turning) { var dt = Math.min(50, n - (this.pn || n)); if (this.F.sway) this.ang[0] = Math.sin(n / 3800) * 0.42; else this.ang[0] += dt * 0.00012; } this.pn = n;
    if (this.t < 1 || this.drag || n - (this.pd || 0) > 30) { this.draw(n); this.pd = n; } return !calm || this.t < 1 || this.drag;
  };
  S.draw = function (n) {
    if (!this.F || !this.CB) return; var gl = this.gl, k = this.k;
    if (gl) { var u = this.u; gl.clear(gl.COLOR_BUFFER_BIT); gl.uniform1f(u.t, this.t); gl.uniform1f(u.tm, calm ? 0 : (n || 0) / 1400); gl.uniform1f(u.px, this.dpr * Math.max(1.15, Math.min(2.4, k / 180)) * (small ? 1.2 : 1)); gl.uniform1f(u.al, this.dim * 0.95); gl.uniform1f(u.cu, this.F.solid ? Math.max(0, this.t * 2 - 1) : 0); gl.uniform2f(u.sc, 2 * k / this.w, 2 * k / this.h); gl.uniform2f(u.of, this.cx / this.w * 2 - 1, 1 - this.cy / this.h * 2); gl.uniformMatrix3fv(u.m0, false, rot(this.from[0], this.from[1])); gl.uniformMatrix3fv(u.m1, false, this.mat()); gl.drawArrays(gl.POINTS, 0, N); }
    this.over();
  };
  S.at = function (x, y, z) { var m = this.mat(), X2 = m[0] * x + m[3] * y + m[6] * z, Y2 = m[1] * x + m[4] * y + m[7] * z, Z2 = m[2] * x + m[5] * y + m[8] * z, f = 3.4 / (3.4 + Z2); return [this.cx + X2 * f * this.k, this.cy - Y2 * f * this.k, Z2]; };
  S.over = function () {
    var g = this.g2, me = this, d = this.dpr; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, this.w, this.h);
    if (!this.gl) { g.globalAlpha = 0.8; for (var i = 0; i < N; i += 2) { var q = this.at(this.F.p[i * 3], this.F.p[i * 3 + 1], this.F.p[i * 3 + 2]); g.fillStyle = 'rgb(' + [0, 1, 2].map(function (c) { return Math.round(me.CB[i * 3 + c] * 255); }) + ')'; g.fillRect(q[0], q[1], 1.6, 1.6); } }
    var a = this.gl ? Math.max(0, (this.t - 0.72) / 0.28) : 1; if (a > 0 && !this.opt.mute) {
      g.globalAlpha = a * 0.55; g.strokeStyle = '#FFFFFF'; g.lineWidth = 1; this.F.lines.forEach(function (l) { g.beginPath(); if (l.c) { var c = me.at(l.c[0], l.c[1], 0); g.arc(c[0], c[1], l.c[2] * me.k, 0, TAU); } else { var p = me.at(l[0], l[1], 0), q = me.at(l[2], l[3], 0); g.moveTo(p[0], p[1]); g.lineTo(q[0], q[1]); } g.stroke(); });
      var used = []; this.F.labels.forEach(function (l) {
        var p = me.at(l.x, l.y, l.z || 0), big = l.w >= 1, s = small ? 10 : big ? 12 : l.bare ? 11 : 10; g.font = (big ? '500 ' : '400 ') + s + 'px Inter, Helvetica, Arial, sans-serif'; var w = g.measureText(l.t).width + (l.bare ? 0 : 12), x = p[0] - (l.al === 'right' ? w : w / 2), y = p[1] + (l.dy || 0) - (l.dy ? 0 : s / 2 + 3), h = s + 7;
        if (me.opt.keep && y + h > me.opt.keep()) return; if (x < 2) x = 2; if (x + w > me.w - 2) x = me.w - 2 - w; if (used.some(function (b) { return x < b[0] + b[2] + 3 && b[0] < x + w + 3 && y < b[1] + b[3] + 2 && b[1] < y + h + 2; })) return; used.push([x, y, w, h]);
        g.globalAlpha = a * (l.z != null && me.F.d3 ? Math.max(0.25, 0.8 - p[2] * 0.5) : l.w < 0.5 ? 0.7 : 1); if (!l.bare) { g.fillStyle = 'rgba(0,0,0,0.82)'; g.fillRect(x, y, w, h); if (big) { g.strokeStyle = '#FFFFFF'; g.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1); } } g.fillStyle = '#FFFFFF'; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText(l.t, x + (l.bare ? 0 : 6), y + h / 2 + 0.5); });
    }
    if (this.pick >= 0 && this.t === 1) { var z = this.pick * 3, c = this.at(this.F.p[z], this.F.p[z + 1], this.F.p[z + 2]); g.globalAlpha = 1; g.strokeStyle = '#F4F000'; g.lineWidth = 1.5; g.beginPath(); g.arc(c[0], c[1], 7, 0, TAU); g.stroke(); g.fillStyle = '#F4F000'; g.beginPath(); g.arc(c[0], c[1], 2, 0, TAU); g.fill(); }
    g.globalAlpha = 1;
  };
  S.near = function (x, y, rad) { if (this.t < 1 || !this.F) return -1; var best = -1, bd = rad * rad, bz = 9, m = this.mat(), p = this.F.p, k = this.k; for (var i = 0; i < N; i++) { if (this.hot && !this.hot(i)) continue; var j = i * 3, x3 = p[j], y3 = p[j + 1], z3 = p[j + 2], Z2 = m[2] * x3 + m[5] * y3 + m[8] * z3, f = 3.4 / (3.4 + Z2) * k, dx = this.cx + (m[0] * x3 + m[3] * y3 + m[6] * z3) * f - x, dy = this.cy - (m[1] * x3 + m[4] * y3 + m[7] * z3) * f - y, d = dx * dx + dy * dy; if (d < bd - 6 || (d < bd + 6 && Z2 < bz && d < rad * rad)) { bd = d; bz = Z2; best = i; } } return best; };
  /* pointer: drag turns a solid form, hover names a dot, a click opens it */
  S.touch = function (tip, open) {
    var me = this, c = this.ov, down = null; function pos(e) { var r = c.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    c.addEventListener('pointerdown', function (e) { down = { x: e.clientX, y: e.clientY, a: me.ang.slice(), m: false }; if (me.F && me.F.d3 && e.pointerType === 'mouse') { me.drag = true; me.wake(); } });
    addEventListener('pointermove', function (e) { if (down && Math.abs(e.clientX - down.x) + Math.abs(e.clientY - down.y) > 5) down.m = true; if (me.drag && down) { me.ang = [down.a[0] - (e.clientX - down.x) * 0.006, Math.max(-1.4, Math.min(1.4, down.a[1] - (e.clientY - down.y) * 0.006))]; me.wake(); return; } if (e.target !== c) { tip(-1); if (me.pick >= 0 && root.className.indexOf('mx-reading') < 0) { me.pick = -1; me.draw(performance.now()); } return; } if (e.pointerType !== 'mouse') return; var q = pos(e), i = me.near(q[0], q[1], 10); if (i !== me.pick) { me.pick = i; c.style.cursor = i >= 0 ? 'pointer' : ''; me.draw(performance.now()); } tip(i, q[0], q[1]); });
    addEventListener('pointerup', function (e) { me.drag = false; if (down && !down.m && e.target === c) { var q = pos(e), i = me.near(q[0], q[1], e.pointerType === 'mouse' ? 12 : 22); if (i >= 0) { me.pick = i; me.draw(performance.now()); tip(-1); open(i); } } down = null; });
  };

  /* ---------------------------------------------------------------- reading a dot */
  var pages = {};
  function para(i) { var t = D.texts[T[i]]; return (pages[t[2]] || (pages[t[2]] = fetch(t[2]).then(function (r) { return r.text(); }).then(function (h) { return new DOMParser().parseFromString(h, 'text/html'); }))).then(function (d) { var p = d.getElementById('p' + P[i]); return p ? p.textContent.trim() : ''; }); }
  function nextTo(i) { var d = []; for (var k = 0; k < N; k++) if (T[k] !== T[i]) d.push([(X[k] - X[i]) * (X[k] - X[i]) + (Y[k] - Y[i]) * (Y[k] - Y[i]) + (Z[k] - Z[i]) * (Z[k] - Z[i]), k]); d.sort(function (a, b) { return a[0] - b[0]; }); var seen = {}, out = []; for (var q = 0; q < d.length && out.length < 4; q++) { var w = D.texts[T[d[q][1]]][1]; if (!seen[w]) { seen[w] = 1; out.push(d[q][1]); } } return out; }
  function reader(host, stage) {
    var box = el('aside', 'mx-read'); box.hidden = true; box.setAttribute('aria-label', 'The paragraph you opened'); host.append(box);
    function shut() { box.hidden = true; stage.pick = -1; root.classList.remove('mx-reading'); stage.draw(performance.now()); }
    addEventListener('keydown', function (e) { if (e.key === 'Escape' && !box.hidden) shut(); });
    return function open(i) {
      root.classList.add('mx-busy'); var t = D.texts[T[i]], x = el('button', 'mx-x', '×'), body = el('p', 'mx-para', 'Opening.'), go = el('a', 'mx-go', 'Read it in the text'), ul = el('ul'); x.type = 'button'; x.setAttribute('aria-label', 'Close'); x.onclick = shut; go.href = t[2] + '#p' + P[i];
      box.replaceChildren(x, el('h2', '', t[0]), el('p', 'mx-by', D.authors[t[1]][0] + (t[3] ? ' · ' + yr(t[3]) : '') + ' · ' + D.topics[C[i]]), body, go, el('h3', '', 'Close to it, from others'), ul); box.hidden = false; box.scrollTop = 0; root.classList.add('mx-reading');
      para(i).then(function (s) { body.textContent = s || 'This paragraph could not be loaded.'; }, function () { body.textContent = 'This paragraph could not be loaded.'; });
      nextTo(i).forEach(function (k) { var li = el('li'), b = el('button'), u = D.texts[T[k]]; b.type = 'button'; b.append(el('b', '', D.authors[u[1]][0]), ' ' + u[0]); b.onclick = function () { stage.pick = k; stage.draw(performance.now()); open(k); }; li.append(b); ul.append(li); });
    };
  }
  function tipper(host) { var t = el('div', 'mx-tip'); t.hidden = true; host.append(t); return function (i, x, y) { if (i < 0) { t.hidden = true; return; } var u = D.texts[T[i]]; t.textContent = D.authors[u[1]][0] + ' · ' + u[0] + (u[3] ? ' · ' + yr(u[3]) : ''); t.hidden = false; t.style.transform = 'translate(' + Math.min(x + 14, host.clientWidth - t.offsetWidth - 8) + 'px,' + (y + 16) + 'px)'; }; }

  /* ---------------------------------------------------------------- from page to page: the dots start where the last page left them */
  function leave(form) { try { sessionStorage.setItem('mx-from', JSON.stringify([form, Date.now()])); } catch (e) {} }
  function arrive() { try { var s = JSON.parse(sessionStorage.getItem('mx-from') || 'null'); return s && Date.now() - s[1] < 9e5 ? s[0] : null; } catch (e) { return null; } }
  function begin(st, form, o) { var was = arrive(), F = FORMS[was]; st.data(); if (!F || F.need || F.land || was === form) return st.go(form, o); return st.go(form, Object.assign({ start: F.f('tradition', st.ar).p }, o)); }

  /* ---------------------------------------------------------------- the home page */
  function home(H) {
    var host = $('.mx-stage', H), chs = $$('.mx-ch', H), st, auto = null, tip, open, ui = {}, cur = chs[0], mine = false, h1 = $('h1', H);
    st = new Stage(host, { box: function (w, h) { return w <= 760 ? [8, h * 0.1, w - 16, h * 0.42] : [Math.min(330, w * 0.3) + 60, 48, w - Math.min(330, w * 0.3) - 84, h - 118]; }, keep: function () { return cur === chs[0] && !small && !mine ? h1.getBoundingClientRect().top - host.getBoundingClientRect().top : 1e6; }, change: function (f) { leave(f); state(); } });
    tip = tipper(host); open = reader(host, st); st.touch(tip, open);
    function play(form, o) { o = o || {}; var F = FORMS[form]; if (F.k && !o.col) o.col = F.k; else if (!o.col) o.col = ui.col || o.key || st.key; return st.go(form, o); }
    /* the panel */
    var p = $('.mx-panel', H), fg = $('.mx-forms', p), sg = $('.mx-shapes', p), sel = $('[name=group]', p), csel = $('[name=colour]', p), list = $('.mx-list', p), ans = $('.mx-ans', p), sl = $('.mx-slide', p), btns = {};
    Object.keys(FORMS).forEach(function (k) { var b = el('button', '', FORMS[k].n); b.type = 'button'; btns[k] = b; b.onclick = function () { stop(); play(k); }; (FORMS[k].shape ? sg : fg).append(b); });
    ['writer', 'tradition', 'subject', 'period'].forEach(function (k) { [sel, csel].forEach(function (s) { var o = el('option', '', KEYS[k].n); o.value = k; s.append(o); }); }); sel.value = 'writer'; csel.value = 'tradition';
    sel.onchange = function () { stop(); st.key = sel.value; st.hot = null; play(FORMS[st.form].shape ? 'clusters' : st.form, { key: sel.value }); lister(); }; csel.onchange = function () { stop(); ui.col = st.col = csel.value; st.hot = null; st.tint(); lister(); };
    function lister() { var g = by(st.col); $('.mx-list-h', p).textContent = KEYS[st.col].n + ' · paragraphs'; list.replaceChildren.apply(list, g.list.slice(0, 9).map(function (o, k) { var li = el('li'), b = el('button'), i = el('i'); i.style.background = css(k); b.type = 'button'; b.append(i, el('span', '', o.name), el('em', '', num(o.n * (small ? 2 : 1)))); b.setAttribute('aria-pressed', 'false'); b.onclick = function () { stop(); var on = b.getAttribute('aria-pressed') === 'true'; $$('button', list).forEach(function (x) { x.setAttribute('aria-pressed', 'false'); }); if (!on) b.setAttribute('aria-pressed', 'true'); st.hot = on ? null : function (i2) { return g.of[i2] === k; }; st.tint(); }; li.append(b); return li; })); if (g.list.length > 9) list.append(el('li', 'mx-more', (g.list.length - 9) + ' more')); }
    function state() { Object.keys(btns).forEach(function (k) { btns[k].setAttribute('aria-pressed', k === st.form ? 'true' : 'false'); }); var F = FORMS[st.form], g = by(F && F.k || st.key); sel.value = st.key; ans.replaceChildren(); if (F && F.q) ans.append(el('b', '', F.q), ' ' + F.a(g)); csel.value = st.col; lister(); }
    /* years, bottom right: click a decade to light it */
    var hist = $('.mx-hist', H), B = decades(), mx = Math.max.apply(null, B.map(function (b) { return b.n; })); B.forEach(function (b) { var x = el('button'); x.type = 'button'; x.title = b.t + ': ' + num(b.n); x.setAttribute('aria-label', 'Light the ' + b.t); var i = el('i'); i.style.height = Math.max(4, b.n / mx * 100) + '%'; x.append(i); x.onclick = function () { stop(); var on = x.classList.toggle('on'); $$('button', hist).forEach(function (y) { if (y !== x) y.classList.remove('on'); }); var set = {}; b.ii.forEach(function (i2) { set[i2] = 1; }); st.hot = on ? function (i2) { return set[i2]; } : null; st.tint(); }; hist.append(x); });
    $$('.mx-tog', H).forEach(function (b) { b.onclick = function () { root.classList.toggle('mx-open'); }; });
    /* a short parade on arrival, until somebody takes over */
    var run = [['clusters', { key: 'writer', col: 'tradition' }], ['wheel', { key: 'tradition', col: 'tradition' }], ['shelves', { key: 'writer', col: 'writer' }], ['galaxy', { col: 'subject' }], ['columns', { key: 'tradition', col: 'tradition' }], ['spheres', { key: 'writer', col: 'writer' }], ['bands', { key: 'tradition', col: 'tradition' }], ['emblem', { col: 'tradition' }]], ri = 0;
    function parade() { clearTimeout(auto); if (mine || calm || cur !== chs[0]) return; auto = setTimeout(function () { if (mine || cur !== chs[0]) return; if (st.on && !document.hidden) { var r = run[ri++ % run.length]; if (r[1].key) sel.value = r[1].key; st.go(r[0], r[1]); } parade(); }, ri ? 4200 : 2600); }
    function stop() { mine = true; root.classList.add('mx-busy'); clearTimeout(auto); }
    begin(st, 'emblem', { col: 'tradition', key: 'writer' }).then(function () { host.classList.add('on'); state(); parade(); });
    /* scrolling: each chapter is another shape */
    function chapter() { var mid = innerHeight * 0.55, best = chs[0]; chs.forEach(function (c) { if (c.getBoundingClientRect().top < mid) best = c; }); if (best === cur) return; cur = best; root.classList.toggle('mx-away', cur !== chs[0]); clearTimeout(auto); chs.forEach(function (c) { c.classList.toggle('on', c === cur); }); var d = cur.dataset; st.go(d.form, { key: d.key || 'writer', col: d.col || 'tradition', hot: null }); if (cur === chs[0]) { mine = false; root.classList.remove('mx-busy'); parade(); } }
    addEventListener('scroll', chapter, { passive: true }); chs[0].classList.add('on'); chapter(); window.TIAMass = { stage: st, play: play, stop: stop };
  }

  /* ---------------------------------------------------------------- every other page: its heading stands beside a shape */
  var WHERE = [[/^\/archive\/all\//, 'shelves'], [/^\/archive\/(translation|compare)\//, 'wheel', 'writer'], [/^\/archive\/(collections|werke|non-marxists)\//, 'shelves', 'writer'], [/^\/archive\/(network|trends)\//, 'bands', 'writer'], [/^\/archive\/$/, 'clusters', 'writer'], [/^\/librarian\//, 'galaxy'], [/^\/circle\//, 'rings'], [/^\/plates\//, 'marx'],
    [/^\/atlas\//, 'globe'], [/^\/uprisings\//, 'star'], [/^\/analysis\//, 'columns'], [/^\/spectre\/capital/, 'clusters', 'subject'], [/^\/spectre\/strikes/, 'bands', 'subject'], [/^\/spectre\//, 'wheel', 'subject'], [/^\/models\//, 'lifelines'], [/^\/plan\//, 'rings', 'subject'],
    [/^\/(futures|lab|experiments)\//, 'spheres', 'subject'], [/^\/calculators\//, 'columns'], [/^\/press\//, 'shelves'], [/^\/(safety|shop|share|app)\//, 'star'], [/^\/rooms\//, 'rings', 'writer'], [/^\/about\//, 'emblem'], [/^\/dispatches\//, 'bands']];
  function hero() {
    var h = $$('.s-tb, .dk-hero, .rd-top, .au-hero, .cy-hero').filter(function (x) { return x.offsetParent && x.offsetWidth > 200; })[0]; if (!h) { var t = $$('main h1').filter(function (x) { return x.offsetWidth; })[0]; h = t && t.parentNode.offsetWidth > 300 && t.parentNode; if (h && h.offsetHeight > 480) h.classList.add('mx-loose'); } if (!h || /^\/archive\/galaxy\//.test(location.pathname)) return; var path = location.pathname, form = 'galaxy', o = { key: 'tradition', col: 'tradition' }, m = path.match(/^\/archive\/([^/]+)\/(?:([^/]+)\/)?$/);
    for (var i = 0; i < WHERE.length; i++) if (WHERE[i][0].test(path)) { form = WHERE[i][1]; if (WHERE[i][2]) o.key = WHERE[i][2]; if (o.key === 'subject') o.col = 'subject'; m = null; break; }
    if (m) { var a = {}, n = 0, tx = -1; D.authors.forEach(function (x, k) { if (x[1] === m[1]) { a[k] = 1; n++; } }); D.texts.forEach(function (x, k) { if (x[2] === path) tx = k; }); if (n) { var mineF = function (i2) { return a[D.texts[T[i2]][1]]; }; form = { f: focus(mineF) }; o.col = 'subject'; o.hot = m[2] && tx >= 0 ? function (i2) { return T[i2] === tx; } : mineF; if (m[2] && tx >= 0) o.still2 = 1; } }
    var box = el('div', 'mx-hero'); h.classList.add('mx-has'); h.prepend(box); var st = new Stage(box, { box: function (w, hh) { return w <= 620 ? [0, 0, w, hh] : [w * 0.04, hh * 0.05, w * 0.92, hh * 0.9]; }, change: function (f) { leave(typeof f === 'string' ? f : 'galaxy'); }, mute: small || form === 'bands' });
    begin(st, form, o).then(function () { box.classList.add('on'); }); st.touch(tipper(box), function (i2) { location.href = D.texts[T[i2]][2] + '#p' + P[i2]; }); window.TIAMass = { stage: st };
  }

  /* ---------------------------------------------------------------- the small map in the margin: 22 subjects and what lies next to what */
  function net() {
    var nav = $('.dk-nav'); if (!nav || matchMedia('(max-width: 980px)').matches) return; var a = el('a', 'mx-net'), c = el('canvas'), s = el('span', '', num(D.n) + ' paragraphs, ' + D.topics.length + ' subjects'); a.href = '/archive/galaxy/'; a.setAttribute('aria-label', 'The galaxy: every paragraph placed by subject'); a.append(c, s); nav.append(a);
    var w = 190, h = 132, d = Math.min(2, devicePixelRatio || 1), g = c.getContext('2d'), n = by('subject'), size = {}, over = -1, t = 0.4, pt = []; n.list.forEach(function (o, k) { size[o.id] = [o.n, k]; }); c.width = w * d; c.height = h * d; c.style.width = w + 'px'; c.style.height = h + 'px';
    function draw() { g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); var ca = Math.cos(t), sa = Math.sin(t); pt = D.cpos.map(function (p) { return [w / 2 + (p[0] * ca - p[2] * sa) * w * 0.62, h / 2 + p[1] * h * 0.95, p[0] * sa + p[2] * ca]; }); g.strokeStyle = 'rgba(255,255,255,0.22)'; g.lineWidth = 0.7; g.beginPath(); D.near.forEach(function (l) { g.moveTo(pt[l[0]][0], pt[l[0]][1]); g.lineTo(pt[l[1]][0], pt[l[1]][1]); }); g.stroke(); pt.forEach(function (p, k) { g.fillStyle = k === over ? '#F4F000' : css(size[k][1]); g.beginPath(); g.arc(p[0], p[1], 1.4 + size[k][0] / N * 34 + (p[2] < 0 ? 0.5 : 0), 0, TAU); g.fill(); if (k === over) { g.strokeStyle = '#F4F000'; g.beginPath(); g.arc(p[0], p[1], 7, 0, TAU); g.stroke(); } }); }
    draw(); if (!calm) setInterval(function () { if (!document.hidden && over < 0) { t += 0.006; draw(); } }, 60);
    a.addEventListener('pointermove', function (e) { var r = c.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, b = 260, k2 = -1; pt.forEach(function (p, k) { var q = (p[0] - x) * (p[0] - x) + (p[1] - y) * (p[1] - y); if (q < b) { b = q; k2 = k; } }); if (k2 !== over) { over = k2; s.textContent = over < 0 ? num(D.n) + ' paragraphs, ' + D.topics.length + ' subjects' : D.topics[over]; draw(); } }); a.addEventListener('pointerleave', function () { over = -1; s.textContent = num(D.n) + ' paragraphs, ' + D.topics.length + ' subjects'; draw(); });
  }
  var conn = navigator.connection; if (conn && conn.saveData) { root.classList.add('mx-none'); return; }
  load().then(function () { var H = $('.mx-home'); if (H) home(H); else hero(); net(); }).catch(function (e) { root.classList.add('mx-none'); if (window.console) console.warn('Masses:', e); });
})();
