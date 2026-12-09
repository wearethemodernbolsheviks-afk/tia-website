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
      ctx.font = '10px Monogrid, ui-monospace, monospace'; ctx.lineWidth = 1;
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
      var cx = Math.max(90, W * 0.28), hw = Math.min(W * 0.13, H * 0.3, 90), y0 = 28, y1 = H - 34, ym = (y0 + y1) / 2, L = ym - y0;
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
      text(ctx, 'WAGE COVERED · ' + hm(v.h * v.p), cx + hw + 30, yp + 3);
      // the read-out
      var x = Math.min(W - 230, cx + hw + 110), now = v.h * f;
      text(ctx, 'HOUR OF THE DAY', x, 40, rgba(INK, 0.5));
      ctx.font = '30px Monogrid, ui-monospace, monospace'; text(ctx, hm(now), x, 74, f < v.p ? rgba(INK, 0.95) : rgba(RED, 1)); ctx.font = '10px Monogrid, ui-monospace, monospace';
      text(ctx, f < v.p ? 'WORKING FOR YOUR WAGE' : 'WORKING FOR NOTHING', x, 92, f < v.p ? rgba(INK, 0.6) : rgba(RED, 0.9));
      text(ctx, 'PAID', x, 130, rgba(INK, 0.5)); text(ctx, hm(v.h * v.p), x + 70, 130, rgba(INK, 0.9));
      text(ctx, 'UNPAID', x, 148, rgba(INK, 0.5)); text(ctx, hm(v.h * (1 - v.p)), x + 70, 148, rgba(RED, 1));
      text(ctx, 'RATE OF SURPLUS VALUE', x, 166, rgba(INK, 0.5)); text(ctx, Math.round((1 - v.p) / v.p * 100) + '%', x + 160, 166, rgba(INK, 0.9));
      text(ctx, 'Change the numbers above and the glass follows.', x, H - 40, rgba(INK, 0.45));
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
      for (var y = 1840; y <= 2020; y += 20) { ctx.strokeStyle = rgba(INK, 0.4); ctx.beginPath(); ctx.moveTo(X(y), gy); ctx.lineTo(X(y), gy + 5); ctx.stroke(); text(ctx, String(y), X(y), gy + 18, rgba(INK, 0.4), 'center'); }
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
        text(ctx, e[1].toUpperCase(), x + 6, gy - up + 3, rgba(INK, 0.8));
      });
      // the mole itself
      var d = depth(yr) + Math.sin(yr * 0.45) * 0.05, hx = X(yr), hy = gy + (d > 0 ? d * deep : d * H * 0.36);
      ctx.fillStyle = rgba(INK, 0.95); ctx.beginPath(); ctx.arc(hx, hy, 3.2, 0, 7); ctx.fill();
      text(ctx, String(Math.floor(yr)), W - 30, 24, rgba(INK, 0.9), 'right'); text(ctx, yr >= Y1 ? 'STILL DIGGING' : '', W - 30, 38, rgba(RED, 0.9), 'right');
    });
  };

  /* ---------- quantity into quality: heat goes in with nothing to show for it, then the water boils ---------- */
  FIGS.boil = function (fig) {
    var P = [], B = [], CYCLE = 16;
    stage(fig, function (ctx, W, H, t, dt, st) {
      var bx = W * 0.3, bw = Math.min(W * 0.42, 420), by = 30, bh = H - 70, surf = by + bh * 0.18;
      if (st.resized || !P.length) { P = []; for (var i = 0; i < 160; i++) P.push([bx + Math.random() * bw, surf + Math.random() * (by + bh - surf), Math.random() * 6.28]); st.resized = false; }
      var c = STILL ? 0.62 : (t % CYCLE) / CYCLE, T = c < 0.62 ? 20 + c / 0.62 * 80 : (c < 0.9 ? 100 : 100 - (c - 0.9) / 0.1 * 80);
      var boiling = c >= 0.62 && c < 0.9, sp = Math.sqrt(T + 273) / Math.sqrt(293) - 0.85;     // speed grows with the root of the absolute temperature
      // the vessel
      ctx.strokeStyle = rgba(INK, 0.8); ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(bx, by + bh); ctx.lineTo(bx + bw, by + bh); ctx.lineTo(bx + bw, by); ctx.stroke();
      ctx.strokeStyle = rgba(INK, 0.35); ctx.setLineDash([2, 4]); ctx.beginPath(); ctx.moveTo(bx, surf); ctx.lineTo(bx + bw, surf); ctx.stroke(); ctx.setLineDash([]);
      // the molecules: faster as it heats, but still water
      ctx.fillStyle = rgba(INK, 0.75);
      P.forEach(function (p) {
        p[2] += (Math.random() - 0.5) * 0.8; var s = 12 + sp * 260;
        p[0] += Math.cos(p[2]) * s * dt; p[1] += Math.sin(p[2]) * s * dt;
        if (p[0] < bx + 2 || p[0] > bx + bw - 2) { p[2] = Math.PI - p[2]; p[0] = Math.max(bx + 2, Math.min(bx + bw - 2, p[0])); }
        if (p[1] > by + bh - 2) { p[2] = -p[2]; p[1] = by + bh - 2; }
        if (p[1] < surf) { if (boiling && Math.random() < 0.02) { p[1] -= 2; p[2] = -1.57 + (Math.random() - 0.5); } else if (!boiling || p[1] > by - 40) { if (!boiling) { p[2] = -p[2]; p[1] = surf; } } }
        if (p[1] < by - 30) { p[0] = bx + Math.random() * bw; p[1] = by + bh - 4; }
        ctx.fillRect(p[0], p[1], 1.6, 1.6);
      });
      // bubbles once it boils
      if (boiling && Math.random() < 0.5) B.push([bx + 10 + Math.random() * (bw - 20), by + bh - 6, 1 + Math.random() * 3]);
      B = B.filter(function (b) { b[1] -= (40 + b[2] * 18) * dt; b[2] += dt * 2.5; return b[1] > surf; });
      ctx.strokeStyle = rgba(RED, 0.9); B.forEach(function (b) { ctx.beginPath(); ctx.arc(b[0], b[1], b[2], 0, 7); ctx.stroke(); });
      // the thermometer
      var tx = bx - 46, ty0 = by + bh, ty1 = by, ty = function (v) { return ty0 - (v / 110) * (ty0 - ty1); };
      ctx.strokeStyle = rgba(INK, 0.6); ctx.beginPath(); ctx.moveTo(tx, ty0); ctx.lineTo(tx, ty1); ctx.stroke();
      [0, 20, 40, 60, 80, 100].forEach(function (v) { ctx.beginPath(); ctx.moveTo(tx - 4, ty(v)); ctx.lineTo(tx, ty(v)); ctx.stroke(); text(ctx, String(v), tx - 8, ty(v) + 3, rgba(INK, 0.45), 'right'); });
      ctx.strokeStyle = boiling ? rgba(RED, 1) : rgba(INK, 0.95); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(tx, ty0); ctx.lineTo(tx, ty(T)); ctx.stroke(); ctx.lineWidth = 1;
      text(ctx, Math.round(T) + ' °C', tx + 8, ty(T) + 3, boiling ? rgba(RED, 1) : rgba(INK, 0.9));
      // the read-out
      var x = bx + bw + 34;
      text(ctx, boiling ? 'A CHANGE IN QUALITY' : 'A CHANGE IN QUANTITY', x, 44, boiling ? rgba(RED, 1) : rgba(INK, 0.8));
      text(ctx, boiling ? 'The same water, now a gas.' : 'Hotter, faster, still water.', x, 62, rgba(INK, 0.55));
      text(ctx, 'Heat added', x, 100, rgba(INK, 0.5)); text(ctx, Math.round(Math.max(0, T - 20) * 4.18) + ' J/g', x + 90, 100, rgba(INK, 0.9));
    });
  };

  /* ---------- metronomes on one board fall into step with no one conducting (the Kuramoto model) ---------- */
  FIGS.metronome = function (fig) {
    var N = 12, th = [], om = [], K = 0, hold = 0;
    function reset() { th = []; om = []; for (var i = 0; i < N; i++) { th.push(Math.random() * 6.283); om.push(5.2 + (Math.random() - 0.5) * 0.9); } K = 0; hold = 0; }
    reset();
    stage(fig, function (ctx, W, H, t, dt) {
      if (STILL) { for (var s = 0; s < 900; s++) step(0.016); } else step(dt);
      function step(h) {
        K = Math.min(2.4, K + h * 0.12);
        var sx = 0, sy = 0; for (var i = 0; i < N; i++) { sx += Math.cos(th[i]); sy += Math.sin(th[i]); }
        var r = Math.hypot(sx, sy) / N, psi = Math.atan2(sy, sx);
        for (var i = 0; i < N; i++) th[i] += h * (om[i] + K * r * Math.sin(psi - th[i]));
        if (r > 0.985) hold += h; if (hold > 5) reset();
      }
      var sx = 0, sy = 0; for (var i = 0; i < N; i++) { sx += Math.cos(th[i]); sy += Math.sin(th[i]); }
      var r = Math.hypot(sx, sy) / N, mean = Math.atan2(sy, sx);
      var x0 = W * 0.08, x1 = W * 0.7, base = H - 50, len = Math.min(H * 0.55, 120), shift = Math.sin(mean) * r * 6;
      // the shared board, which the swings push to and fro: that is all that couples them
      ctx.strokeStyle = rgba(INK, 0.8); ctx.beginPath(); ctx.moveTo(x0 - 10 + shift, base); ctx.lineTo(x1 + 10 + shift, base); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x0 + shift, base + 6); ctx.lineTo(x0 - 10, base + 22); ctx.moveTo(x1 + shift, base + 6); ctx.lineTo(x1 + 10, base + 22); ctx.stroke();
      for (var i = 0; i < N; i++) {
        var px = x0 + (i + 0.5) / N * (x1 - x0) + shift, a = Math.sin(th[i]) * 0.5;
        ctx.strokeStyle = rgba(INK, 0.35); ctx.beginPath(); ctx.moveTo(px - 9, base); ctx.lineTo(px, base - len - 8); ctx.lineTo(px + 9, base); ctx.stroke();
        ctx.strokeStyle = rgba(RED, 0.95); ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(px, base - 4); ctx.lineTo(px + Math.sin(a) * len, base - 4 - Math.cos(a) * len); ctx.stroke(); ctx.lineWidth = 1;
        ctx.fillStyle = rgba(INK, 0.9); ctx.fillRect(px + Math.sin(a) * len * 0.7 - 2, base - 4 - Math.cos(a) * len * 0.7 - 2, 4, 4);
      }
      var x = x1 + 50;
      text(ctx, 'IN STEP', x, 44, rgba(INK, 0.5));
      ctx.font = '30px Monogrid, ui-monospace, monospace'; text(ctx, Math.round(r * 100) + '%', x, 78, r > 0.9 ? rgba(RED, 1) : rgba(INK, 0.95)); ctx.font = '10px Monogrid, ui-monospace, monospace';
      text(ctx, 'COUPLING THROUGH THE BOARD', x, 110, rgba(INK, 0.5)); text(ctx, K.toFixed(2), x, 126, rgba(INK, 0.9));
      text(ctx, 'No one conducts. Each swing', x, 160, rgba(INK, 0.55)); text(ctx, 'nudges the board, the board', x, 174, rgba(INK, 0.55)); text(ctx, 'nudges every swing.', x, 188, rgba(INK, 0.55));
    });
  };

  /* ---------- chokepoints: one valve shuts and a pressure wave runs down every branch below it ---------- */
  FIGS.pressure = function (fig) {
    var CYCLE = 9;
    stage(fig, function (ctx, W, H, t) {
      // a branching network: a trunk that splits three times
      var x0 = 40, x1 = Math.min(W * 0.66, W - 230), segs = [], lv = 4, cy = H / 2;
      (function grow(x, y, d, spread, parent) {
        var nx = x + (x1 - x0) / lv; if (d >= lv) return;
        [-1, 1].forEach(function (k, j) {
          var ny = d === 0 && j === 1 ? null : y + k * spread;
          if (ny === null) return;
          var sg = { x: x, y: y, nx: nx, ny: d === 0 ? y : ny, d: d, parent: parent };
          segs.push(sg); grow(nx, sg.ny, d + 1, d === 0 ? spread : spread / 2, sg);
        });
      })(x0, cy, 0, H * 0.24, null);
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
      var x = x1 + 50;
      text(ctx, closed ? 'ONE SECTOR STOPS' : 'PRODUCTION FLOWING', x, 44, closed ? rgba(RED, 1) : rgba(INK, 0.8));
      text(ctx, closed ? 'Everything that depends on it' : 'Each pipe feeds the ones after it.', x, 62, rgba(INK, 0.55));
      if (closed) text(ctx, 'stops in turn, branch by branch.', x, 76, rgba(INK, 0.55));
      text(ctx, 'The map below measures how far', x, H - 58, rgba(INK, 0.45)); text(ctx, 'that wave runs, in dollars a week.', x, H - 44, rgba(INK, 0.45));
    });
  };

  /* ---------- capital: the heavy pull in the light, and the mass gathers into a few bodies ---------- */
  FIGS.gravity = function (fig) {
    var P = [], real = parseFloat(fig.getAttribute('data-top') || '0');
    function reset(W, H) { P = []; for (var i = 0; i < 140; i++) { var m = Math.pow(Math.random(), 3) * 9 + 0.6; P.push({ x: 30 + Math.random() * (W * 0.62 - 60), y: 20 + Math.random() * (H - 40), vx: (Math.random() - 0.5) * 6, vy: (Math.random() - 0.5) * 6, m: m }); } }
    stage(fig, function (ctx, W, H, t, dt, st) {
      if (st.resized || !P.length) { reset(W, H); st.resized = false; }
      if (STILL) { for (var s = 0; s < 500; s++) step(0.03); } else step(dt);
      function step(h) {
        var big = P.slice().sort(function (a, b) { return b.m - a.m; }).slice(0, 8);
        P.forEach(function (p) {
          big.forEach(function (b) { if (b === p) return; var dx = b.x - p.x, dy = b.y - p.y, d2 = dx * dx + dy * dy + 60; var f = 5 * b.m / d2 / Math.sqrt(d2); p.vx += dx * f * h * 60; p.vy += dy * f * h * 60; });
          p.vx *= 0.995; p.vy *= 0.995; p.x += p.vx * h; p.y += p.vy * h;
        });
        for (var i = 0; i < P.length; i++) for (var j = i + 1; j < P.length; j++) {
          var a = P[i], b = P[j]; if (!a || !b) continue; var r = Math.sqrt(a.m) + Math.sqrt(b.m);
          if ((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y) < r * r) { var big2 = a.m >= b.m ? a : b, sm = big2 === a ? b : a; big2.vx = (big2.vx * big2.m + sm.vx * sm.m) / (big2.m + sm.m); big2.vy = (big2.vy * big2.m + sm.vy * sm.m) / (big2.m + sm.m); big2.m += sm.m; P[P.indexOf(sm)] = null; }
        }
        P = P.filter(Boolean);
      }
      var tot = P.reduce(function (a, p) { return a + p.m; }, 0), ms = P.map(function (p) { return p.m; }).sort(function (a, b) { return b - a; });
      var top = ms.slice(0, 10).reduce(function (a, b) { return a + b; }, 0) / tot;
      if (!STILL && top > 0.9) { st.hold = (st.hold || 0) + dt; if (st.hold > 3) { st.hold = 0; reset(W, H); } }
      var box = W * 0.62;
      ctx.strokeStyle = rgba(INK, 0.25); ctx.strokeRect(10, 10, box - 20, H - 20);
      P.forEach(function (p, i) {
        var r = Math.max(1, Math.sqrt(p.m) * 1.6), isTop = p.m >= ms[Math.min(9, ms.length - 1)];
        ctx.fillStyle = isTop ? rgba(RED, 0.9) : rgba(INK, 0.75); ctx.beginPath(); ctx.arc(Math.max(12, Math.min(box - 12, p.x)), Math.max(12, Math.min(H - 12, p.y)), r, 0, 7); ctx.fill();
      });
      var x = box + 30;
      text(ctx, 'HELD BY THE TEN LARGEST', x, 44, rgba(INK, 0.5));
      ctx.font = '30px Monogrid, ui-monospace, monospace'; text(ctx, Math.round(top * 100) + '%', x, 78, rgba(RED, 1)); ctx.font = '10px Monogrid, ui-monospace, monospace';
      text(ctx, P.length + ' BODIES LEFT', x, 98, rgba(INK, 0.6));
      if (real) { text(ctx, 'S&P 500 TODAY', x, 140, rgba(INK, 0.5)); text(ctx, Math.round(real) + '% of profit in the top ten', x, 156, rgba(INK, 0.9)); }
      text(ctx, 'Red: the ten heaviest.', x, H - 40, rgba(INK, 0.45));
    });
  };

  /* ---------- "all that is solid melts into air": a fixed lattice shakes loose, drifts off, and sets again ---------- */
  FIGS.melt = function (fig) {
    var CYCLE = 14;
    stage(fig, function (ctx, W, H, t) {
      var c = STILL ? 0.45 : (t % CYCLE) / CYCLE, cols = 22, rows = 9, gw = Math.min(W * 0.6, 640), g = gw / cols, ox = (W - gw) / 2 - W * 0.12, oy = H * 0.3;
      var heat = c < 0.65 ? c / 0.65 : 1, set = c > 0.65 ? (c - 0.65) / 0.35 : 0;
      for (var i = 0; i < cols; i++) for (var j = 0; j < rows; j++) {
        var seed = Math.sin(i * 12.9898 + j * 78.233) * 43758.5453; seed -= Math.floor(seed);
        var go = Math.max(0, heat * 1.6 - seed), x = ox + i * g, y = oy + j * g * 0.9;
        var jx = Math.sin(t * 9 + seed * 50) * heat * 2.5, rise = go * go * H * 0.9;
        var nx = ox + gw * 0.62 + ((i * 7 + j * 3) % cols) * g * 0.5, ny = H * 0.28 + ((i * 5 + j) % rows) * g * 0.45;   // where it sets again
        var px = x + jx + Math.sin(seed * 20 + t) * go * 30, py = y - rise;
        if (set > 0) { var k = Math.min(1, Math.max(0, set * 1.4 - seed * 0.4)); px = px + (nx - px) * k; py = py + (ny - py) * k; }
        var a = py < 0 ? 0 : (go > 0.05 && set === 0 ? Math.max(0.15, 0.8 - go * 0.6) : 0.85);
        ctx.fillStyle = rgba(set > 0.6 ? RED : INK, a); ctx.fillRect(px - 1, py - 1, 2.2, 2.2);
      }
      var x = W - 220;
      text(ctx, set > 0 ? 'SET AGAIN, ELSEWHERE' : heat > 0.35 ? 'MELTING INTO AIR' : 'ALL THAT IS SOLID', x, 44, set > 0 ? rgba(RED, 1) : rgba(INK, 0.8));
      text(ctx, 'Capital keeps remaking the', x, 66, rgba(INK, 0.55)); text(ctx, 'world it stands on.', x, 80, rgba(INK, 0.55));
    });
  };

  /* ---------- planning: scattered particles lock into order, from one seed outward ---------- */
  FIGS.crystal = function (fig) {
    var P = [], CYCLE = 16;
    stage(fig, function (ctx, W, H, t, dt, st) {
      var cx = W * 0.36, cy = H / 2, g = 13, R = 8;
      if (st.resized || !P.length) {
        P = []; var sites = [];
        for (var i = -R; i <= R; i++) for (var j = -R; j <= R; j++) { var sx = cx + (i + (j % 2 ? 0.5 : 0)) * g, sy = cy + j * g * 0.87; if (Math.hypot(sx - cx, sy - cy) < R * g) sites.push([sx, sy, Math.hypot(sx - cx, sy - cy)]); }
        sites.sort(function (a, b) { return a[2] - b[2]; });
        sites.forEach(function (s0, k) { P.push({ x: Math.random() * W * 0.7, y: Math.random() * H, a: Math.random() * 6.28, sx: s0[0], sy: s0[1], k: k / sites.length }); });
        st.resized = false;
      }
      var c = STILL ? 0.75 : (t % CYCLE) / CYCLE, grown = c < 0.12 ? 0 : Math.min(1, (c - 0.12) / 0.6), done = 0;
      P.forEach(function (p) {
        if (p.k <= grown && c < 0.92) { p.x += (p.sx - p.x) * Math.min(1, dt * 4 + (STILL ? 1 : 0)); p.y += (p.sy - p.y) * Math.min(1, dt * 4 + (STILL ? 1 : 0)); if (Math.hypot(p.x - p.sx, p.y - p.sy) < 1) done++; }
        else { p.a += (Math.random() - 0.5) * 0.9; p.x += Math.cos(p.a) * 30 * dt; p.y += Math.sin(p.a) * 30 * dt; if (p.x < 0 || p.x > W * 0.72) p.a = Math.PI - p.a; if (p.y < 0 || p.y > H) p.a = -p.a; }
        var locked = Math.hypot(p.x - p.sx, p.y - p.sy) < 1.5;
        ctx.fillStyle = locked ? rgba(RED, 0.95) : rgba(INK, 0.6); ctx.fillRect(p.x - 1.2, p.y - 1.2, locked ? 3 : 2, locked ? 3 : 2);
      });
      ctx.strokeStyle = rgba(INK, 0.6); ctx.beginPath(); ctx.arc(cx, cy, 5, 0, 7); ctx.stroke();
      var x = W * 0.74;
      text(ctx, 'IN ORDER', x, 44, rgba(INK, 0.5));
      ctx.font = '30px Monogrid, ui-monospace, monospace'; text(ctx, Math.round(done / P.length * 100) + '%', x, 78, rgba(RED, 1)); ctx.font = '10px Monogrid, ui-monospace, monospace';
      text(ctx, 'Out of the anarchy of', x, 112, rgba(INK, 0.55)); text(ctx, 'production, a plan.', x, 126, rgba(INK, 0.55));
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
      [1800, 1850, 1900, 1950, 2000].forEach(function (y) { text(ctx, String(y), X(y), H - 4, rgba(INK, 0.4), 'center'); });
      text(ctx, 'EARLIER', x0, H - 4, rgba(INK, 0.4));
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
      var Y0 = born - 2, Y1 = Math.max(died + 10, last + 2), x0 = 30, x1 = W - 200, X = function (y) { return x0 + (y - Y0) / (Y1 - Y0) * (x1 - x0); };
      var yr = STILL ? Y1 : Y0 + Math.min(1, (t % (CYCLE + 3)) / CYCLE) * (Y1 - Y0);
      var path = function (y) { var q = (y - Y0) / (Y1 - Y0); return H * 0.78 - Math.sin(q * Math.PI) * H * 0.5; };
      ctx.strokeStyle = rgba(INK, 0.3); ctx.beginPath(); ctx.moveTo(x0, H - 22); ctx.lineTo(x1, H - 22); ctx.stroke();
      [born, died].forEach(function (y, i) { ctx.beginPath(); ctx.moveTo(X(y), H - 26); ctx.lineTo(X(y), H - 18); ctx.stroke(); text(ctx, (i ? 'DIED ' : 'BORN ') + y, X(y), H - 6, rgba(INK, 0.55), 'center'); });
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
      var x = x1 + 30;
      text(ctx, 'YEAR', x, 44, rgba(INK, 0.5)); ctx.font = '26px Monogrid, ui-monospace, monospace'; text(ctx, String(Math.floor(yr)), x, 74, alive ? rgba(INK, 0.95) : rgba(RED, 1)); ctx.font = '10px Monogrid, ui-monospace, monospace';
      text(ctx, alive ? (nn ? nn + ' ITEMS THIS YEAR' : '') : 'AFTER DEATH: THE TAIL', x, 92, alive ? rgba(INK, 0.6) : rgba(RED, 0.9));
      if (peak[1]) { text(ctx, 'BRIGHTEST', x, 130, rgba(INK, 0.5)); text(ctx, peak[0] + ' · ' + peak[1] + ' items', x, 146, rgba(INK, 0.9)); }
      text(ctx, 'Red: published after death.', x, H - 40, rgba(INK, 0.45));
    });
  };

  /* ---------- dispatches: each one goes out as a signal, further than you can see ---------- */
  FIGS.radio = function (fig) {
    var n = +(fig.getAttribute('data-n') || 0);
    stage(fig, function (ctx, W, H, t) {
      var sx = 60, sy = H / 2, maxR = W * 0.75, P = 2.4;
      ctx.strokeStyle = rgba(INK, 0.9); ctx.beginPath(); ctx.moveTo(sx, sy + 20); ctx.lineTo(sx, sy - 12); ctx.moveTo(sx - 10, sy + 20); ctx.lineTo(sx, sy - 12); ctx.lineTo(sx + 10, sy + 20); ctx.stroke();
      ctx.fillStyle = rgba(RED, 1); ctx.beginPath(); ctx.arc(sx, sy - 14, 3, 0, 7); ctx.fill();
      for (var k = 0; k < 7; k++) {
        var r = ((t / P + k / 7) % 1) * maxR; if (STILL) r = (k / 7) * maxR;
        ctx.strokeStyle = rgba(k === 0 ? RED : INK, Math.max(0, 0.7 * (1 - r / maxR))); ctx.beginPath(); ctx.arc(sx, sy - 14, r, -0.9, 0.9); ctx.stroke();
      }
      // receivers: some light up as a ring passes them
      for (var i = 0; i < 26; i++) {
        var a = (Math.sin(i * 7.1) * 0.8), d = 120 + ((i * 97) % 100) / 100 * (maxR - 140), rx = sx + Math.cos(a) * d, ry = sy - 14 + Math.sin(a) * d;
        if (rx > W - 210) continue;
        var near = false; for (var k = 0; k < 7; k++) { var r = ((t / P + k / 7) % 1) * maxR; if (Math.abs(r - d) < 6) near = true; }
        ctx.fillStyle = near ? rgba(RED, 1) : rgba(INK, 0.35); ctx.fillRect(rx - 1.5, ry - 1.5, 3, 3);
      }
      var x = W - 190;
      text(ctx, 'TRANSMITTING', x, 44, rgba(RED, 1));
      if (n) text(ctx, n + ' dispatches sent', x, 62, rgba(INK, 0.7));
      text(ctx, 'Who picks them up is', x, 96, rgba(INK, 0.55)); text(ctx, 'further than you can see.', x, 110, rgba(INK, 0.55));
    });
  };

  /* ---------- the reader: a sundial whose shadow moves as you read ---------- */
  FIGS.sundial = function (fig) {
    var art = document.querySelector('article.text, .rd-text, [data-text], .rd-body, main article') || document.querySelector('main') || document.body;
    stage(fig, function (ctx, W, H) {
      var r = art.getBoundingClientRect(), h = r.height - innerHeight, f = Math.max(0, Math.min(1, -r.top / (h > 0 ? h : 1)));
      var cx = W / 2, cy = H * 0.62, R = Math.min(W, H) * 0.42;
      ctx.strokeStyle = rgba(INK, 0.5); ctx.beginPath(); ctx.arc(cx, cy, R, Math.PI, 0); ctx.stroke(); ctx.beginPath(); ctx.moveTo(cx - R - 4, cy); ctx.lineTo(cx + R + 4, cy); ctx.stroke();
      for (var k = 0; k <= 12; k++) { var a = Math.PI + k / 12 * Math.PI; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R); ctx.lineTo(cx + Math.cos(a) * (R - (k % 3 ? 3 : 7)), cy + Math.sin(a) * (R - (k % 3 ? 3 : 7))); ctx.stroke(); }
      var a = Math.PI + f * Math.PI;
      ctx.strokeStyle = rgba(RED, 1); ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(a) * (R - 2), cy + Math.sin(a) * (R - 2)); ctx.stroke(); ctx.lineWidth = 1;
      ctx.fillStyle = rgba(INK, 0.9); ctx.beginPath(); ctx.arc(cx, cy, 2, 0, 7); ctx.fill();
      text(ctx, Math.round(f * 100) + '% READ', cx, H - 6, rgba(INK, 0.7), 'center');
    });
  };

  Array.prototype.forEach.call(document.querySelectorAll('[data-fig]'), function (f) {
    var k = f.getAttribute('data-fig'); if (FIGS[k] && getComputedStyle(f).display !== 'none') FIGS[k](f);
  });
})();
