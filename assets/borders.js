/* Atlas: borders through time. Pick a polity, step or play through the snapshot years, and see its land
   (the state itself, colonies, occupied lands, client states), what it gained and lost since the last snapshot, and its area.
   Equal Earth projection on a canvas; drag to pan, scroll or pinch to zoom. Data: assets/borders/ (see tools/build_borders.py). */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var cv = $('bd-cv'); if (!cv) return;
  var g = cv.getContext('2d');
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function km(v) { return v >= 1e6 ? (v / 1e6).toFixed(v >= 1e7 ? 1 : 2) + ' million km²' : v >= 1000 ? Math.round(v / 1000).toLocaleString() + ',000 km²' : v > 0 ? 'under 1,000 km²' : 'nothing'; }
  var COL = { 1: '#FF2A2A', 2: '#B3261E', 3: '#F2C14E', 4: '#FF9F43' };
  var meta, years, pol, yi, cache = {}, paths = null, W = 0, H = 0, dpr = 1, view = { x: 0, y: 0, k: 1 }, hover = -1, playing = 0;

  // Equal Earth projection (Šavrič, Patterson and Jenny, 2018), in radians, scaled later
  var A1 = 1.340264, A2 = -0.081106, A3 = 0.000893, A4 = 0.003796, M = Math.sqrt(3) / 2;
  function proj(lon, lat) {
    var l = lon * Math.PI / 180, t = Math.asin(M * Math.sin(lat * Math.PI / 180)), t2 = t * t, t6 = t2 * t2 * t2;
    return [2 * Math.sqrt(3) * l * Math.cos(t) / (3 * (A1 + 3 * A2 * t2 + t6 * (7 * A3 + 9 * A4 * t2))), -t * (A1 + A2 * t2 + t6 * (A3 + A4 * t2))];
  }
  var XMAX = proj(180, 0)[0], YMAX = -proj(0, 90)[1];

  function fit() { var r = cv.parentNode.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px'; }
  function base() { return Math.min(W / (2 * XMAX), H / (2 * YMAX)) * 0.98; }
  function frame(b) { // fit a lon/lat box
    var p0 = proj(b[0], b[3]), p1 = proj(b[2], b[1]), p2 = proj(b[0], b[1]), p3 = proj(b[2], b[3]);
    var x0 = Math.min(p0[0], p2[0]), x1 = Math.max(p1[0], p3[0]), y0 = Math.min(p0[1], p3[1]), y1 = Math.max(p1[1], p2[1]), s = base();
    view.k = Math.max(1, Math.min(14, Math.min(W / ((x1 - x0) * s), H / ((y1 - y0) * s)) * 0.9));
    view.x = -(x0 + x1) / 2 * s * view.k; view.y = -(y0 + y1) / 2 * s * view.k;
  }
  function T() { var s = base() * view.k; return [s, W / 2 + view.x, H / 2 + view.y]; }

  fetch('/assets/borders/polities.json').then(function (r) { return r.json(); }).then(function (m) {
    meta = m; years = m.years;
    var params = new URLSearchParams(location.hash.slice(1));
    pol = m.polities.filter(function (p) { return p.key === params.get('p'); })[0] || m.polities[0];
    var y = +params.get('y'); yi = years.indexOf(y) >= 0 ? years.indexOf(y) : firstYear(pol);
    $('bd-pols').innerHTML = m.polities.map(function (p) { return '<button type="button" data-p="' + p.key + '" aria-pressed="' + (p === pol) + '">' + esc(p.title) + '</button>'; }).join('');
    $('bd-years').innerHTML = years.map(function (y2, i) { return '<button type="button" data-y="' + i + '">' + y2 + '</button>'; }).join('');
    fit(); frame(pol.view); go();
  });
  function firstYear(p) { for (var i = 0; i < years.length; i++) if (p.years[years[i]]) return i; return 0; }

  function load(y) {
    return cache[y] || (cache[y] = fetch('/assets/borders/world-' + y + '.json').then(function (r) { return r.json(); }).then(function (d) {
      // build one Path2D per feature in projected units
      d.f.forEach(function (f) {
        var P = new Path2D();
        f.p.forEach(function (poly) { poly.forEach(function (ring) {
          for (var i = 0; i < ring.length; i += 2) { var q = proj(ring[i] / 100, ring[i + 1] / 100); if (i) P.lineTo(q[0], q[1]); else P.moveTo(q[0], q[1]); }
          P.closePath();
        }); });
        f.path = P;
      });
      return d;
    }));
  }
  var cur = null;
  function go() {
    var y = years[yi];
    try { history.replaceState(null, '', '#p=' + pol.key + '&y=' + y); } catch (e) {}
    document.querySelectorAll('[data-p]').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-p') === pol.key ? 'true' : 'false'); });
    document.querySelectorAll('[data-y]').forEach(function (b, i) { b.setAttribute('aria-current', i === yi ? 'true' : 'false'); b.classList.toggle('has', !!pol.years[years[i]]); });
    load(y).then(function (d) { if (years[yi] !== y) return; cur = d; draw(); panel(); });
    if (yi + 1 < years.length) load(years[yi + 1]);   // fetch the next year ahead
  }

  var stripe = {};
  function pattern(c) {   // diagonal hatching for colonies and occupied land
    if (stripe[c]) return stripe[c];
    var p = document.createElement('canvas'); p.width = p.height = 8; var q = p.getContext('2d');
    q.fillStyle = c + '55'; q.fillRect(0, 0, 8, 8); q.strokeStyle = c; q.lineWidth = 2; q.beginPath(); q.moveTo(-2, 10); q.lineTo(10, -2); q.moveTo(6, 10); q.lineTo(10, 6); q.moveTo(-2, 2); q.lineTo(2, -2); q.stroke();
    return (stripe[c] = g.createPattern(p, 'repeat'));
  }
  function draw() {
    if (!cur) return;
    var t = T(), s = t[0];
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = '#05070A'; g.fillRect(0, 0, W, H);
    g.setTransform(dpr * s, 0, 0, dpr * s, dpr * t[1], dpr * t[2]);
    // the globe's outline
    g.beginPath(); for (var a = -90; a <= 90; a += 3) { var q = proj(180, a); if (a === -90) g.moveTo(q[0], q[1]); else g.lineTo(q[0], q[1]); } for (a = 90; a >= -90; a -= 3) { q = proj(-180, a); g.lineTo(q[0], q[1]); }
    g.fillStyle = '#0A1018'; g.fill();
    var lw = 1 / s;
    cur.f.forEach(function (f, i) {
      var r = f.r[pol.key] || 0, gn = f.g && f.g[pol.key];
      g.fillStyle = r === 1 ? COL[1] : r === 2 ? pattern(COL[2]) : r === 3 ? pattern(COL[3]) : r === 4 ? pattern(COL[4]) : (i === hover ? '#3A3F48' : '#22262D');
      g.fill(f.path, 'evenodd');
      g.strokeStyle = r ? 'rgba(0,0,0,.55)' : '#343a44'; g.lineWidth = lw * 0.6; g.stroke(f.path);
    });
    // what changed since the last snapshot: gains glow green, losses get a dashed amber line
    cur.f.forEach(function (f) {
      var gn = f.g && f.g[pol.key]; if (!gn) return;
      g.save(); g.lineWidth = lw * (gn > 0 ? 2.2 : 1.6); g.strokeStyle = gn > 0 ? '#5CFFB0' : '#F2C14E';
      if (gn < 0) g.setLineDash([4 * lw, 3 * lw]); else { g.shadowColor = '#5CFFB0'; g.shadowBlur = 8 * dpr; }
      g.stroke(f.path); g.restore();
    });
    if (hover >= 0 && cur.f[hover]) { g.strokeStyle = '#FFFFFF'; g.lineWidth = lw * 1.4; g.stroke(cur.f[hover].path); }
  }

  function panel() {
    var y = years[yi], e = pol.years[y], out = $('bd-panel');
    var head = '<p class="bd-y">' + y + '</p>';
    if (!e) { out.innerHTML = head + '<h2>' + esc(pol.title) + '</h2><p class="bd-n">Not on the map in ' + y + ' in this dataset.</p>' + chart() + notes(y); return; }
    var tot = e.core + e.dep + e.occ;
    var rows = [[1, e.core], [2, e.dep], [3, e.occ], [4, e.client]].filter(function (r) { return r[1] >= 1000; });
    out.innerHTML = head + '<h2>' + esc(e.label || pol.title) + '</h2>' +
      '<p class="bd-big">' + km(tot) + '</p>' +
      '<ul class="bd-roles">' + rows.map(function (r) { return '<li><i style="--c:' + COL[r[0]] + '" class="r' + r[0] + '"></i>' + esc(meta.roles[r[0]]) + '<b>' + km(r[1]) + '</b></li>'; }).join('') + '</ul>' +
      (e.since ? '<h3>Since ' + e.since + '</h3><p class="bd-ch">' + (e.gained >= 1000 ? '<span class="up">+' + km(e.gained) + '</span>' : '<span>No gains</span>') + ' ' + (e.lost >= 1000 ? '<span class="dn">−' + km(e.lost) + '</span>' : '<span class="dn">no losses</span>') + '</p>' +
        (e.from.length ? '<p class="bd-k">Gained from</p><ul class="bd-l">' + e.from.map(function (x) { return '<li><span>' + esc(x[0]) + '</span><b>' + km(x[1]) + '</b></li>'; }).join('') + '</ul>' : '') +
        (e.to.length ? '<p class="bd-k">Lost to</p><ul class="bd-l">' + e.to.map(function (x) { return '<li><span>' + esc(x[0]) + '</span><b>' + km(x[1]) + '</b></li>'; }).join('') + '</ul>' : '') : '') +
      chart() + notes(y);
  }
  function chart() { // the polity's land through all the snapshots
    var vals = years.map(function (y) { var e = pol.years[y]; return e ? [e.core, e.dep, e.occ] : null; });
    var mx = Math.max.apply(null, vals.map(function (v) { return v ? v[0] + v[1] + v[2] : 0; })) || 1, w = 300, h = 90, bw = w / years.length;
    var bars = vals.map(function (v, i) {
      if (!v) return '';
      var y0 = h, s = '';
      [[0, COL[1]], [1, COL[2]], [2, COL[3]]].forEach(function (k) { var hh = v[k[0]] / mx * (h - 14); if (hh > 0.3) { y0 -= hh; s += '<rect x="' + (i * bw + 1.5).toFixed(1) + '" y="' + y0.toFixed(1) + '" width="' + (bw - 3).toFixed(1) + '" height="' + hh.toFixed(1) + '" fill="' + k[1] + '"' + (i === yi ? '' : ' opacity=".55"') + '/>'; } });
      return s;
    }).join('');
    return '<h3>Land through the snapshots</h3><svg class="bd-chart" viewBox="0 0 ' + w + ' ' + (h + 14) + '" role="img" aria-label="Area of ' + esc(pol.title) + ' in each snapshot year">' + bars +
      years.map(function (y, i) { return i % 2 && i !== yi ? '' : '<text x="' + (i * bw + bw / 2).toFixed(1) + '" y="' + (h + 11) + '" text-anchor="middle"' + (i === yi ? ' class="on"' : '') + '>' + y + '</text>'; }).join('') + '</svg>';
  }
  function notes(y) { var n = meta.corrections[y]; return n && n.length ? '<details class="bd-fix"><summary>Corrected for ' + y + ' (' + n.length + ')</summary><ul>' + n.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul></details>' : ''; }

  // controls
  $('bd-pols').addEventListener('click', function (e) { var b = e.target.closest('[data-p]'); if (!b) return; pol = meta.polities.filter(function (p) { return p.key === b.getAttribute('data-p'); })[0]; if (!pol.years[years[yi]]) yi = firstYear(pol); frame(pol.view); go(); });
  $('bd-years').addEventListener('click', function (e) { var b = e.target.closest('[data-y]'); if (!b) return; stop(); yi = +b.getAttribute('data-y'); go(); });
  function step(d) { yi = Math.max(0, Math.min(years.length - 1, yi + d)); go(); }
  $('bd-prev').addEventListener('click', function () { stop(); step(-1); });
  $('bd-next').addEventListener('click', function () { stop(); step(1); });
  function stop() { clearInterval(playing); playing = 0; $('bd-play').setAttribute('aria-pressed', 'false'); $('bd-play').textContent = '▶ Play'; }
  $('bd-play').addEventListener('click', function () {
    if (playing) return stop();
    if (yi >= years.length - 1) yi = firstYear(pol) - 1;
    $('bd-play').setAttribute('aria-pressed', 'true'); $('bd-play').textContent = '❚❚ Pause';
    step(1); playing = setInterval(function () { if (yi >= years.length - 1) return stop(); step(1); }, 1600);
  });
  $('bd-fit').addEventListener('click', function () { frame(pol.view); draw(); });
  $('bd-world').addEventListener('click', function () { view = { x: 0, y: 0, k: 1 }; draw(); });
  document.addEventListener('keydown', function (e) { if (e.target.closest('input, textarea, select')) return; if (e.key === 'ArrowRight') { stop(); step(1); } if (e.key === 'ArrowLeft') { stop(); step(-1); } });
  addEventListener('resize', function () { fit(); draw(); });
  addEventListener('hashchange', function () {   // links to a state and year from elsewhere on the page or site
    var q = new URLSearchParams(location.hash.slice(1)), p = meta.polities.filter(function (x) { return x.key === q.get('p'); })[0], i = years.indexOf(+q.get('y'));
    if (p && p !== pol) { pol = p; frame(pol.view); }
    if (i >= 0) yi = i;
    go();
  });

  // pan, zoom, hover
  var drag = null, pts = {};
  cv.addEventListener('pointerdown', function (e) { pts[e.pointerId] = [e.clientX, e.clientY]; cv.setPointerCapture(e.pointerId); drag = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y }; });
  cv.addEventListener('pointermove', function (e) {
    var ids = Object.keys(pts);
    if (pts[e.pointerId] && ids.length === 2) { var o = pts[ids[0]], q = pts[ids[1]], d0 = Math.hypot(o[0] - q[0], o[1] - q[1]); pts[e.pointerId] = [e.clientX, e.clientY]; o = pts[ids[0]]; q = pts[ids[1]]; zoomAt((o[0] + q[0]) / 2, (o[1] + q[1]) / 2, Math.hypot(o[0] - q[0], o[1] - q[1]) / (d0 || 1)); return; }
    if (pts[e.pointerId]) pts[e.pointerId] = [e.clientX, e.clientY];
    if (drag && ids.length === 1) { view.x = drag.vx + e.clientX - drag.x; view.y = drag.vy + e.clientY - drag.y; draw(); return; }
    pick(e);
  });
  function up(e) { delete pts[e.pointerId]; if (!Object.keys(pts).length) drag = null; }
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  cv.addEventListener('pointerleave', function () { hover = -1; $('bd-tip').hidden = true; draw(); });
  cv.addEventListener('wheel', function (e) { e.preventDefault(); var r = cv.getBoundingClientRect(); zoomAt(e.clientX - r.left + r.left, e.clientY - r.top + r.top, Math.exp(-e.deltaY * 0.0016)); }, { passive: false });
  function zoomAt(cx, cy, f) {
    var r = cv.getBoundingClientRect(), x = cx - r.left - W / 2, y = cy - r.top - H / 2, k = Math.max(1, Math.min(30, view.k * f)); f = k / view.k;
    view.x = x - (x - view.x) * f; view.y = y - (y - view.y) * f; view.k = k; draw();
  }
  function pick(e) {
    if (!cur) return;
    var r = cv.getBoundingClientRect(), x = (e.clientX - r.left) * dpr, y = (e.clientY - r.top) * dpr, t = T(), hit = -1;
    g.setTransform(dpr * t[0], 0, 0, dpr * t[0], dpr * t[1], dpr * t[2]);
    for (var i = cur.f.length - 1; i >= 0; i--) if (g.isPointInPath(cur.f[i].path, x, y, 'evenodd')) { hit = i; break; }
    if (hit !== hover) { hover = hit; draw(); }
    var tip = $('bd-tip');
    if (hit < 0) { tip.hidden = true; return; }
    var f = cur.f[hit], rl = f.r[pol.key], gn = f.g && f.g[pol.key];
    tip.innerHTML = '<b>' + esc(f.n) + '</b>' + (f.s ? 'under ' + esc(f.s) : '') + (rl ? '<span>' + esc(meta.roles[rl]) + '</span>' : '') + (gn > 0 ? '<span class="up">Gained since ' + years[yi - 1] + '</span>' : gn < 0 ? '<span class="dn">Lost since ' + years[yi - 1] + '</span>' : '');
    tip.hidden = false; tip.style.left = Math.min(W - 230, e.clientX - r.left + 14) + 'px'; tip.style.top = (e.clientY - r.top + 14) + 'px';
  }
})();
