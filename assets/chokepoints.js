/* Chokepoints: where a stoppage ripples furthest. Data: assets/chokepoints/data.json (tools/build_chokepoints.py),
   the world as hexagons from assets/hexworld.json (tools/build_hexworld.py). Equal Earth projection on a canvas; arcs carry the lost output. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var app = $('ck-app'); if (!app) return;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function bn(v) { return v >= 100 ? '$' + Math.round(v).toLocaleString() + ' bn' : v >= 1 ? '$' + v.toFixed(1) + ' bn' : '$' + Math.round(v * 1000).toLocaleString() + ' m'; }
  var D, ROWS = {}, RANK = {}, W, cur = null, land = [], t0 = performance.now(), reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var PINK = '#FF4FA3', CYAN = '#7FE3FF';
  var HW = { r: 0, c: [] }, HX = [], byIso = {}, BL = {}, hrx = 3, hry = 3;
  function hex(g, x, y, k) { k = k || 1; g.beginPath(); for (var i = 0; i < 6; i++) { var a = Math.PI / 6 + i * Math.PI / 3, px = x + hrx * k * Math.cos(a), py = y + hry * k * Math.sin(a); i ? g.lineTo(px, py) : g.moveTo(px, py); } g.closePath(); }

  // Equal Earth
  var A1 = 1.340264, A2 = -0.081106, A3 = 0.000893, A4 = 0.003796, M = Math.sqrt(3) / 2;
  function ee(lon, lat) {
    var l = lon * Math.PI / 180, p = lat * Math.PI / 180, th = Math.asin(M * Math.sin(p)), t2 = th * th, t6 = t2 * t2 * t2;
    return [l * Math.cos(th) / (M * (A1 + 3 * A2 * t2 + t6 * (7 * A3 + 9 * A4 * t2))), th * (A1 + A2 * t2 + t6 * (A3 + A4 * t2))];
  }
  var XM = ee(180, 0)[0], YM = ee(0, 84)[1], YS = ee(0, -58)[1];
  var cv = $('ck-map'), ctx = cv.getContext('2d'), cw, ch, dpr;
  var onScr = true, parked = false;
  function awake() { return onScr && !document.hidden; }
  function wake() { if (parked && awake()) { parked = false; requestAnimationFrame(draw); } }
  if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { onScr = e[0].isIntersecting; wake(); }).observe(cv);
  document.addEventListener('visibilitychange', wake);
  // one scale for both axes, so the world keeps its shape whatever the size of the box; centred in it
  var sc = 1, ox = 0, oy = 0;
  function P(lon, lat) { var q = ee(lon, lat); return [ox + (q[0] + XM) * sc, oy + (YM - q[1]) * sc]; }
  function size() {
    var r = cv.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); cw = r.width; ch = r.height;
    sc = Math.min(cw / (2 * XM), ch / (YM - YS)); ox = (cw - 2 * XM * sc) / 2; oy = (ch - (YM - YS) * sc) / 2;
    cv.width = cw * dpr; cv.height = ch * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); bake();
  }

  // the world's real shapes (assets/worldiso.json, from the borders atlas): coasts and borders instead of hexagons
  var WI = null;
  fetch('/assets/worldiso.json').then(function (r) { return r.json(); }).then(function (w) { WI = w; if (cw) { bake(); } }).catch(function () {});
  function shapes(cellsByIso, landFill, onEach) {
    var BLo = {}, land = new Path2D();
    Object.keys(cellsByIso).forEach(function (iso) {
      var rings = WI && WI[iso], p;
      if (rings) { p = new Path2D(); rings.forEach(function (r) { for (var i = 0; i < r.length; i += 2) { var q = P(r[i] / 100, r[i + 1] / 100); i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1]); } p.closePath(); }); }
      else if (window.TIABlobs) p = TIABlobs(cellsByIso[iso], hrx, hry, 0.62);
      if (p) { BLo[iso] = p; land.addPath(p); }
    });
    if (WI) Object.keys(WI).forEach(function (iso) { if (!cellsByIso[iso]) { var p = new Path2D(); WI[iso].forEach(function (r) { for (var i = 0; i < r.length; i += 2) { var q = P(r[i] / 100, r[i + 1] / 100); i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1]); } p.closePath(); }); land.addPath(p); } });
    return { by: BLo, land: land };
  }
  var bg = document.createElement('canvas'), bctx = bg.getContext('2d');
  function bake() {
    bg.width = cv.width; bg.height = cv.height; bctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    bctx.clearRect(0, 0, cw, ch);
    bctx.strokeStyle = 'rgba(255,255,255,.04)'; bctx.lineWidth = 1;
    for (var lo = -180; lo <= 180; lo += 30) { bctx.beginPath(); for (var la = -58; la <= 84; la += 4) { var q = P(lo, la); la === -58 ? bctx.moveTo(q[0], q[1]) : bctx.lineTo(q[0], q[1]); } bctx.stroke(); }
    for (la = -45; la <= 75; la += 15) { bctx.beginPath(); for (lo = -180; lo <= 180; lo += 5) { q = P(lo, la); lo === -180 ? bctx.moveTo(q[0], q[1]) : bctx.lineTo(q[0], q[1]); } bctx.stroke(); }
    HX = HW.c.map(function (h) { return [ox + (h[0] + XM) * sc, oy + (YM - h[1]) * sc, h[2].toUpperCase()]; });
    hrx = hry = HW.r * sc * .94; byIso = {};
    HX.forEach(function (h) { (byIso[h[2]] = byIso[h[2]] || []).push(h); });
    var SH = shapes(byIso); BL = SH.by;
    bctx.fillStyle = '#16121B'; bctx.fill(SH.land, 'evenodd');
    Object.keys(BL).forEach(function (iso) { if (D && D.countries[iso]) { bctx.fillStyle = '#221C2B'; bctx.fill(BL[iso], 'evenodd'); } });
    bctx.strokeStyle = 'rgba(0,0,0,.6)'; bctx.lineWidth = 0.6; Object.keys(BL).forEach(function (k) { bctx.stroke(BL[k]); });
    if (!D) return;
    Object.keys(D.countries).forEach(function (c) { var k = D.countries[c]; if (k[1] == null) return; var q = P(k[2], k[1]); bctx.fillStyle = 'rgba(127,227,255,.55)'; bctx.fillRect(q[0] - 1.5, q[1] - 1.5, 3, 3); });
  }
  function arc(a, b, t) { // a quadratic bezier lifted towards the pole
    var mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, d = Math.hypot(b[0] - a[0], b[1] - a[1]), cx = mx, cy = my - d * .32;
    var u = 1 - t; return [u * u * a[0] + 2 * u * t * cx + t * t * b[0], u * u * a[1] + 2 * u * t * cy + t * t * b[1]];
  }
  function draw(now) {
    var t = (now - t0) / 1000;
    ctx.clearRect(0, 0, cw, ch); ctx.drawImage(bg, 0, 0, cw, ch);
    if (cur && D.countries[cur.c][1] != null) {
      var s = D.countries[cur.c], A = P(s[2], s[1]), mx = cur.bc[0][1];
      // the hit, country by country, lit under the arcs
      cur.bc.forEach(function (x) { var f = Math.sqrt(x[1] / mx); ctx.fillStyle = x[0] === cur.c ? 'rgba(255,79,163,.9)' : 'rgba(127,227,255,' + (.12 + .6 * f).toFixed(2) + ')'; if (BL[x[0]]) ctx.fill(BL[x[0]], 'evenodd'); else (byIso[x[0]] || []).forEach(function (h) { hex(ctx, h[0], h[1]); ctx.fill(); }); });
      cur.bc.forEach(function (x, k) {
        var c = D.countries[x[0]]; if (!c || c[1] == null || x[0] === cur.c) return;
        var B = P(c[2], c[1]), w = .6 + 5 * Math.sqrt(x[1] / mx);
        ctx.strokeStyle = 'rgba(255,79,163,.28)'; ctx.lineWidth = w; ctx.beginPath();
        for (var i = 0; i <= 40; i++) { var q = arc(A, B, i / 40); i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]); } ctx.stroke();
        var n = reduce ? 0 : 3;
        for (var j = 0; j < n; j++) { var f = ((t * .45 + j / n + k * .13) % 1), q2 = arc(A, B, f); ctx.fillStyle = 'rgba(255,200,230,' + (1 - f * .6) + ')'; ctx.beginPath(); ctx.arc(q2[0], q2[1], 1.4 + w * .35, 0, 7); ctx.fill(); }
        var rr = 4 + 16 * Math.sqrt(x[1] / mx), pul = reduce ? 0 : (t * .8 + k * .2) % 1;
        ctx.strokeStyle = 'rgba(127,227,255,' + (.9 - pul * .9) + ')'; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.arc(B[0], B[1], rr * (0.6 + pul * .8), 0, 7); ctx.stroke();
        ctx.fillStyle = CYAN; ctx.beginPath(); ctx.arc(B[0], B[1], 2.5, 0, 7); ctx.fill();
        if (k < 5 && cw > 520) { ctx.font = '11px "JetBrains Mono", monospace'; ctx.fillStyle = '#CFE9F2'; ctx.fillText(c[0].toUpperCase() + ' ' + bn(x[1]), B[0] + rr * .7 + 4, B[1] + 4); }
      });
      for (var r = 0; r < 3; r++) { var g = reduce ? r / 3 : ((t * .5 + r / 3) % 1); ctx.strokeStyle = 'rgba(255,79,163,' + (1 - g) + ')'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(A[0], A[1], 6 + g * 46, 0, 7); ctx.stroke(); }
      ctx.fillStyle = PINK; ctx.shadowColor = PINK; ctx.shadowBlur = 18; ctx.beginPath(); ctx.arc(A[0], A[1], 6, 0, 7); ctx.fill(); ctx.shadowBlur = 0;
    }
    if (!reduce) { if (awake()) requestAnimationFrame(draw); else parked = true; }
  }

  function bars(list, label, max, col) {
    return list.map(function (x) { return '<li><span>' + esc(label(x)) + '</span><i><b style="width:' + Math.max(1, 100 * x[1] / max).toFixed(1) + '%;background:' + col + '"></b></i><em>' + bn(x[1]) + '</em></li>'; }).join('');
  }
  function name(row) { return D.sectors[row.s] + ', ' + D.countries[row.c][0]; }
  function show(key, quiet) {
    var row = ROWS[key]; if (!row) return; cur = row;
    $('ck-c').value = row.c; $('ck-s').value = row.s;
    var abroad = row.bc.filter(function (x) { return x[0] !== row.c; });
    var up = row.r0 > 0 ? row.r / row.r0 : 0;
    $('ck-read').innerHTML =
      '<p class="ck-kick">Chokepoint #' + (RANK[key] + 1) + ' of ' + D.rows.length.toLocaleString() + '</p>' +
      '<h2>' + esc(D.sectors[row.s]) + ' <span>' + esc(D.countries[row.c][0]) + '</span></h2>' +
      '<p class="ck-big"><b>' + bn(row.r) + '</b> of output goes missing downstream for every week it stops.</p>' +
      '<div class="ck-chips"><div><b>$' + row.m.toFixed(2) + '</b><span>held up per $1 of work here</span></div><div><b>' + Math.round(row.a) + '%</b><span>of the hit lands abroad</span></div><div><b>' + (row.r0 ? (up >= 1 ? '×' + up.toFixed(1) : '−' + Math.round((1 - up) * 100) + '%') : 'new') + '</b><span>since 2000 (' + bn(row.r0) + ' a week)</span></div></div>' +
      '<h3>Who feels it</h3><ul class="ck-bars">' + bars(row.bc, function (x) { return x[0] === row.c ? D.countries[x[0]][0] + ' (at home)' : D.countries[x[0]][0]; }, row.bc[0][1], CYAN) + '</ul>' +
      '<h3>What starves first</h3><ul class="ck-bars">' + bars(row.bs, function (x) { return D.sectors[x[0]]; }, row.bs[0][1], PINK) + '</ul>' +
      '<p class="ck-n">' + esc(lede(row, abroad)) + '</p>' +
      '<p class="ck-n"><a href="/spectre/#e=ck:' + esc(key) + '">Open in Spectre →</a></p>';
    if (!quiet) history.replaceState(null, '', '#' + key);
    document.querySelectorAll('#ck-board [data-k]').forEach(function (b) { b.setAttribute('aria-current', b.getAttribute('data-k') === key); });
    if (reduce) draw(performance.now());
  }
  function lede(row, abroad) {
    var nm = D.sectors[row.s].toLowerCase(), c = D.countries[row.c][0];
    var a = abroad[0] ? D.countries[abroad[0][0]][0] : null;
    if (row.a >= 60 && a) return 'This one is mostly someone else\'s problem: stop ' + nm + ' in ' + c + ' and ' + a + ' is hit before ' + c + ' is. Workers here have leverage over production on another continent.';
    if (row.m >= 2.5) return 'Few industries reach this far. Nearly everything downstream needs what ' + nm + ' in ' + c + ' produces, and there is no quick substitute for it.';
    if (row.a <= 15) return 'The hit stays mostly at home. A stoppage here is felt across ' + c + ' long before it shows up anywhere else.';
    return 'A stoppage here spreads both ways: through ' + c + ' first, then out along the supply chains to ' + (a || 'the rest of the world') + ' and beyond.';
  }

  var mode = 'r';
  function board() {
    var rows = D.rows.slice();
    if (mode === 'm') rows = rows.filter(function (r) { return r.r >= 1; }).sort(function (a, b) { return b.m - a.m; });
    if (mode === 'a') rows = rows.filter(function (r) { return r.r >= 1; }).sort(function (a, b) { return b.a - a.a; });
    if (mode === 'g') rows = rows.filter(function (r) { return r.r >= 2 && r.r0 >= .4; }).sort(function (a, b) { return b.r / b.r0 - a.r / a.r0; });
    rows = rows.slice(0, 20);
    var mx = Math.max.apply(null, rows.map(function (r) { return mode === 'm' ? r.m : mode === 'a' ? r.a : mode === 'g' ? r.r / r.r0 : r.r; }));
    $('ck-board').innerHTML = rows.map(function (r, i) {
      var v = mode === 'm' ? r.m : mode === 'a' ? r.a : mode === 'g' ? r.r / r.r0 : r.r;
      var lab = mode === 'm' ? '$' + v.toFixed(2) : mode === 'a' ? Math.round(v) + '%' : mode === 'g' ? '×' + v.toFixed(1) : bn(v);
      return '<li><button type="button" data-k="' + r.k + '"><span class="ck-i">' + String(i + 1).padStart(2, '0') + '</span><span class="ck-nm">' + esc(D.sectors[r.s]) + ' <small>' + esc(D.countries[r.c][0]) + '</small></span><i><b style="width:' + (100 * v / mx).toFixed(1) + '%"></b></i><em>' + lab + '</em></button></li>';
    }).join('');
    if (cur) document.querySelectorAll('#ck-board [data-k]').forEach(function (b) { b.setAttribute('aria-current', b.getAttribute('data-k') === cur.k); });
  }

  function slope() {
    var cc = D.cc.filter(function (c) { return c.c !== 'RoW'; }).sort(function (a, b) { return b.r - a.r; }).slice(0, 12);
    var mx = Math.max.apply(null, cc.map(function (c) { return Math.max(c.r, c.r0); })), H = 380, Wd = 560, y = function (v) { return H - 30 - (H - 60) * Math.sqrt(v / mx); };
    var s = '<svg viewBox="0 0 ' + Wd + ' ' + H + '" role="img" aria-label="Each economy\'s total weekly ripple in 2000 and 2014">';
    s += '<text x="150" y="16" fill="#8A7B75" font-size="11" text-anchor="middle">2000</text><text x="410" y="16" fill="#8A7B75" font-size="11" text-anchor="middle">2014</text>';
    s += '<line x1="150" x2="150" y1="24" y2="' + (H - 24) + '" stroke="#222"/><line x1="410" x2="410" y1="24" y2="' + (H - 24) + '" stroke="#222"/>';
    var used0 = [], used1 = [];
    function nudge(v, used) { while (used.some(function (u) { return Math.abs(u - v) < 12; })) v += 12; used.push(v); return v; }
    cc.forEach(function (c) {
      var up = c.r / Math.max(c.r0, .1), col = c.c === 'CHN' ? '#FF2A2A' : up > 3 ? PINK : up < 1.3 ? '#8A93B8' : CYAN, a = y(c.r0), b = y(c.r);
      s += '<line x1="150" x2="410" y1="' + a.toFixed(1) + '" y2="' + b.toFixed(1) + '" stroke="' + col + '" stroke-width="' + (c.c === 'CHN' || c.c === 'USA' ? 3 : 1.6) + '" opacity=".9"/>';
      s += '<circle cx="150" cy="' + a.toFixed(1) + '" r="3" fill="' + col + '"/><circle cx="410" cy="' + b.toFixed(1) + '" r="3" fill="' + col + '"/>';
      s += '<text x="142" y="' + (nudge(a, used0) + 4).toFixed(1) + '" fill="#CFC6BE" font-size="11" text-anchor="end">' + esc(D.countries[c.c][0]) + ' ' + bn(c.r0) + '</text>';
      s += '<text x="418" y="' + (nudge(b, used1) + 4).toFixed(1) + '" fill="#EDE6DC" font-size="11">' + esc(D.countries[c.c][0]) + ' ' + bn(c.r) + '</text>';
    });
    $('ck-slope').innerHTML = s + '</svg>';
  }
  function ind() {
    var ss = D.ss.filter(function (s) { return s.r > 5; }).sort(function (a, b) { return b.m - a.m; }).slice(0, 16), mx = ss[0].m;
    $('ck-ind').innerHTML = '<ul class="ck-bars ck-wide">' + ss.map(function (s) { return '<li><span>' + esc(D.sectors[s.s]) + '</span><i><b style="width:' + (100 * s.m / mx).toFixed(1) + '%;background:' + PINK + '"></b></i><em>$' + s.m.toFixed(2) + '</em></li>'; }).join('') + '</ul>';
  }

  Promise.all([fetch('/assets/chokepoints/data.json').then(function (r) { return r.json(); }), fetch('/assets/hexworld.json').then(function (r) { return r.json(); }).catch(function () { return { r: 0, c: [] }; })]).then(function (b) {
    D = b[0]; HW = b[1];
    D.rows.forEach(function (r, i) { ROWS[r.k] = r; RANK[r.k] = i; });
    var cs = Object.keys(D.countries).sort(function (a, b) { return D.countries[a][0].localeCompare(D.countries[b][0]); });
    $('ck-c').innerHTML = cs.map(function (c) { return '<option value="' + c + '">' + esc(D.countries[c][0]) + '</option>'; }).join('');
    $('ck-s').innerHTML = D.sectors.map(function (s, i) { return '<option value="' + i + '">' + esc(s) + '</option>'; }).join('');
    function pick() {
      var k = $('ck-c').value + '-' + $('ck-s').value;
      if (ROWS[k]) return show(k);
      $('ck-read').innerHTML = '<p class="ck-kick">Too small to call</p><h2>' + esc(D.sectors[+$('ck-s').value]) + ' <span>' + esc(D.countries[$('ck-c').value][0]) + '</span></h2><p class="ck-n">This industry adds less than $2 billion a year here, so we leave it out: the numbers get too noisy to mean much. Try another, or pick from the list below.</p>';
      cur = null; if (reduce) draw(performance.now());
    }
    $('ck-c').addEventListener('change', function () { var c = $('ck-c').value, best = D.rows.find(function (r) { return r.c === c; }); best ? show(best.k) : pick(); });
    $('ck-s').addEventListener('change', pick);
    $('ck-tabs').addEventListener('click', function (e) { var b = e.target.closest('[data-m]'); if (!b) return; mode = b.getAttribute('data-m'); document.querySelectorAll('#ck-tabs [data-m]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); board(); });
    $('ck-board').addEventListener('click', function (e) { var b = e.target.closest('[data-k]'); if (b) { show(b.getAttribute('data-k')); app.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); } });
    $('ck-total').textContent = D.rows.length.toLocaleString();
    size(); board(); slope(); ind();
    function fromHash() { var h = decodeURIComponent(location.hash.slice(1)); if (ROWS[h]) return show(h, true); var c = D.rows.find(function (r) { return r.c === h; }); show(c ? c.k : 'TWN-16', true); }
    fromHash(); addEventListener('hashchange', fromHash);
    requestAnimationFrame(draw);
  });
  addEventListener('resize', function () { if (D) size(); });
})();
