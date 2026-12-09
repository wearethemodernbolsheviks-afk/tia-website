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

  Array.prototype.forEach.call(document.querySelectorAll('[data-fig]'), function (f) {
    var k = f.getAttribute('data-fig'); if (FIGS[k] && f.offsetParent !== null) FIGS[k](f);
  });
})();
