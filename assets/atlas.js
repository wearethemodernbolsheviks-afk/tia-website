/* TIA atlas: a turning globe of red hexagon dots with the events, wars, parties and people of the movement marked on it,
   and the territories ruled in the movement's name shaded year by year.
   Drag to turn it, tap a mark or a territory to read about it, play the years, or watch the imagined world revolution.
   Land and country shapes: Natural Earth (public domain). */
(function () {
  'use strict';
  var AC = document.documentElement.hasAttribute('data-mass') ? '150,104,255' : '255,42,42';   // the land and the glow take the look's accent
  var boxes = document.querySelectorAll('[data-atlas]');
  if (!boxes.length) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var CAT = { event: { n: 'Events', c: '#F2C14E' }, war: { n: 'Wars', c: '#F3EDE5' }, party: { n: 'Parties', c: '#34CFB0' }, person: { n: 'People', c: '#FF2A2A' } };
  var NOW = 2026;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function j(u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  function load() {
    Promise.all([j('/assets/atlas_land.json'), j('/archive/atlas.json'), j('/assets/atlas_regions.json').catch(function () { return []; }), j('/assets/atlas_tours.json').catch(function () { return []; }), j('/assets/atlas_journeys.json').catch(function () { return []; })])
      .then(function (d) { Array.prototype.forEach.call(boxes, function (b) { make(b, d[0], d[1], d[2], d[3], d[4]); }); })
      .catch(function () { Array.prototype.forEach.call(boxes, function (b) { b.setAttribute('data-failed', ''); }); });
  }
  /* the small globe on the home page loads only when it is about to come into view */
  var allMini = Array.prototype.every.call(boxes, function (b) { return b.hasAttribute('data-mini'); });
  if (allMini && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (en) { if (en.some(function (e) { return e.isIntersecting; })) { io.disconnect(); load(); } }, { rootMargin: '600px 0px' });
    Array.prototype.forEach.call(boxes, function (b) { io.observe(b); });
  } else load();

  /* the imagined revolution: where it starts, and when (seconds into the film) */
  var SEEDS = [[121.5, 31.2, 1.6], [72.9, 19.1, 3.0], [-46.6, -23.5, 3.7], [28.0, -26.2, 4.4], [-83.0, 42.3, 5.0], [7.0, 51.5, 5.5],
    [3.4, 6.5, 6.0], [106.8, -6.2, 6.4], [31.2, 30.0, 6.8], [-99.1, 19.4, 7.2], [127.0, 37.6, 7.5], [29.0, 41.0, 7.8],
    [-58.4, -34.6, 8.1], [90.4, 23.8, 8.4], [51.4, 35.7, 8.7], [151.2, -33.9, 9.0], [37.6, 55.8, 9.3], [-118.2, 34.0, 9.6],
    [15.3, -4.3, 10.0], [82.9, 55.0, 10.5], [-77.0, -12.0, 11.0], [-79.4, 43.7, 11.3]];
  var LINKS = [[0, 10], [0, 7], [0, 13], [1, 13], [1, 14], [1, 8], [2, 12], [2, 20], [3, 18], [3, 6], [4, 21], [4, 17], [5, 16], [5, 11],
    [6, 8], [7, 15], [8, 11], [9, 17], [9, 20], [11, 14], [16, 19], [19, 0], [5, 21], [6, 2], [18, 8], [12, 3], [15, 17], [10, 17]];
  var REV_END = 25, FUT = 44, REV_K = (REV_END + 2) / FUT;   // the future part of the timeline: FUT steps after today, REV_K seconds of film per step

  function make(box, land, items, regions, tours, journeys) {
    journeys = journeys || [];
    var hero = box.hasAttribute('data-hero');   // the home page: the imagined world revolution, playing on a loop
    var mini = box.hasAttribute('data-mini') || hero;
    var globe = box.querySelector('.at-globe');
    var cv = document.createElement('canvas');
    cv.className = 'at-cv';
    cv.setAttribute('role', 'img');
    cv.setAttribute('aria-label', 'A turning globe marking ' + items.length + ' events, wars, parties and people of the communist movement, with the territories ruled in its name');
    globe.appendChild(cv);
    var ctx = cv.getContext('2d');
    var lam = -12, phi = 34, vel = reduce ? 0 : 0.06, drag = null, sel = null, selR = null, hover = null;
    var show = { event: true, war: true, party: true, person: true, terr: true, trav: !!box.querySelector('[data-k="trav"]') }, until = NOW;
    var R = 0, R0 = 0, Z = 1, W = 0, H = 0, dpr = 1, proj = [], pts = {}, clusters = [];
    var rad = Math.PI / 180;
    var LAND = land.map(function (p) { return [p[0] * rad, p[1] * rad]; });
    var hide = new Uint8Array(LAND.length);
    items.forEach(function (it) { it.L = it.lon * rad; it.P = it.lat * rad; });
    regions.forEach(function (r) { r.parts.forEach(function (q) { q.P = q.p.map(function (p) { return [p[0] * rad, p[1] * rad]; }); }); });
    function size() {
      var r = globe.getBoundingClientRect();
      dpr = Math.min(2, window.devicePixelRatio || 1);
      W = r.width; H = flat ? Math.round(r.width * 0.6) : r.width;
      cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px';
      R0 = W / 2 - 6; R = R0 * Z;
    }
    function hex(x, y, s) {
      ctx.beginPath();
      for (var k = 0; k < 6; k++) { var a = Math.PI / 3 * k + Math.PI / 6; ctx.lineTo(x + s * Math.cos(a), y + s * Math.sin(a)); }
      ctx.closePath(); ctx.fill();
    }
    var V = {};   // the view for this frame
    var flat = false;   // false: the globe; true: a flat Mercator map
    var merc = function (P) { P = Math.max(-1.43, Math.min(1.43, P)); return Math.log(Math.tan(Math.PI / 4 + P / 2)); };
    function view() {
      R = R0 * Z; var p0 = phi * rad;
      V = { cx: W / 2, cy: H / 2, l0: lam * rad, sp0: Math.sin(p0), cp0: Math.cos(p0), k: W / (2 * Math.PI) * Z, m0: merc(Math.max(-60, Math.min(70, phi)) * rad) };
    }
    function pr(L, P) {   // project: [x, y, facing]
      if (flat) {
        var lf = L - V.l0; lf = lf - 2 * Math.PI * Math.round(lf / (2 * Math.PI));
        var x = V.cx + lf * V.k, y = V.cy - (merc(P) - V.m0) * V.k;
        return [x, y, (x < -8 || x > W + 8 || y < -8 || y > H + 8) ? 0 : 1];
      }
      var l = L - V.l0, cP = Math.cos(P);
      var cc = V.sp0 * Math.sin(P) + V.cp0 * cP * Math.cos(l);
      return [V.cx + R * cP * Math.sin(l), V.cy - R * (V.cp0 * Math.sin(P) - V.sp0 * cP * Math.cos(l)), cc];
    }
    function activeParts() {
      var out = [];
      if (!show.terr) return out;
      regions.forEach(function (r) { r.parts.forEach(function (q) { if (until >= q.y0 && until <= q.y1) out.push([r, q]); }); });
      return out;
    }

    /* ---------- the imagined world revolution ---------- */
    var rev = null;
    var revEl = box.querySelector('.at-rev') || (hero ? box.appendChild(Object.assign(document.createElement('div'), { hidden: true, className: 'at-rev-dummy' })) : null);
    function seedTimes() {
      var S = SEEDS.map(function (s) { var L = s[0] * rad, P = s[1] * rad; return [Math.cos(P) * Math.cos(L), Math.cos(P) * Math.sin(L), Math.sin(P), s[2]]; });
      var ta = new Float32Array(LAND.length);
      for (var i = 0; i < LAND.length; i++) {
        var L = LAND[i][0], P = LAND[i][1], x = Math.cos(P) * Math.cos(L), y = Math.cos(P) * Math.sin(L), z = Math.sin(P), best = 99;
        for (var k = 0; k < S.length; k++) {
          var a = Math.acos(Math.max(-1, Math.min(1, x * S[k][0] + y * S[k][1] + z * S[k][2]))) / rad;
          var t = S[k][3] + a / 4.2;
          if (t < best) best = t;
        }
        ta[i] = Math.min(REV_END - 4, best + ((i * 7919) % 97) / 97 * 0.7);
      }
      return { ta: ta, S: S };
    }
    var revShown = false;
    function revSync() {
      var on = !!revEl && until > NOW;
      if (on && !rev) { var st = seedTimes(); rev = { ta: st.ta, S: st.S, fin: null, e: 0 }; }
      if (on !== revShown) {
        revShown = on;
        revEl.hidden = !on;
        box.classList.toggle('at-revving', on);
        if (on) { sel = null; selR = null; hover = null; rev.fin = null; revEl.classList.remove('done'); }
      }
      if (rev) rev.e = Math.max(0, (until - NOW) * REV_K - 0.3);
    }
    function slerpArc(a, b, k) {
      var d = Math.acos(Math.max(-1, Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]))), s = Math.sin(d) || 1;
      var u = Math.sin((1 - k) * d) / s, v = Math.sin(k * d) / s;
      var x = u * a[0] + v * b[0], y = u * a[1] + v * b[1], z = u * a[2] + v * b[2];
      return [Math.atan2(y, x), Math.asin(Math.max(-1, Math.min(1, z)))];
    }
    function drawRev(t) {
      if (W < 2 || R0 <= 0) return;
      var e = rev.e, s = Math.max(1.1, R0 / 170 * Math.pow(Z, 0.55)), cx = V.cx, cy = V.cy;
      var end = Math.max(0, Math.min(1, (e - (REV_END - 3)) / 3));
      // the sea warms as the world turns red
      if (end > 0) {
        ctx.fillStyle = 'rgba(' + AC + ',' + (0.10 * end).toFixed(3) + ')'; ctx.beginPath(); if (flat) ctx.rect(0, 0, W, H); else ctx.arc(cx, cy, R, 0, 7); ctx.fill();
      }
      for (var i = 0; i < LAND.length; i++) {
        var p = pr(LAND[i][0], LAND[i][1]);
        if (p[2] <= 0) continue;
        var dt = e - rev.ta[i];
        if (dt < 0) { ctx.fillStyle = 'rgba(' + AC + ',' + (hero ? 0.22 + 0.4 * p[2] : 0.08 + 0.14 * p[2]).toFixed(2) + ')'; hex(p[0], p[1], s * 0.8); }
        else if (dt < 0.7) { ctx.fillStyle = 'rgba(255,244,230,' + (0.5 + 0.5 * p[2]).toFixed(2) + ')'; hex(p[0], p[1], s * (1.5 - dt * 0.6)); }
        else { ctx.fillStyle = 'rgba(255,' + Math.round(42 + 40 * end) + ',' + Math.round(42 + 10 * end) + ',' + (0.55 + 0.45 * p[2]).toFixed(2) + ')'; hex(p[0], p[1], s * 1.08); }
      }
      // links between the risen cities
      ctx.lineWidth = 1.4;
      LINKS.forEach(function (l, n) {
        var a = rev.S[l[0]], b = rev.S[l[1]], st = Math.max(a[3], b[3]) + 1.2 + (n % 5) * 0.25;
        var k = Math.max(0, Math.min(1, (e - st) / 2.4));
        if (k <= 0) return;
        ctx.strokeStyle = 'rgba(242,193,78,' + (0.75 - 0.35 * end).toFixed(2) + ')';
        ctx.beginPath();
        var on = false, px0 = 0;
        for (var m = 0; m <= 40 * k; m++) {
          var g = slerpArc(a, b, m / 40), p = pr(g[0], g[1]);
          if (p[2] > 0.02 && !(flat && on && Math.abs(p[0] - px0) > W / 2)) { px0 = p[0]; var lift = flat ? 1 : 1 + 0.06 * Math.sin(Math.PI * m / 40); var x = cx + (p[0] - cx) * lift, y = cy + (p[1] - cy) * lift; if (on) ctx.lineTo(x, y); else ctx.moveTo(x, y); on = true; } else on = false;
        }
        ctx.stroke();
      });
      // the first sparks
      rev.S.forEach(function (sd) {
        var dt = e - sd[3]; if (dt < 0) return;
        var L = Math.atan2(sd[1], sd[0]), P = Math.asin(sd[2]), p = pr(L, P);
        if (p[2] <= 0.05) return;
        ctx.fillStyle = '#FFF4E6'; ctx.beginPath(); ctx.arc(p[0], p[1], 3.2, 0, 7); ctx.fill();
        var ph = (dt % 2.2) / 2.2;
        ctx.strokeStyle = 'rgba(255,244,230,' + (0.8 * (1 - ph)).toFixed(2) + ')'; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.arc(p[0], p[1], 4 + ph * 26, 0, 7); ctx.stroke();
      });
      if (end > 0 && !flat) {
        var gl = ctx.createRadialGradient(cx, cy, R * 0.82, cx, cy, R + 5);
        gl.addColorStop(0, 'rgba(' + AC + ',0)'); gl.addColorStop(1, 'rgba(' + AC + ',' + (0.6 * end).toFixed(2) + ')');
        ctx.fillStyle = gl; ctx.beginPath(); ctx.arc(cx, cy, R + 5, 0, 7); ctx.fill();
        ctx.strokeStyle = 'rgba(255,120,90,' + (0.9 * end).toFixed(2) + ')'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(cx, cy, R + 1, 0, 7); ctx.stroke();
      }
      // the closing title
      var fin = e >= REV_END;
      if (fin !== rev.fin) { rev.fin = fin; revEl.classList.toggle('done', fin); }
    }

    /* ---------- the ordinary globe ---------- */
    function draw(t) {
      if (W < 2 || R0 <= 0) return;   // hidden (another theme shows a different page): nothing to draw
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      view();
      var cx = V.cx, cy = V.cy;
      ctx.save();
      if (flat) {
        ctx.fillStyle = 'rgba(' + AC + ',0.035)'; ctx.fillRect(0, 0, W, H);
        ctx.strokeStyle = 'rgba(' + AC + ',0.12)'; ctx.lineWidth = 1; ctx.beginPath();
        for (var gl = -180; gl <= 180; gl += 30) { var gx = pr(gl * rad, 0)[0]; ctx.moveTo(gx, 0); ctx.lineTo(gx, H); }
        for (var gp = -60; gp <= 75; gp += 15) { var gy = pr(V.l0, gp * rad)[1]; ctx.moveTo(0, gy); ctx.lineTo(W, gy); }
        ctx.stroke();
        ctx.strokeStyle = 'rgba(' + AC + ',0.5)'; ctx.strokeRect(0.5, 0.5, W - 1, H - 1);
      } else {
      if (Z > 1.01) { ctx.beginPath(); ctx.arc(cx, cy, R0 + 4, 0, 7); ctx.clip(); }
      var g = ctx.createRadialGradient(cx - R * 0.3, cy - R * 0.3, R * 0.1, cx, cy, R);
      g.addColorStop(0, hero ? 'rgba(' + AC + ',0.05)' : 'rgba(' + AC + ',0.10)'); g.addColorStop(1, 'rgba(' + AC + ',0.01)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 7); ctx.fill();
      ctx.strokeStyle = 'rgba(' + AC + ',0.55)'; ctx.lineWidth = 1.2; ctx.stroke();
      ctx.beginPath(); ctx.arc(cx, cy, R + 4, 0, 7); ctx.strokeStyle = 'rgba(' + AC + ',0.25)'; ctx.stroke();
      }
      if (revShown) { drawRev(t); ctx.restore(); return; }
      var s = Math.max(1.1, R0 / 170 * Math.pow(Z, 0.55));
      var act = activeParts();
      hide.fill(0);
      act.forEach(function (a) { a[1].b.forEach(function (i) { hide[i] = 1; }); });
      for (var i = 0; i < LAND.length; i++) {
        if (hide[i]) continue;
        var p = pr(LAND[i][0], LAND[i][1]);
        if (p[2] <= 0) continue;
        ctx.fillStyle = 'rgba(' + AC + ',' + (0.2 + 0.6 * p[2]).toFixed(2) + ')';
        hex(p[0], p[1], s * (0.75 + 0.35 * p[2]));
      }
      // territories
      var fs = s * 0.62;
      act.forEach(function (a) {
        var r = a[0], on = selR === r;
        ctx.fillStyle = r.c;
        a[1].P.forEach(function (q) {
          var p = pr(q[0], q[1]);
          if (p[2] <= 0) return;
          ctx.globalAlpha = (on ? 0.55 : 0.3) + (on ? 0.45 : 0.6) * p[2];
          hex(p[0], p[1], fs * (0.8 + 0.3 * p[2]) * (on ? 1.15 : 1));
        });
      });
      ctx.globalAlpha = 1;
      // journeys: the main places each writer lived, drawn up to the year shown
      if (!mini && show.trav && journeys.length) {
        ctx.lineWidth = 1.6; ctx.font = '11px Monogrid, ui-monospace, monospace';
        journeys.forEach(function (jn) {
          var st = jn.s, last = null;
          if (st[0][0] > until) return;
          ctx.strokeStyle = jn.c; ctx.fillStyle = jn.c;
          for (var k = 0; k < st.length - 1; k++) {
            if (st[k + 1][0] > until) break;
            var a = st[k], b = st[k + 1], pen = false;
            ctx.beginPath();
            for (var q = 0; q <= 16; q++) {
              var f = q / 16, la = a[2] + (b[2] - a[2]) * f, lo = a[3] + (b[3] - a[3]) * f;
              var p = pr(lo * rad, la * rad);
              if (p[2] <= 0) { pen = false; continue; }
              ctx.globalAlpha = 0.25 + 0.6 * p[2];
              if (pen) ctx.lineTo(p[0], p[1]); else { ctx.moveTo(p[0], p[1]); pen = true; }
            }
            ctx.stroke();
          }
          for (var k2 = 0; k2 < st.length && st[k2][0] <= until; k2++) last = st[k2];
          if (!last) return;
          var pp = pr(last[3] * rad, last[2] * rad);
          if (pp[2] <= 0.15) return;
          ctx.globalAlpha = 1;
          ctx.beginPath(); ctx.arc(pp[0], pp[1], 3.2, 0, 7); ctx.fill();
          if (Z > 1.6 || flat) ctx.fillText(jn.n.split(' ').pop(), pp[0] + 6, pp[1] - 5);
        });
        ctx.globalAlpha = 1;
      }
      if (!mini && act.length) {
        ctx.font = '700 11px Archivo, sans-serif'; ctx.textAlign = 'center';
        var done = {}, boxes2 = [];
        act.map(function (a) { return a[0]; }).sort(function (a, b) { return (b === selR) - (a === selR) || b.parts[0].p.length - a.parts[0].p.length; }).forEach(function (r) {
          if (done[r.id]) return; done[r.id] = 1;
          var n = r.parts.reduce(function (m, q) { return m + q.p.length; }, 0);
          if (n < 40 && selR !== r) return;
          var p = pr(r.lon * rad, r.lat * rad); if (p[2] < 0.5) return;
          var label = r.n.toUpperCase(), w = ctx.measureText(label).width + 10;
          var bx = [p[0] - w / 2, p[1] - 9, w, 15];
          if (bx[0] < 4 || bx[0] + w > W - 4) return;
          if (boxes2.some(function (o) { return bx[0] < o[0] + o[2] && o[0] < bx[0] + bx[2] && bx[1] < o[1] + o[3] + 3 && o[1] < bx[1] + bx[3] + 3; })) return;
          boxes2.push(bx);
          ctx.globalAlpha = Math.min(1, (p[2] - 0.5) * 4);
          ctx.fillStyle = 'rgba(0,0,0,0.75)'; ctx.fillRect(bx[0], bx[1], bx[2], bx[3]);
          ctx.fillStyle = r.c; ctx.fillText(label, p[0], p[1] + 2);
        });
        ctx.globalAlpha = 1; ctx.textAlign = 'start';
      }
      // marks, gathered into numbered clusters where they crowd together
      proj = []; clusters = [];
      var pulse = (Math.sin(t / 420) + 1) / 2, visible = [];
      items.forEach(function (it) {
        if (!show[it.k] || it.y > until) return;
        var p = pr(it.L, it.P);
        if (p[2] <= 0.02) return;
        visible.push({ x: p[0], y: p[1], cc: p[2], it: it });
      });
      var cell = 30, grid = {}, single = visible;
      if (!mini && Z < 5.5) {
        visible.forEach(function (v) { var k = Math.floor(v.x / cell) + ',' + Math.floor(v.y / cell); (grid[k] = grid[k] || []).push(v); });
        single = [];
        Object.keys(grid).forEach(function (k) {
          var g = grid[k], spread = g.some(function (v) { return Math.abs(v.it.lat - g[0].it.lat) > 1.2 || Math.abs(v.it.lon - g[0].it.lon) > 1.2; });
          if (g.length >= 5 && spread && !g.some(function (v) { return sel && sel.indexOf(v.it) >= 0; })) {
            var cx2 = 0, cy2 = 0, la = 0, lo = 0, cc2 = 0;
            g.forEach(function (v) { cx2 += v.x; cy2 += v.y; la += v.it.lat; lo += v.it.lon; cc2 += v.cc; });
            clusters.push({ x: cx2 / g.length, y: cy2 / g.length, lat: la / g.length, lon: lo / g.length, cc: cc2 / g.length, items: g.map(function (v) { return v.it; }) });
          } else single = single.concat(g);
        });
      }
      clusters.forEach(function (c) {
        var r = 11 + Math.min(12, Math.sqrt(c.items.length) * 2.2);
        ctx.globalAlpha = 0.45 + 0.55 * c.cc;
        ctx.fillStyle = 'rgba(10,4,4,0.88)'; ctx.beginPath(); ctx.arc(c.x, c.y, r, 0, 7); ctx.fill();
        ctx.strokeStyle = '#F2C14E'; ctx.lineWidth = 2; ctx.stroke();
        ctx.strokeStyle = 'rgba(242,193,78,' + (0.5 * (1 - pulse)).toFixed(2) + ')'; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(c.x, c.y, r + 3 + pulse * 6, 0, 7); ctx.stroke();
        ctx.fillStyle = '#FFFFFF'; ctx.font = '700 13px Archivo, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText(String(c.items.length), c.x, c.y + 1); ctx.textAlign = 'start'; ctx.textBaseline = 'alphabetic';
        ctx.globalAlpha = 1;
      });
      single.forEach(function (v) {
        var it = v.it, x = v.x, y = v.y, cc = v.cc;
        proj.push({ x: x, y: y, it: it });
        var col = it.c || CAT[it.k].c, on = sel && sel.indexOf(it) >= 0, hv = hover === it;
        ctx.globalAlpha = 0.35 + 0.65 * cc;
        if (it.k === 'event') { ctx.fillStyle = col; ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI / 4); var z = on || hv ? 6 : 4; ctx.fillRect(-z, -z, z * 2, z * 2); ctx.restore(); }
        else if (it.k === 'war') { var w = on || hv ? 6 : 4.5; ctx.strokeStyle = col; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(x - w, y - w); ctx.lineTo(x + w, y + w); ctx.moveTo(x + w, y - w); ctx.lineTo(x - w, y + w); ctx.stroke(); }
        else if (it.k === 'party') { ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.strokeRect(x - 4.5, y - 4.5, 9, 9); }
        else { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, on || hv ? 5 : 3.4, 0, 7); ctx.fill(); }
        if (on || (it.k === 'event' && !mini && it.y >= until - 12)) {
          ctx.strokeStyle = col; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(x, y, 8 + pulse * (on ? 10 : 5), 0, 7);
          ctx.globalAlpha = (0.35 + 0.65 * cc) * (1 - pulse * 0.8); ctx.stroke();
        }
        ctx.globalAlpha = 1;
      });
      if (hover && !mini) {
        var hp = proj.filter(function (p) { return p.it === hover; })[0];
        if (hp) {
          var label = hover.y + ' · ' + hover.t;
          ctx.font = '600 13px Archivo, sans-serif';
          var w = ctx.measureText(label).width + 16, lx = Math.min(W - w - 4, Math.max(4, hp.x + 12)), ly = Math.max(4, hp.y - 30);
          ctx.fillStyle = 'rgba(0,0,0,0.9)'; ctx.fillRect(lx, ly, w, 22);
          ctx.strokeStyle = hover.c || CAT[hover.k].c; ctx.strokeRect(lx + 0.5, ly + 0.5, w - 1, 21);
          ctx.fillStyle = '#FF2A2A'; ctx.fillText(label, lx + 8, ly + 15);
        }
      }
      ctx.restore();
      if (Z > 1.01 && !flat) { ctx.beginPath(); ctx.arc(cx, cy, R0 + 4, 0, 7); ctx.strokeStyle = 'rgba(' + AC + ',0.6)'; ctx.lineWidth = 1.5; ctx.stroke(); }
    }
    function near(x, y, r) {
      return proj.filter(function (p) { var dx = p.x - x, dy = p.y - y; return dx * dx + dy * dy < r * r; })
        .sort(function (a, b) { return (a.x - x) * (a.x - x) + (a.y - y) * (a.y - y) - ((b.x - x) * (b.x - x) + (b.y - y) * (b.y - y)); });
    }
    function regionAt(x, y) {
      view();
      var best = null, bd = 12 * 12;
      activeParts().forEach(function (a) {
        a[1].P.forEach(function (q) {
          var p = pr(q[0], q[1]); if (p[2] <= 0) return;
          var d = (p[0] - x) * (p[0] - x) + (p[1] - y) * (p[1] - y);
          if (d < bd) { bd = d; best = a[0]; }
        });
      });
      return best;
    }
    var panel = box.querySelector('.at-panel');
    var panelHome = panel ? panel.innerHTML : '';
    function card(it) {
      var tag = it.k === 'person' ? (it.tg || 'Person') : CAT[it.k].n.replace(/s$/, '');
      return '<li style="--c: ' + (it.c || CAT[it.k].c) + '"><span class="at-y">' + esc(it.y) + '</span><div><b>' + (it.u ? '<a href="' + esc(it.u) + '">' + esc(it.t) + '</a>' : esc(it.t)) + '</b>' +
        '<small>' + esc(tag) + ' · ' + esc(it.p) + '</small>' + (it.d ? '<p>' + esc(it.d) + '</p>' : '') + '</div></li>';
    }
    function yrs(r) { return r.y0 + (r.y1 >= NOW ? '–today' : r.y1 > r.y0 ? '–' + r.y1 : ''); }
    function pick(list, place) {
      sel = list; selR = null;
      if (!panel) { if (mini && list.length) location.href = '/atlas/#' + encodeURIComponent(list[0].id); return; }
      panel.innerHTML = '<p class="lb at-ph">' + esc(place) + ' · ' + list.length + '</p><ul class="at-list">' + list.map(card).join('') + '</ul>';
    }
    function pickRegion(r) {
      sel = null; selR = r;
      if (!panel) { if (mini) location.href = '/atlas/#' + encodeURIComponent('t-' + r.id); return; }
      panel.innerHTML = '<p class="lb at-ph" style="color: ' + r.c + '">Territory · ' + esc(yrs(r)) + '</p><ul class="at-list"><li style="--c: ' + r.c + '"><span class="at-y">' + r.y0 + '</span><div><b>' + esc(r.n) + '</b><small>' + esc(yrs(r)) + '</small><p>' + esc(r.d) + '</p></div></li></ul>';
    }
    function turnTo(lat, lon) {
      var tl = lon, tp = Math.max(-60, Math.min(70, lat));
      var sl = lam, sp = phi, t0 = performance.now();
      var d = ((tl - sl + 540) % 360) - 180;
      vel = 0;
      (function step(n) {
        var k = Math.min(1, (n - t0) / 700), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        lam = sl + d * e; phi = sp + (tp - sp) * e;
        if (k < 1) requestAnimationFrame(step);
      })(t0);
    }
    function setYear(y) {
      until = y;
      if (yr) { yr.value = Math.round(y); var tlb = yr.closest('.at-year'); if (tlb) tlb.style.setProperty('--p', ((y - +yr.min) / (+yr.max - +yr.min)).toFixed(4)); }
      if (yout) {
        var e = (y - NOW) * REV_K;
        yout.textContent = y <= NOW - 0.5 ? String(Math.floor(y)) : y <= NOW ? 'Today' : e < REV_END ? 'Tomorrow' : 'Year I';
      }
      revSync();
    }
    function goTo(it) {
      if (revShown || it.y > until) setYear(NOW);
      turnTo(it.lat, it.lon);
      var here = items.filter(function (x) { return Math.abs(x.lat - it.lat) < 0.8 && Math.abs(x.lon - it.lon) < 0.8 && show[x.k] && x.y <= until; });
      pick(here.length ? here : [it], it.p);
    }
    function goRegion(r) {
      if (!(until >= r.y0 && until <= r.y1)) setYear(r.y1 >= NOW ? NOW : r.y0 + Math.floor((r.y1 - r.y0) / 2));
      show.terr = true;
      turnTo(r.lat, r.lon);
      pickRegion(r);
    }
    function startRev() { setYear(NOW); startPlay(NOW); }
    box.atlasGo = function (id) {
      if (id === 'revolution') { startRev(); return; }
      if (id.indexOf('tour-') === 0) { var tt = (tours || []).filter(function (x) { return 'tour-' + x.id === id; })[0]; if (tt) { setTimeout(function () { startTour(tt); }, 0); } return; }
      if (id.indexOf('t-') === 0) { var r = regions.filter(function (x) { return 't-' + x.id === id; })[0]; if (r) goRegion(r); return; }
      var it = items.filter(function (x) { return x.id === id; })[0]; if (it) goTo(it);
    };
    /* turning, zooming (wheel, pinch or the buttons) and tapping */
    function zoomTo(z) { Z = Math.max(1, Math.min(6, z)); var zo = box.querySelector('[data-zoom-out]'); if (zo) zo.disabled = Z <= 1.01; var zl = box.querySelector('[data-zoom-level]'); if (zl) zl.textContent = Z.toFixed(1) + '×'; }
    function pinchDist() { var a = Object.keys(pts).map(function (k) { return pts[k]; }); return a.length < 2 ? 0 : Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y); }
    cv.addEventListener('pointerdown', function (e) {
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      cv.setPointerCapture(e.pointerId);
      if (Object.keys(pts).length === 2 && !mini) { drag = null; pinch = { d: pinchDist(), z: Z }; return; }
      drag = { x: e.clientX, y: e.clientY, l: lam, p: phi, moved: 0 }; if (!revShown) vel = 0;
    });
    var pinch = null;
    cv.addEventListener('pointermove', function (e) {
      var r = cv.getBoundingClientRect();
      if (pts[e.pointerId]) pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (pinch) { var d = pinchDist(); if (d && pinch.d) zoomTo(pinch.z * d / pinch.d); return; }
      if (drag) {
        var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
        drag.moved = Math.max(drag.moved, Math.abs(dx) + Math.abs(dy));
        var nl = flat ? drag.l - dx / V.k / rad : drag.l - dx * 0.35 * (180 / Math.PI) / R * 2.2;
        if (!revShown) vel = (nl - lam) * 0.4 / Z;
        lam = nl;
        phi = flat ? Math.max(-60, Math.min(70, drag.p + dy / V.k / rad * 0.8)) : Math.max(-80, Math.min(80, drag.p + dy * 0.35 * (180 / Math.PI) / R * 2.2));
      } else if (!revShown) {
        var n = near(e.clientX - r.left, e.clientY - r.top, 10);
        hover = n.length ? n[0].it : null;
        cv.style.cursor = hover ? 'pointer' : 'grab';
      }
    });
    function lift(e) {
      delete pts[e.pointerId];
      if (pinch) { if (Object.keys(pts).length < 2) pinch = null; drag = null; return true; }
      return false;
    }
    cv.addEventListener('pointerup', function (e) {
      if (lift(e)) return;
      var r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      if (drag && drag.moved < 6 && !revShown) {
        var cl = clusters.filter(function (c) { return (c.x - x) * (c.x - x) + (c.y - y) * (c.y - y) < 26 * 26; })[0];
        if (cl) {
          if (Z >= 4.5) pick(cl.items, cl.items.length + ' marks');
          else { turnTo(cl.lat, cl.lon); zoomTo(Math.min(6, Z * 2.4)); hover = null; }
          drag = null; return;
        }
        var n = near(x, y, 14);
        if (n.length) {
          var f = n[0].it, here = n.map(function (p) { return p.it; }).filter(function (it) { return Math.abs(it.lat - f.lat) < 1.2 && Math.abs(it.lon - f.lon) < 1.2; });
          pick(here, f.p);
        } else {
          var rg = regionAt(x, y);
          if (rg) pickRegion(rg);
        }
      }
      if (drag && reduce) vel = 0;
      drag = null;
    });
    cv.addEventListener('pointercancel', function (e) { lift(e); drag = null; });
    cv.addEventListener('pointerleave', function () { hover = null; });
    if (!mini) {
      cv.addEventListener('wheel', function (e) { e.preventDefault(); zoomTo(Z * Math.exp(-e.deltaY * (e.deltaMode ? 0.05 : 0.0018))); }, { passive: false });
      cv.addEventListener('dblclick', function () { zoomTo(Z < 2 ? 3 : 1); });
    }
    Array.prototype.forEach.call(box.querySelectorAll('[data-zoom-in]'), function (b) { b.addEventListener('click', function () { zoomTo(Z * 1.6); }); });
    Array.prototype.forEach.call(box.querySelectorAll('[data-zoom-out]'), function (b) { b.addEventListener('click', function () { zoomTo(Z / 1.6); }); });
    zoomTo(1);
    var views = box.querySelectorAll('[data-view]');
    function setView(f, keep) {
      flat = f;
      globe.classList.toggle('flat', f);
      Array.prototype.forEach.call(views, function (b) { b.setAttribute('aria-pressed', (b.getAttribute('data-view') === 'map') === f ? 'true' : 'false'); });
      if (f && Math.abs(phi) > 50) phi = 30;
      if (!keep) { try { localStorage.setItem('tia-atlas-view', f ? 'map' : 'globe'); } catch (e) {} }
      size();
    }
    Array.prototype.forEach.call(views, function (b) { b.addEventListener('click', function () { setView(b.getAttribute('data-view') === 'map'); }); });
    if (views.length) { var sv = null; try { sv = localStorage.getItem('tia-atlas-view'); } catch (e) {} if (sv === 'map') setView(true, true); }
    // filters, the year, playing the years into the imagined future
    Array.prototype.forEach.call(box.querySelectorAll('[data-k]'), function (b) {
      b.addEventListener('click', function () {
        var k = b.getAttribute('data-k'); show[k] = !show[k];
        b.setAttribute('aria-pressed', show[k] ? 'true' : 'false'); b.classList.toggle('on', show[k]);
      });
    });
    var yr = box.querySelector('.at-year input'), yout = box.querySelector('.at-year output'), play = box.querySelector('[data-play]'), playing = null;
    var MAXY = yr ? +yr.max : NOW;
    function stopPlay() { playing = null; if (play) { play.setAttribute('aria-pressed', 'false'); play.querySelector('span').textContent = 'Play the years'; } }
    function startPlay(from) {
      setYear(from);
      playing = { last: performance.now() };
      if (play) { play.setAttribute('aria-pressed', 'true'); play.querySelector('span').textContent = 'Pause'; }
    }
    if (yr) yr.addEventListener('input', function () { stopPlay(); setYear(+yr.value); });
    if (play) play.addEventListener('click', function () {
      if (playing) { stopPlay(); return; }
      startPlay(until >= MAXY - 0.5 ? +yr.min : until);
    });
    Array.prototype.forEach.call(box.querySelectorAll('[data-rev-close]'), function (b) { b.addEventListener('click', function () { stopPlay(); setYear(NOW); }); });
    Array.prototype.forEach.call(box.querySelectorAll('[data-rev-again]'), function (b) { b.addEventListener('click', startRev); });
    var list = box.querySelector('[data-at-list]');
    if (list) {
      list.innerHTML = items.filter(function (i) { return i.k !== 'person'; }).sort(function (a, b) { return a.y - b.y; }).map(function (it) {
        return '<li style="--c: ' + (it.c || CAT[it.k].c) + '"><button type="button" data-id="' + esc(it.id) + '"><span class="at-y">' + it.y + '</span><span>' + esc(it.t) + '</span><small>' + esc(it.p) + '</small></button></li>';
      }).join('');
      list.addEventListener('click', function (e) {
        var b = e.target.closest('[data-id]'); if (!b) return;
        box.atlasGo(b.getAttribute('data-id')); globe.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' });
      });
    }
    var tl = box.querySelector('[data-at-terr]');
    if (tl) {
      tl.innerHTML = regions.slice().sort(function (a, b) { return a.y0 - b.y0; }).map(function (r) {
        return '<li style="--c: ' + r.c + '"><button type="button" data-id="t-' + esc(r.id) + '"><span class="at-y">' + r.y0 + '</span><span>' + esc(r.n) + '</span><small>' + esc(yrs(r)) + '</small></button></li>';
      }).join('');
      tl.addEventListener('click', function (e) {
        var b = e.target.closest('[data-id]'); if (!b) return;
        box.atlasGo(b.getAttribute('data-id')); globe.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' });
      });
    }
    var q = box.querySelector('[data-at-search]'), res = box.querySelector('[data-at-results]');
    if (q && res) {
      var fold = function (t) { return String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); };
      var pool = items.map(function (it) { return { id: it.id, y: it.y, t: it.t, s: fold(it.t + ' ' + it.p + ' ' + (it.tg || '') + ' ' + it.y), c: it.c || CAT[it.k].c, tag: it.k === 'person' ? 'Person' : CAT[it.k].n.replace(/s$/, '') }; })
        .concat(regions.map(function (r) { return { id: 't-' + r.id, y: r.y0, t: r.n, s: fold(r.n + ' ' + r.y0 + ' ' + r.d), c: r.c, tag: 'Territory' }; }));
      var run = function () {
        var v = fold(q.value.trim());
        if (v.length < 2) { res.hidden = true; return; }
        var words = v.split(/\s+/);
        var hits = pool.filter(function (h) { return words.every(function (w) { return h.s.indexOf(w) >= 0; }); })
          .sort(function (a, b) { return (fold(b.t).indexOf(words[0]) === 0) - (fold(a.t).indexOf(words[0]) === 0) || a.y - b.y; }).slice(0, 30);
        res.innerHTML = hits.length ? hits.map(function (h) { return '<li><button type="button" data-id="' + esc(h.id) + '" style="--c: ' + h.c + '"><span class="at-y">' + h.y + '</span><span>' + esc(h.t) + '</span><small>' + h.tag + '</small></button></li>'; }).join('') : '<li class="none">Nothing found</li>';
        res.hidden = false;
      };
      q.addEventListener('input', run);
      q.addEventListener('focus', run);
      q.addEventListener('keydown', function (e) { if (e.key === 'Escape') { res.hidden = true; } if (e.key === 'Enter') { var f = res.querySelector('[data-id]'); if (f) f.click(); } });
      res.addEventListener('click', function (e) { var b = e.target.closest('[data-id]'); if (!b) return; res.hidden = true; box.atlasGo(b.getAttribute('data-id')); globe.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' }); });
      document.addEventListener('click', function (e) { if (!e.target.closest('.at-search')) res.hidden = true; });
    }
    /* guided tours: each stop sets the year, turns the globe and opens the mark */
    var tb = box.querySelector('[data-tours] ul'), tour = null;
    function tourStop(k) {
      tour.k = k;
      var it = items.filter(function (x) { return x.id === tour.t.stops[k]; })[0];
      if (!it) return;
      if (revShown) setYear(NOW);
      setYear(it.y); show[it.k] = true; sel = [it]; selR = null;
      turnTo(it.lat, it.lon); zoomTo(Math.max(Z, 1.8));
      if (!panel) return;
      var dots = tour.t.stops.map(function (_, i) { return '<i class="' + (i <= k ? 'on' : '') + '"></i>'; }).join('');
      panel.innerHTML = '<p class="lb at-ph">Guided tour · stop ' + (k + 1) + ' of ' + tour.t.stops.length + '</p>' +
        '<p class="at-tour-h">' + esc(tour.t.n) + '</p>' + (k === 0 ? '<p class="at-tour-i">' + esc(tour.t.intro) + '</p>' : '') +
        '<ul class="at-list">' + card(it) + '</ul><div class="at-tour-dots">' + dots + '</div>' +
        '<div class="at-tour-nav"><button type="button" data-tp' + (k ? '' : ' disabled') + '>← Back</button>' +
        (k < tour.t.stops.length - 1 ? '<button type="button" class="next" data-tn>Next stop →</button>' : '<button type="button" data-tx>End the tour</button>') + '</div>';
    }
    function startTour(t) {
      tour = { t: t, k: 0 }; vel = 0;
      Array.prototype.forEach.call(tb.querySelectorAll('button'), function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-tour') === t.id ? 'true' : 'false'); });
      tourStop(0);
    }
    if (tb && tours && tours.length) {
      tb.innerHTML = tours.map(function (t) { return '<li><button type="button" data-tour="' + esc(t.id) + '" aria-pressed="false">' + esc(t.n) + '<span>' + t.stops.length + ' stops</span></button></li>'; }).join('') +
        '<li><button type="button" data-rev-tour>The world revolution, imagined<span>→ Year I</span></button></li>';
      tb.addEventListener('click', function (e) {
        var b = e.target.closest('button'); if (!b) return;
        if (b.hasAttribute('data-rev-tour')) { startRev(); globe.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' }); return; }
        var t = tours.filter(function (x) { return x.id === b.getAttribute('data-tour'); })[0];
        if (t) { startTour(t); globe.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' }); }
      });
      if (panel) panel.addEventListener('click', function (e) {
        if (!tour) return;
        if (e.target.closest('[data-tn]')) tourStop(tour.k + 1);
        else if (e.target.closest('[data-tp]')) tourStop(Math.max(0, tour.k - 1));
        else if (e.target.closest('[data-tx]')) { tour = null; sel = null; panel.innerHTML = panelHome; Array.prototype.forEach.call(tb.querySelectorAll('button'), function (b) { b.setAttribute('aria-pressed', 'false'); }); }
      });
    } else if (tb) tb.parentNode.hidden = true;
    var vis = true;
    if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { vis = en[0].isIntersecting; }).observe(box);
    var heroT0 = performance.now() - 1200, HERO_LOOP = REV_END + 7;
    if (hero) { lam = 100; phi = 22; }
    function loop(t) {
      if (hero && vis) { var he = ((t - heroT0) / 1000) % HERO_LOOP; if (!reduce) setYear(NOW + 0.02 + Math.min(he, REV_END + 2) / REV_K); else if (until <= NOW) setYear(NOW + 44); }
      if (playing) {
        var dt = Math.min(0.1, (t - playing.last) / 1000); playing.last = t;
        var y = until + dt * (until < NOW ? 7 : until < NOW + 0.6 ? 0.5 : 1 / REV_K);
        if (reduce && y > NOW) y = MAXY;
        if (y >= MAXY) { setYear(MAXY); stopPlay(); } else setYear(y);
      }
      if (vis) {
        if (!drag) {
          lam += vel || 0;
          var want = flat ? (revShown ? 0.08 : 0) : (revShown ? 0.32 : 0.06) / Math.sqrt(Z);
          if (flat && !revShown) vel *= 0.92;
          else if (!reduce && Math.abs(vel) < want) vel += (want - vel) * 0.01;
        }
        draw(t);
      }
      requestAnimationFrame(loop);
    }
    size();
    addEventListener('resize', size);
    if (location.hash && !mini) { var id = decodeURIComponent(location.hash.slice(1)); setTimeout(function () { box.atlasGo(id); if (id === 'revolution') globe.scrollIntoView({ block: 'center' }); }, 150); }
    requestAnimationFrame(loop);
  }
})();
