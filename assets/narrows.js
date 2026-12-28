/* The narrow places: a globe with the oil that goes through each strait (one dot is 25,000 barrels a day), the companies of the Global 500 by country (one dot each) and strikes.
   Data: the JSON in the page, written by tools/narrows_page.py. Land: Natural Earth (public domain). */
(function () {
  'use strict';
  var box = document.getElementById('nr'), cv = document.getElementById('nr-cv'), side = document.getElementById('nr-side'); if (!box || !cv) return;
  var D = JSON.parse(document.getElementById('nr-data').textContent), g = cv.getContext('2d'), T = document.getElementById('nr-t'), out = document.getElementById('nr-o'), play = document.getElementById('nr-play');
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches, RAD = Math.PI / 180, PER = 40;
  var lon = 62, lat = 20, zoom = 1, to = null, W = 0, H = 0, R = 0, dpr = 1, land = [], show = { r: true, l: true, s: true }, sel = null, hits = [], seen = true, last = 0, drag = null, spin = !still, tick = D.times.length - 1, vol = {};
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function vec(p) { var a = p[0] * RAD, b = p[1] * RAD; return [Math.cos(b) * Math.sin(a), Math.sin(b), Math.cos(b) * Math.cos(a)]; }
  function rnd(i) { var x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); }
  /* ---------- the sea lanes, as points evenly spaced along the way */
  D.routes.forEach(function (r) {
    var pts = [], i, k, a, b, n; for (i = 0; i < r.path.length - 1; i++) { a = r.path[i]; b = r.path[i + 1]; n = Math.max(2, Math.ceil(Math.hypot((b[0] - a[0]) * Math.cos(a[1] * RAD), b[1] - a[1]) * 6)); for (k = 0; k < n; k++) pts.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); }
    pts.push(r.path[r.path.length - 1]); r.v3 = pts.map(vec);
    r.nor = r.v3.map(function (p, j) { var q = r.v3[Math.min(r.v3.length - 1, j + 1)], o = r.v3[Math.max(0, j - 1)], d = [q[0] - o[0], q[1] - o[1], q[2] - o[2]], c = [p[1] * d[2] - p[2] * d[1], p[2] * d[0] - p[0] * d[2], p[0] * d[1] - p[1] * d[0]], l = Math.hypot(c[0], c[1], c[2]) || 1; return [c[0] / l, c[1] / l, c[2] / l]; });
    r.pinch = pts.map(function (p) { var d = Math.hypot((p[0] - r.c[0]) * Math.cos(p[1] * RAD), p[1] - r.c[1]); return .22 + .78 * Math.min(1, d / 7); });      // the stream narrows where the strait does
    r.at = vec(r.c); vol[r.id] = r.v[tick];
  });
  D.lands.forEach(function (l) { l.at = vec(l.c); l.dots = []; for (var i = 0; i < l.k; i++) { var a = i * 2.39996, d = .58 * Math.sqrt(i + .3); l.dots.push(vec([l.c[0] + d * Math.cos(a) / Math.cos(l.c[1] * RAD), l.c[1] + d * Math.sin(a)])); } });
  D.stops.forEach(function (s) { s.at = vec(s.c); });
  /* ---------- drawing */
  var sl, cl, sb, cb;
  function put(p, lift) { lift = lift || 1; var x = p[0] * cl - p[2] * sl, z = p[0] * sl + p[2] * cl, y = p[1] * cb - z * sb; z = p[1] * sb + z * cb; return [W / 2 + x * R * lift, H / 2 - y * R * lift, z]; }
  function size() { var b = cv.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); W = b.width; H = b.height; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); g.setTransform(dpr, 0, 0, dpr, 0, 0); R = Math.min(W, H) * .455 * zoom; }
  function label(t, x, y, c, strong) { g.font = (strong ? 17 : 14) + 'px Invariance Text, monospace'; var w = g.measureText(t).width, bx = [x + 10, y - 9, w, 18]; if (bx[0] + w > W - 6) bx[0] = x - 10 - w; for (var i = 0; i < used.length; i++) { var u = used[i]; if (bx[0] < u[0] + u[2] + 6 && bx[0] + w + 6 > u[0] && bx[1] < u[1] + u[3] + 2 && bx[1] + 20 > u[1]) { if (!strong) return; } } used.push(bx); g.fillStyle = 'rgba(4,6,7,.82)'; g.fillRect(bx[0] - 4, bx[1] - 2, w + 8, 21); g.fillStyle = c; g.fillText(t, bx[0], y + 5); }
  var used = [];
  function draw(t) {
    var i, j, p, r; sl = Math.sin(lon * RAD); cl = Math.cos(lon * RAD); sb = Math.sin(lat * RAD); cb = Math.cos(lat * RAD); g.clearRect(0, 0, W, H); hits = []; used = [];
    g.strokeStyle = 'rgba(241,231,210,.30)'; g.lineWidth = 1; g.beginPath(); g.arc(W / 2, H / 2, R, 0, 7); g.stroke();
    var d = Math.max(1.5, R / 190); g.fillStyle = '#F1E7D2'; for (i = 0; i < land.length; i++) { p = put(land[i]); if (p[2] < .02) continue; g.globalAlpha = .3 + .45 * p[2]; g.fillRect(p[0] - d / 2, p[1] - d / 2, d, d); } g.globalAlpha = 1;
    if (show.r) D.routes.forEach(function (r, q) {
      var hot = !sel || sel.k !== 'r' || sel.o === r, n = Math.round(vol[r.id] * PER), m = r.v3.length - 1, wide = (.35 + Math.sqrt(vol[r.id]) * .42) * RAD, s = Math.max(1.5, R / 210) * (hot && sel && sel.k === 'r' ? 1.15 : 1);
      g.fillStyle = hot ? '#FF3038' : '#8E2023';
      for (i = 0; i < n; i++) {
        var a = rnd(i + q * 977), f = (a + (still ? 0 : t * .000011 * (.75 + .5 * rnd(i + 51)))) % 1; if (!r.one && i % 2) f = 1 - f; var x = f * m, k = Math.floor(x), e = x - k, A = r.v3[k], B = r.v3[Math.min(m, k + 1)], N = r.nor[k], o = (rnd(i * 3 + 11) + rnd(i * 7 + 5) - 1) * wide * r.pinch[k];
        p = put([A[0] + (B[0] - A[0]) * e + N[0] * o, A[1] + (B[1] - A[1]) * e + N[1] * o, A[2] + (B[2] - A[2]) * e + N[2] * o]); if (p[2] < .03) continue; g.globalAlpha = Math.min(1, f * 9, (1 - f) * 9) * (.45 + .55 * p[2]); g.fillRect(p[0] - s / 2, p[1] - s / 2, s, s);
      } g.globalAlpha = 1;
    });
    if (show.l) D.lands.forEach(function (l) { var hot = !sel || sel.k !== 'l' || sel.o === l, s = Math.max(1.7, R / 175); g.fillStyle = hot ? '#FFF6E4' : '#8F8775'; for (j = 0; j < l.dots.length; j++) { p = put(l.dots[j]); if (p[2] < .03) continue; g.beginPath(); g.arc(p[0], p[1], s, 0, 7); g.fill(); } });
    if (show.s) D.stops.forEach(function (o) { p = put(o.at); if (p[2] < .05) return; var on = sel && sel.o === o; g.strokeStyle = '#FF9A2E'; g.lineWidth = on ? 3.5 : 2; g.beginPath(); g.arc(p[0], p[1], on ? 10 : Math.max(4.5, R / 85), 0, 7); g.stroke(); hits.push(['s', o, p]); });
    if (show.l) D.lands.forEach(function (l) { p = put(l.at); if (p[2] > .05) { hits.push(['l', l, p]); if (l.k === 0) { g.fillStyle = '#FFF6E4'; g.fillRect(p[0] - 3, p[1] - 3, 6, 6); } } });
    if (show.r) D.routes.forEach(function (r) { p = put(r.at); if (p[2] > .05) hits.push(['r', r, p]); });
    if (sel) { p = put(sel.o.at); if (p[2] > 0) { g.strokeStyle = '#FFF6E4'; g.lineWidth = 1.5; g.strokeRect(p[0] - 13, p[1] - 13, 26, 26); label(sel.o.n, p[0] + 8, p[1], '#FFF6E4', true); } }
    if (show.r) D.routes.forEach(function (r) { p = put(r.at); if (p[2] > .25 && !(sel && sel.o === r)) label(r.n, p[0], p[1], '#FF8A84'); });
    if (show.l) D.lands.forEach(function (l) { p = put(l.at); if (l.k > 9 && p[2] > .3 && !(sel && sel.o === l) && (R > 330 || l.k > 35)) label(l.k + '', p[0] + R * .012 * Math.sqrt(l.k), p[1], '#F1E7D2'); });
  }
  function frame(t) {
    var dt = Math.min(50, t - last); last = t; requestAnimationFrame(frame); if (!seen || document.hidden) return; var move = false;
    D.routes.forEach(function (r) { var a = r.v[tick], b = vol[r.id]; if (Math.abs(a - b) > .01) { vol[r.id] = still ? a : b + (a - b) * Math.min(1, dt * .004); move = true; } else vol[r.id] = a; });
    if (to) { var x = ((to[0] - lon + 540) % 360) - 180, y = to[1] - lat, z = to[2] - zoom, k = still ? 1 : Math.min(1, dt * .005); lon += x * k; lat += y * k; zoom += z * k; R = Math.min(W, H) * .455 * zoom; if (Math.abs(x) + Math.abs(y) + Math.abs(z) * 30 < .3) to = null; move = true; }
    else if (spin && !drag) { lon += dt * .0028; move = true; }
    if (!still || move || dirty) { draw(t); dirty = false; }
  }
  var dirty = true;
  /* ---------- the panel */
  function srcs(l) { return '<ul class="nr-src">' + l.map(function (s) { return '<li><a href="' + esc(s[1]) + '">' + esc(s[0]) + '</a></li>'; }).join('') + '</ul>'; }
  function panel() {
    var h, o = sel && sel.o; if (!o) { h = '<h2>Pick a place</h2><p>Turn the globe with your finger or the mouse, or choose from the lists below it. Drag the time slider to winter and spring 2026 and watch Hormuz empty.</p><p>Summer 2026 is the latest there is.</p>'; }
    else if (sel.k === 'r') {
      var v = o.v[tick], mx = Math.max.apply(null, o.v); h = '<h2>' + esc(o.n) + '</h2><p class="big">' + v.toFixed(1) + ' million</p><p class="un">barrels a day, ' + (tick < 5 ? 'in ' + D.times[tick] : D.quart[tick] + ' ' + D.times[tick].slice(-4)) + '. About ' + Math.round(v / D.supply[tick] * 100) + '% of the world’s oil supply.</p><div class="nr-bars" aria-hidden="true">' + o.v.map(function (x, i) { return '<i' + (i === tick ? ' class="now"' : '') + ' style="height:' + (x / mx * 100).toFixed(1) + '%"></i>'; }).join('') + '</div><p class="nr-ax" aria-hidden="true"><span>2020</span><span>Summer 2026</span></p>' + o.t.map(function (x) { return '<h3>' + esc(x[0]) + '</h3><p>' + esc(x[1]) + '</p>'; }).join('') + (o.more ? '<p><a href="' + o.more[1] + '">' + esc(o.more[0]) + '</a></p>' : '') + srcs(o.s);
    } else if (sel.k === 'l') {
      h = '<h2>' + esc(o.n) + '</h2>' + (o.k ? '<p class="big" style="color:#FFF6E4">' + o.k + '</p><p class="un">of the 500 biggest companies in the world, by sales.</p>' : '<p class="un">Home of one of the five biggest companies in the world.</p>') + (o.top.length ? '<h3>In the world’s top ten</h3><ul class="nr-co">' + o.top.map(function (c) { return '<li><b><span>' + esc(c.n) + '</span><span>$' + c.r.toFixed(0) + 'bn</span></b>' + esc(c.o) + (c.s ? ' <small><a href="' + esc(c.s[1]) + '">Source</a></small>' : '') + '</li>'; }).join('') + '</ul>' : '<p>None of the ten biggest is based here.</p>') + srcs([D.f500]);
    } else h = '<h2>' + esc(o.n) + '</h2><p class="big" style="color:#FF9A2E">' + o.y + '</p><p class="un">' + esc(o.p) + '</p><p style="margin-top:16px">' + esc(o.t) + '</p>' + srcs([o.s]);
    side.innerHTML = h; box.querySelectorAll('[data-go]').forEach(function (b) { b.setAttribute('aria-current', !!sel && b.dataset.go === sel.k + ':' + o.id); }); dirty = true;
  }
  function choose(k, o, fly) { sel = o ? { k: k, o: o } : null; if (o) { spin = false; if (!show[k]) layer(k, true); if (fly) to = [o.c[0], Math.max(-50, Math.min(58, o.c[1] - 3)), k === 'r' ? 1.55 : 1.2]; try { history.replaceState(null, '', '#' + o.id); } catch (e) {} } panel(); }
  function byId(id) { var f = null; [['r', D.routes], ['l', D.lands], ['s', D.stops]].forEach(function (x) { x[1].forEach(function (o) { if (o.id === id) f = [x[0], o]; }); }); return f; }
  function layer(k, on) { show[k] = on; box.querySelector('[data-lay="' + k + '"]').setAttribute('aria-pressed', on); dirty = true; }
  function time(i) { tick = Math.max(0, Math.min(D.times.length - 1, i)); T.value = tick; out.textContent = D.times[tick]; T.setAttribute('aria-valuetext', D.times[tick]); if (sel && sel.k === 'r') panel(); dirty = true; }
  /* ---------- hands */
  box.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return; if (b.dataset.lay) layer(b.dataset.lay, !show[b.dataset.lay]);
    else if (b.dataset.zoom) { spin = false; to = [lon, lat, Math.max(.8, Math.min(4, (to ? to[2] : zoom) * (b.dataset.zoom > 0 ? 1.4 : 1 / 1.4)))]; }
    else if (b.dataset.go) { var a = b.dataset.go.split(':'), f = byId(a[1]); choose(f[0], f[1], true); var top = box.getBoundingClientRect().top; if (top < -80) box.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' }); }
  });
  function near(e) { var b = cv.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top, best = null, bd = e.pointerType === 'touch' ? 30 : 20; hits.forEach(function (h) { var d = Math.hypot(h[2][0] - x, h[2][1] - y) - (h[0] === 'l' ? Math.min(26, R * .009 * Math.sqrt(h[1].k)) : 0) - (h[0] === 'r' ? 6 : 0); if (d < bd) { bd = d; best = h; } }); return best; }
  cv.addEventListener('pointerdown', function (e) { drag = { x: e.clientX, y: e.clientY, lon: lon, lat: lat, far: 0, t: e.pointerType }; to = null; cv.classList.add('on'); try { cv.setPointerCapture(e.pointerId); } catch (x) {} });
  cv.addEventListener('pointermove', function (e) { if (!drag) { cv.classList.toggle('hot', !!near(e)); return; } var dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.far = Math.max(drag.far, Math.hypot(dx, dy)); if (drag.far > 5) { spin = false; lon = drag.lon - dx / R / RAD; if (drag.t !== 'touch') lat = Math.max(-75, Math.min(75, drag.lat + dy / R / RAD)); dirty = true; } });
  function up(e) { if (!drag) return; var tap = drag.far < 6 && e.type === 'pointerup'; drag = null; cv.classList.remove('on'); if (tap) { var h = near(e); if (h) choose(h[0], h[1], true); } }
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  T.addEventListener('input', function () { stop(); time(+T.value); });
  var timer = 0; function stop() { clearInterval(timer); timer = 0; play.textContent = 'Play'; play.setAttribute('aria-pressed', 'false'); }
  play.addEventListener('click', function () { if (timer) return stop(); if (tick >= D.times.length - 1) time(0); play.textContent = 'Stop'; play.setAttribute('aria-pressed', 'true'); timer = setInterval(function () { if (tick >= D.times.length - 1) return stop(); time(tick + 1); }, 1500); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { seen = e[0].isIntersecting; dirty = true; }).observe(cv);
  if ('ResizeObserver' in window) new ResizeObserver(function () { size(); dirty = true; }).observe(cv); else addEventListener('resize', size);
  size(); time(tick); var f = byId(location.hash.slice(1)); if (f) choose(f[0], f[1], true); else panel();
  fetch('/assets/atlas_land.json').then(function (r) { return r.json(); }).then(function (l) { land = l.map(vec); dirty = true; }).catch(function () {});
  requestAnimationFrame(frame); window.NARROWS = { data: D, choose: choose, time: time };
})();
