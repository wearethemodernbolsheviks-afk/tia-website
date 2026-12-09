/* Figures that move: small physical pictures of an argument, drawn in thin lines.
   hourglass: the working day, paid and unpaid (calculators) · mole: "well grubbed, old mole" (timeline)
   boil: quantity into quality (uprisings) · metronome: struggles falling into step (strikes)
   Each pauses when off screen, and draws one still frame for people who ask for less motion. */
(function () {
  'use strict';
  var STILL = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var INK = '241,238,234', RED = '255,42,42';
  function rgba(c, a) { return 'rgba(' + c + ',' + a + ')'; }

  function stage(fig, draw) {
    var cv = fig.querySelector('canvas'), ctx = cv.getContext('2d'), W = 0, H = 0, dpr = 1, run = true, t0 = null, last = 0, st = {};
    function size() { var r = cv.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; cv.width = W * dpr; cv.height = H * dpr; st.resized = true; }
    function frame(now) {
      if (!run) return;
      if (t0 === null) t0 = now;
      var t = STILL ? (fig.getAttribute('data-still') || 8) * 1 : (now - t0) / 1000, dt = Math.min(0.05, (now - (last || now)) / 1000); last = now;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      ctx.font = '11px Monogrid, ui-monospace, monospace'; ctx.lineWidth = 1;
      draw(ctx, W, H, t, STILL ? 0.016 : dt, st);
      if (!STILL) requestAnimationFrame(frame);
    }
    size(); addEventListener('resize', size);
    if ('IntersectionObserver' in window && !STILL) new IntersectionObserver(function (es) { var v = es[0].isIntersecting; if (v && !run) { run = true; last = 0; requestAnimationFrame(frame); } else if (!v) run = false; }).observe(cv);
    document.addEventListener('visibilitychange', function () { if (document.hidden) run = false; else if (!STILL && !run) { run = true; last = 0; requestAnimationFrame(frame); } });
    requestAnimationFrame(frame);
  }
  function text(ctx, s, x, y, c, align) { ctx.fillStyle = c || rgba(INK, 0.7); ctx.textAlign = align || 'left'; ctx.fillText(s, x, y); ctx.textAlign = 'left'; }
  function hm(h) { var m = Math.round(h * 60); return Math.floor(m / 60) + 'h ' + String(m % 60).padStart(2, '0') + 'm'; }

  /* ---------- the working day as an hourglass: the sand that falls after your wage is covered is unpaid ---------- */
  var FIGS = {};
  FIGS.hourglass = function (fig) {
    function inputs() {
      var g = function (id, d) { var e = document.getElementById(id); var v = e ? parseFloat(e.value) : NaN; return isFinite(v) ? v : d; };
      var h = Math.max(1, Math.min(24, g('up-h', 8))), firm = document.querySelector('input[name="up-m"][value="firm"]');
      var p = g('up-s', 55) / 100;
      if (firm && firm.checked) {
        var va = (g('up-r', 5e7) - g('up-c', 2.5e7)) / (g('up-e', 300) * h * g('up-d', 230));
        p = va > 0 ? g('up-w', 20) / va : 1;
      }
      return { h: h, p: Math.max(0.02, Math.min(1, p)) };
    }
    var CYCLE = 9;
    stage(fig, function (ctx, W, H, t, dt, st) {
      var v = inputs(), f = STILL ? 1 : Math.min(1, (t % (CYCLE + 2)) / CYCLE);
      var nar = W < 640, GH = nar ? 270 : H, cx = nar ? W / 2 : Math.max(90, W * 0.28), hw = Math.min(nar ? W * 0.2 : W * 0.13, GH * 0.3, 90), y0 = 28, y1 = GH - 34, ym = (y0 + y1) / 2, L = ym - y0;
      // the glass
      ctx.strokeStyle = rgba(INK, 0.8); ctx.beginPath();
      ctx.moveTo(cx - hw, y0); ctx.lineTo(cx + hw, y0); ctx.lineTo(cx + 3, ym); ctx.lineTo(cx + hw, y1); ctx.lineTo(cx - hw, y1); ctx.lineTo(cx - 3, ym); ctx.closePath(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(cx - hw - 10, y0); ctx.lineTo(cx + hw + 10, y0); ctx.moveTo(cx - hw - 10, y1); ctx.lineTo(cx + hw + 10, y1); ctx.stroke();
      // sand left in the top: a triangle, so its height goes as the square root of what is left
      var top = L * Math.sqrt(1 - f);
      if (top > 0.5) { ctx.fillStyle = rgba(INK, 0.55); ctx.beginPath(); ctx.moveTo(cx - hw * top / L, ym - top); ctx.lineTo(cx + hw * top / L, ym - top); ctx.lineTo(cx, ym); ctx.closePath(); ctx.fill(); }
      // sand in the bottom: white up to the point the wage is covered, red after it
      function level(q) { return ym + L * Math.sqrt(1 - q); }      // the surface when a share q of the sand has fallen
      function pile(q0, q1, c) {
        if (q1 <= q0) return; var a = level(q1), b = level(q0);
        var wa = hw * (a - ym) / L, wb = hw * (b - ym) / L;
        ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(cx - wa, a); ctx.lineTo(cx + wa, a); ctx.lineTo(cx + wb, b); ctx.lineTo(cx - wb, b); ctx.closePath(); ctx.fill();
      }
      pile(0, Math.min(f, v.p), rgba(INK, 0.55)); pile(v.p, f, rgba(RED, 0.85));
      if (f < 1) { ctx.strokeStyle = f < v.p ? rgba(INK, 0.7) : rgba(RED, 0.95); ctx.beginPath(); ctx.moveTo(cx, ym); ctx.lineTo(cx, level(f)); ctx.stroke(); }
      // the mark where the wage is covered
      var yp = level(v.p), wp = hw * (yp - ym) / L;
      ctx.setLineDash([3, 3]); ctx.strokeStyle = rgba(INK, 0.6); ctx.beginPath(); ctx.moveTo(cx - wp - 6, yp); ctx.lineTo(cx + hw + 26, yp); ctx.stroke(); ctx.setLineDash([]);
      text(ctx, nar ? 'WAGE COVERED' : 'WAGE COVERED · ' + hm(v.h * v.p), cx + hw + (nar ? 8 : 30), yp + 3);
      // the read-out
      var x = nar ? 16 : Math.min(W - 230, cx + hw + 110), oy = nar ? GH - 10 : 0, now = v.h * f;
      text(ctx, 'HOUR OF THE DAY', x, oy + 40, rgba(INK, 0.62));
      ctx.font = '30px Monogrid, ui-monospace, monospace'; text(ctx, hm(now), x, oy + 74, f < v.p ? rgba(INK, 0.95) : rgba(RED, 1)); ctx.font = '11px Monogrid, ui-monospace, monospace';
      text(ctx, f < v.p ? 'WORKING FOR YOUR WAGE' : 'WORKING FOR NOTHING', x, oy + 92, f < v.p ? rgba(INK, 0.6) : rgba(RED, 0.9));
      text(ctx, 'PAID', x, oy + 130, rgba(INK, 0.62)); text(ctx, hm(v.h * v.p), x + 70, oy + 130, rgba(INK, 0.9));
      text(ctx, 'UNPAID', x, oy + 148, rgba(INK, 0.62)); text(ctx, hm(v.h * (1 - v.p)), x + 70, oy + 148, rgba(RED, 1));
      text(ctx, 'RATE OF SURPLUS VALUE', x, oy + 166, rgba(INK, 0.62)); text(ctx, Math.round((1 - v.p) / v.p * 100) + '%', x + 160, oy + 166, rgba(INK, 0.9));
      if (!nar) text(ctx, 'Change the numbers above and the glass follows.', x, H - 40, rgba(INK, 0.6));
    });
  };

  /* ---------- the old mole: revolution works out of sight and breaks the surface ---------- */
  FIGS.mole = function (fig) {
    var EV = [[1848, 'Europe 1848'], [1871, 'Paris Commune 1871'], [1905, 'Russia 1905'], [1918, 'October and after, 1917\u201319'], [1936, 'Spain 1936'], [1968, 'May 1968']];
    var Y0 = 1840, Y1 = 2026, DUR = 22;
    stage(fig, function (ctx, W, H, t) {
      var gx0 = 30, gx1 = W - 30, gy = H * 0.55, X = function (y) { return gx0 + (y - Y0) / (Y1 - Y0) * (gx1 - gx0); };
      var yr = STILL ? Y1 : Y0 + ((t % (DUR + 7)) / DUR) * (Y1 - Y0); if (yr > Y1) yr = Y1;
      // the ground, ticked every 20 years
      ctx.strokeStyle = rgba(INK, 0.7); ctx.beginPath(); ctx.moveTo(gx0, gy); ctx.lineTo(gx1, gy); ctx.stroke();
      for (var y = 1840; y <= 2020; y += 20) { ctx.strokeStyle = rgba(INK, 0.6); ctx.beginPath(); ctx.moveTo(X(y), gy); ctx.lineTo(X(y), gy + 5); ctx.stroke(); text(ctx, String(y), X(y), gy + 18, rgba(INK, 0.6), 'center'); }
      // the tunnel: deep between risings, at the surface and above it at each one
      function depth(y) {
        var d = 1;
        for (var i = 0; i < EV.length; i++) { var k = Math.abs(y - EV[i][0]); if (k < 7) d = Math.min(d, -0.15 + k / 7 * 1.15); }
        return d;
      }
      var deep = H * 0.28;
      ctx.lineWidth = 1.3; ctx.beginPath();
      for (var y = Y0; y <= yr; y += 0.25) {
        var d = depth(y) + Math.sin(y * 0.45) * 0.05, py = gy + (d > 0 ? d * deep : d * H * 0.36);
        if (y === Y0) ctx.moveTo(X(y), py); else ctx.lineTo(X(y), py);
      }
      ctx.strokeStyle = rgba(INK, 0.55); ctx.stroke(); ctx.lineWidth = 1;
      // where it broke through: a red stroke above the ground, and the name
      EV.forEach(function (e, i) {
        if (yr < e[0]) return;
        var x = X(e[0]), up = H * (0.22 + (i % 3) * 0.08);
        ctx.strokeStyle = rgba(RED, 0.95); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x, gy); ctx.lineTo(x, gy - up); ctx.stroke(); ctx.lineWidth = 1;
        ctx.fillStyle = rgba(RED, 1); ctx.beginPath(); ctx.arc(x, gy - up, 2.5, 0, 7); ctx.fill();
        var lab = e[1].toUpperCase(), over = x + 6 + ctx.measureText(lab).width > W - 8; text(ctx, lab, over ? x - 6 : x + 6, gy - up + 3, rgba(INK, 0.8), over ? 'right' : 'left');
      });
      // the mole itself
      var d = depth(yr) + Math.sin(yr * 0.45) * 0.05, hx = X(yr), hy = gy + (d > 0 ? d * deep : d * H * 0.36);
      ctx.fillStyle = rgba(INK, 0.95); ctx.beginPath(); ctx.arc(hx, hy, 3.2, 0, 7); ctx.fill();
      text(ctx, String(Math.floor(yr)), W - 30, 24, rgba(INK, 0.9), 'right'); text(ctx, yr >= Y1 ? 'STILL DIGGING' : '', W - 30, 38, rgba(RED, 0.9), 'right');
    });
  };



  /* ---------- chokepoints: one valve shuts and a pressure wave runs down every branch below it ---------- */
  FIGS.pressure = function (fig) {
    var CYCLE = 9;
    stage(fig, function (ctx, W, H, t) {
      // a branching network: a trunk that splits three times
      var nar = W < 640, GH = nar ? H * 0.6 : H, x0 = nar ? 20 : 40, x1 = nar ? W - 20 : Math.min(W * 0.66, W - 230), segs = [], lv = 4, cy = GH / 2;
      (function grow(x, y, d, spread, parent) {
        var nx = x + (x1 - x0) / lv; if (d >= lv) return;
        [-1, 1].forEach(function (k, j) {
          var ny = d === 0 && j === 1 ? null : y + k * spread;
          if (ny === null) return;
          var sg = { x: x, y: y, nx: nx, ny: d === 0 ? y : ny, d: d, parent: parent };
          segs.push(sg); grow(nx, sg.ny, d + 1, d === 0 ? spread : spread / 2, sg);
        });
      })(x0, cy, 0, GH * 0.24, null);
      var shut = segs[1] || segs[0];   // the valve sits where the first split begins
      var c = STILL ? 0.7 : (t % CYCLE) / CYCLE, closed = c > 0.3 && c < 0.92, front = closed ? (c - 0.3) / 0.35 : 0;
      function below(sg) { for (var p = sg; p; p = p.parent) if (p === shut) return true; return false; }
      segs.forEach(function (sg) {
        var hit = closed && below(sg), dd = sg.d - shut.d, reached = hit && front * (lv - shut.d) >= dd;
        ctx.strokeStyle = reached ? rgba(RED, 0.9) : rgba(INK, 0.55); ctx.lineWidth = reached ? 1.6 : 1;
        ctx.beginPath(); ctx.moveTo(sg.x, sg.y); ctx.lineTo(sg.nx, sg.ny); ctx.stroke();
        // the flow: dashes moving along, stopped where the wave has passed
        if (!reached) {
          var L = Math.hypot(sg.nx - sg.x, sg.ny - sg.y), off = (t * 40) % 14;
          ctx.fillStyle = rgba(INK, 0.8);
          for (var u = off; u < L; u += 14) { var q = u / L; ctx.fillRect(sg.x + (sg.nx - sg.x) * q - 1, sg.y + (sg.ny - sg.y) * q - 1, 2, 2); }
        }
      });
      // the valve
      var vx = shut.x + (shut.nx - shut.x) * 0.15, vy = shut.y + (shut.ny - shut.y) * 0.15;
      ctx.strokeStyle = closed ? rgba(RED, 1) : rgba(INK, 0.8); ctx.beginPath(); ctx.arc(vx, vy, 7, 0, 7); ctx.stroke();
      ctx.beginPath(); if (closed) { ctx.moveTo(vx - 4, vy - 4); ctx.lineTo(vx + 4, vy + 4); ctx.moveTo(vx + 4, vy - 4); ctx.lineTo(vx - 4, vy + 4); } else { ctx.moveTo(vx - 5, vy); ctx.lineTo(vx + 5, vy); } ctx.stroke();
      var x = nar ? 16 : x1 + 50, oy = nar ? GH - 10 : 0;
      text(ctx, closed ? 'ONE SECTOR STOPS' : 'PRODUCTION FLOWING', x, oy + 44, closed ? rgba(RED, 1) : rgba(INK, 0.8));
      text(ctx, closed ? 'Everything that depends on it' : 'Each pipe feeds the ones after it.', x, oy + 62, rgba(INK, 0.55));
      if (closed) text(ctx, 'stops in turn, branch by branch.', x, oy + 76, rgba(INK, 0.55));
      text(ctx, 'The map below measures how far', x, H - 58, rgba(INK, 0.6)); text(ctx, 'that wave runs, in dollars a week.', x, H - 44, rgba(INK, 0.6));
    });
  };

  /* ---------- capital: the heavy pull in the light, and the mass gathers into a few bodies ---------- */
  FIGS.gravity = function (fig) {
    var P = [], real = parseFloat(fig.getAttribute('data-top') || '0');
    function reset(W, H) { var bw = W < 640 ? W : W * 0.62, bh = W < 640 ? H * 0.62 : H; P = []; for (var i = 0; i < 140; i++) { var m = Math.pow(Math.random(), 1.6) * 2.5 + 1; P.push({ x: 30 + Math.random() * (bw - 60), y: 20 + Math.random() * (bh - 40), vx: (Math.random() - 0.5) * 6, vy: (Math.random() - 0.5) * 6, m: m }); } }
    stage(fig, function (ctx, W, H, t, dt, st) {
      if (st.resized || !P.length) { reset(W, H); st.resized = false; }
      if (STILL) { for (var s = 0; s < 2000 && !st.done; s++) step(0.03); } else if (!st.done) step(dt); else { P.forEach(function (p) { p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= 0.99; p.vy *= 0.99; }); }
      function step(h) {
        var big = P.slice().sort(function (a, b) { return b.m - a.m; }).slice(0, 8);
        P.forEach(function (p) {
          big.forEach(function (b) { if (b === p) return; var dx = b.x - p.x, dy = b.y - p.y, d2 = dx * dx + dy * dy + 60; var f = 5 * b.m / d2 / Math.sqrt(d2); p.vx += dx * f * h * 60; p.vy += dy * f * h * 60; });
          p.vx *= 0.995; p.vy *= 0.995; p.x += p.vx * h; p.y += p.vy * h;
        });
        // merge until the ten largest hold what the ten largest S&P 500 firms hold today, then stop there
        var tot0 = 0, ms0 = P.map(function (p) { tot0 += p.m; return p.m; }).sort(function (a, b) { return b - a; });
        var top0 = ms0.slice(0, 10).reduce(function (a, b) { return a + b; }, 0) / tot0;
        if (real && top0 >= real / 100) { st.done = true; return; }
        for (var i = 0; i < P.length; i++) for (var j = i + 1; j < P.length; j++) {
          var a = P[i], b = P[j]; if (!a || !b) continue; var r = Math.sqrt(a.m) + Math.sqrt(b.m);
          if ((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y) < r * r) { var big2 = a.m >= b.m ? a : b, sm = big2 === a ? b : a; big2.vx = (big2.vx * big2.m + sm.vx * sm.m) / (big2.m + sm.m); big2.vy = (big2.vy * big2.m + sm.vy * sm.m) / (big2.m + sm.m); big2.m += sm.m; P[P.indexOf(sm)] = null; }
        }
        P = P.filter(Boolean);
      }
      var tot = P.reduce(function (a, p) { return a + p.m; }, 0), ms = P.map(function (p) { return p.m; }).sort(function (a, b) { return b - a; });
      var top = ms.slice(0, 10).reduce(function (a, b) { return a + b; }, 0) / tot;
      if (!STILL && (st.done || top > 0.9)) { st.hold = (st.hold || 0) + dt; if (st.hold > 9) { st.hold = 0; st.done = false; reset(W, H); } }
      var nar = W < 640, box = nar ? W : W * 0.62, BH = nar ? H * 0.62 : H;
      ctx.strokeStyle = rgba(INK, 0.25); ctx.strokeRect(10, 10, box - 20, BH - 20);
      P.forEach(function (p, i) {
        var r = Math.max(1, Math.sqrt(p.m) * 1.6), isTop = p.m >= ms[Math.min(9, ms.length - 1)];
        ctx.fillStyle = isTop ? rgba(RED, 0.9) : rgba(INK, 0.75); ctx.beginPath(); ctx.arc(Math.max(12, Math.min(box - 12, p.x)), Math.max(12, Math.min(BH - 12, p.y)), r, 0, 7); ctx.fill();
      });
      var x = nar ? 16 : box + 30, oy = nar ? BH - 14 : 0;
      text(ctx, 'HELD BY THE TEN LARGEST', x, oy + 44, rgba(INK, 0.62));
      ctx.font = '30px Monogrid, ui-monospace, monospace'; text(ctx, Math.round(top * 100) + '%', x, oy + 78, rgba(RED, 1)); ctx.font = '11px Monogrid, ui-monospace, monospace';
      text(ctx, st.done ? 'WHERE THE S&P 500 IS TODAY' : P.length + ' BODIES LEFT', x, oy + 98, st.done ? rgba(RED, 0.9) : rgba(INK, 0.6));
      if (real) { text(ctx, 'S&P 500 TODAY', x, oy + 140, rgba(INK, 0.62)); text(ctx, Math.round(real) + '% of profit in the top ten', x, oy + 156, rgba(INK, 0.9)); }
      if (!nar) text(ctx, 'Red: the ten heaviest.', x, H - 40, rgba(INK, 0.6));
    });
  };



  /* ---------- the archive: every text a star whose light is still arriving ---------- */
  FIGS.stars = function (fig) {
    var years = (fig.getAttribute('data-years') || '').split(',').map(Number).filter(Boolean), S = [];
    stage(fig, function (ctx, W, H, t, dt, st) {
      var Y0 = 1780, Y1 = 2026, x0 = 40, x1 = W - 120, X = function (y) { return x0 + (Math.max(Y0, y) - Y0) / (Y1 - Y0) * (x1 - x0); }, ox = W - 70, oy = H / 2;
      if (st.resized || !S.length) { S = years.map(function (y, i) { var r = Math.sin(i * 91.7) * 43758.5; r -= Math.floor(r); return { y: y, x: X(y), sy: 24 + r * (H - 60), ph: r }; }); st.resized = false; }
      // the year axis
      ctx.strokeStyle = rgba(INK, 0.3); ctx.beginPath(); ctx.moveTo(x0, H - 16); ctx.lineTo(x1, H - 16); ctx.stroke();
      [1800, 1850, 1900, 1950, 2000].forEach(function (y) { text(ctx, String(y), X(y), H - 4, rgba(INK, 0.6), 'center'); });
      text(ctx, 'EARLIER', x0, H - 4, rgba(INK, 0.6));
      S.forEach(function (s) {
        ctx.strokeStyle = rgba(INK, 0.06); ctx.beginPath(); ctx.moveTo(s.x, s.sy); ctx.lineTo(ox, oy); ctx.stroke();
        var q = ((t * 0.12 + s.ph) % 1); if (STILL) q = s.ph;
        var px = s.x + (ox - s.x) * q, py = s.sy + (oy - s.sy) * q;
        ctx.fillStyle = rgba(RED, 0.75); ctx.fillRect(px - 0.8, py - 0.8, 1.8, 1.8);
        ctx.fillStyle = rgba(INK, 0.85); ctx.fillRect(s.x - 1, s.sy - 1, 2, 2);
      });
      ctx.strokeStyle = rgba(INK, 0.9); ctx.beginPath(); ctx.arc(ox, oy, 8, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.moveTo(ox + 8, oy); ctx.lineTo(ox + 22, oy); ctx.stroke();
      text(ctx, 'YOU,', ox - 10, oy + 26, rgba(INK, 0.8)); text(ctx, 'READING', ox - 10, oy + 38, rgba(INK, 0.8));
      text(ctx, years.length + ' TEXTS · STILL ARRIVING', x0, 18, rgba(INK, 0.6));
    });
  };

  /* ---------- a writer as a comet: bright where they wrote most, with a tail of what came out after their death ---------- */
  FIGS.comet = function (fig) {
    var born = +fig.getAttribute('data-born'), died = +fig.getAttribute('data-died'), raw = (fig.getAttribute('data-n') || '').split(','), N = {}, peak = [0, 0], last = died;
    raw.forEach(function (kv) { var a = kv.split(':'); if (a.length === 2) { N[+a[0]] = +a[1]; if (+a[1] > peak[1]) peak = [+a[0], +a[1]]; last = Math.max(last, +a[0]); } });
    var CYCLE = 12;
    stage(fig, function (ctx, W, H, t) {
      var nar = W < 640, GH = nar ? H * 0.62 : H, Y0 = born - 2, Y1 = Math.max(died + 10, last + 2), x0 = nar ? 16 : 30, x1 = nar ? W - 16 : W - 200, X = function (y) { return x0 + (y - Y0) / (Y1 - Y0) * (x1 - x0); };
      var yr = STILL ? Y1 : Y0 + Math.min(1, (t % (CYCLE + 3)) / CYCLE) * (Y1 - Y0);
      var path = function (y) { var q = (y - Y0) / (Y1 - Y0); return GH * 0.78 - Math.sin(q * Math.PI) * GH * 0.5; };
      ctx.strokeStyle = rgba(INK, 0.3); ctx.beginPath(); ctx.moveTo(x0, GH - 22); ctx.lineTo(x1, GH - 22); ctx.stroke();
      [born, died].forEach(function (y, i) { ctx.beginPath(); ctx.moveTo(X(y), GH - 26); ctx.lineTo(X(y), GH - 18); ctx.stroke(); text(ctx, (i ? 'DIED ' : 'BORN ') + y, X(y), GH - 6, rgba(INK, 0.55), 'center'); });
      ctx.setLineDash([2, 4]); ctx.beginPath(); for (var y = Y0; y <= Y1; y += 0.5) { if (y === Y0) ctx.moveTo(X(y), path(y)); else ctx.lineTo(X(y), path(y)); } ctx.stroke(); ctx.setLineDash([]);
      // what they wrote, year by year, glowing along the path
      for (var y = Math.ceil(Y0); y <= yr; y++) {
        var n = N[y] || 0; if (!n) continue;
        var r = Math.min(26, Math.sqrt(n) * 2.2), after = y > died;
        ctx.fillStyle = after ? rgba(RED, 0.75) : rgba(INK, Math.min(0.9, 0.2 + n / peak[1] * 0.7));
        ctx.beginPath(); ctx.arc(X(y), path(y), after ? 1.8 : Math.max(1.2, r * 0.35), 0, 7); ctx.fill();
      }
      // the head
      var alive = yr <= died, hx = X(Math.min(yr, Y1)), hy = path(Math.min(yr, Y1)), nn = N[Math.floor(yr)] || 0;
      if (alive) {
        var g = ctx.createRadialGradient(hx, hy, 0, hx, hy, 6 + Math.sqrt(nn) * 3);
        g.addColorStop(0, rgba(INK, 0.95)); g.addColorStop(1, rgba(INK, 0));
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(hx, hy, 6 + Math.sqrt(nn) * 3, 0, 7); ctx.fill();
      }
      var x = nar ? 16 : x1 + 30, oy = nar ? GH + 2 : 0;
      text(ctx, 'YEAR', x, oy + 44, rgba(INK, 0.62)); ctx.font = '26px Monogrid, ui-monospace, monospace'; text(ctx, String(Math.floor(yr)), x, oy + 74, alive ? rgba(INK, 0.95) : rgba(RED, 1)); ctx.font = '11px Monogrid, ui-monospace, monospace';
      text(ctx, alive ? (nn ? nn + ' ITEMS THIS YEAR' : '') : 'AFTER DEATH: THE TAIL', x, oy + 92, alive ? rgba(INK, 0.6) : rgba(RED, 0.9));
      if (peak[1]) { text(ctx, 'BRIGHTEST', x, oy + 130, rgba(INK, 0.62)); text(ctx, peak[0] + ' · ' + peak[1] + ' items', x, oy + 146, rgba(INK, 0.9)); }
      text(ctx, 'Red: published after death.', x, H - 40, rgba(INK, 0.6));
    });
  };



  Array.prototype.forEach.call(document.querySelectorAll('[data-fig]'), function (f) {
    var k = f.getAttribute('data-fig'); if (FIGS[k] && getComputedStyle(f).display !== 'none') FIGS[k](f);
  });
})();
