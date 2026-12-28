/* Figures that move. Each one draws in 2D, renders through the lens (assets/lens.js: trails, bloom, a little lens),
   and carries an instrument: a strip of live read-outs above it and real controls under it.
   hourglass: the working day, paid and unpaid (calculators) · mole: "well grubbed, old mole" (timeline)
   pressure: one sector stops and the loss runs downstream (chokepoints) · gravity: concentration of capital (capital)
   stars: every text still arriving (archive) · comet: a writer's life and afterlife in print (writer pages)
   Each pauses off screen, and draws one still frame for people who ask for less motion. */
(function () {
  'use strict';
  var STILL = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var INK = '241,238,234', RED = '255,42,42', MONO = 'Invariance Text, ui-monospace, monospace';
  function rgba(c, a) { return 'rgba(' + c + ',' + a + ')'; }
  function hm(h) { var m = Math.round(h * 60); return Math.floor(m / 60) + 'h ' + String(m % 60).padStart(2, '0') + 'm'; }
  function fmt(n) { return Math.round(n).toLocaleString('en-GB'); }

  /* ---------- the instrument: read-outs above the figure, controls below it ---------- */
  function instrument(fig, spec) {
    var top = document.createElement('div'); top.className = 's-ins'; top.setAttribute('aria-live', 'off');
    var cells = {};
    spec.read.forEach(function (r) {
      var d = document.createElement('div'); d.className = 's-ro';
      var k = document.createElement('span'); k.textContent = r; var v = document.createElement('b'); v.textContent = '–';
      d.appendChild(k); d.appendChild(v); top.appendChild(d); cells[r] = v;
    });
    fig.insertBefore(top, fig.firstChild);
    var vals = {}, ctl = document.createElement('div'); ctl.className = 's-ctl';
    (spec.ctl || []).forEach(function (c) {
      vals[c.key] = c.value;
      if (c.type === 'range') {
        var lab = document.createElement('label'), sp = document.createElement('span'), inp = document.createElement('input'), out = document.createElement('output');
        sp.textContent = c.label; inp.type = 'range'; inp.min = c.min; inp.max = c.max; inp.step = c.step; inp.value = c.value;
        var show = function () { out.textContent = c.fmt ? c.fmt(+inp.value) : inp.value; };
        inp.addEventListener('input', function () { vals[c.key] = +inp.value; show(); if (c.on) c.on(+inp.value); });
        c.sync = function (v) { inp.value = v; vals[c.key] = +v; show(); };
        lab.appendChild(sp); lab.appendChild(inp); lab.appendChild(out); ctl.appendChild(lab); show();
      } else {
        var b = document.createElement('button'); b.type = 'button'; b.textContent = c.label;
        if (c.type === 'toggle') { b.setAttribute('aria-pressed', c.value ? 'true' : 'false'); b.addEventListener('click', function () { vals[c.key] = !vals[c.key]; b.setAttribute('aria-pressed', vals[c.key] ? 'true' : 'false'); if (c.on) c.on(vals[c.key]); }); }
        else b.addEventListener('click', function () { if (c.on) c.on(); });
        ctl.appendChild(b);
      }
    });
    var cap = fig.querySelector('figcaption'); fig.insertBefore(ctl, cap || null);
    var last = 0;
    return {
      v: vals, ctl: spec.ctl || [],
      set: function (o, force) {
        var now = performance.now(); if (!force && now - last < 110) return; last = now;
        for (var k in o) { var c = cells[k]; if (!c) continue; var val = o[k], red = false; if (Array.isArray(val)) { red = val[1]; val = val[0]; } if (c.textContent !== String(val)) c.textContent = val; c.classList.toggle('s-r', !!red); }
      }
    };
  }

  /* ---------- the stage: size, the lens, the loop ---------- */
  function stage(fig, draw, opts) {
    var cv = fig.querySelector('canvas'), L = window.TIALens ? TIALens.attach(cv, opts) : { gl: false, ctx: cv.getContext('2d'), resize: function (w, h) { cv.width = w; cv.height = h; }, present: function () {} };
    var ctx = L.ctx, W = 0, H = 0, dpr = 1, run = true, t0 = null, last = 0, st = {};
    function size() { var r = cv.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; L.resize(W * dpr, H * dpr); st.resized = true; }
    function frame(now) {
      if (!run) return;
      if (t0 === null) t0 = now;
      var t = STILL ? 8 : (now - t0) / 1000, dt = STILL ? 0.016 : Math.min(0.05, (now - (last || now)) / 1000); last = now;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      ctx.font = '11px ' + MONO; ctx.lineWidth = 1; ctx.textBaseline = 'alphabetic';
      draw(ctx, W, H, t, dt, st);
      L.present(t);
      if (!STILL) requestAnimationFrame(frame);
    }
    size(); addEventListener('resize', size);
    if ('IntersectionObserver' in window && !STILL) new IntersectionObserver(function (es) { var v = es[0].isIntersecting; if (v && !run) { run = true; last = 0; requestAnimationFrame(frame); } else if (!v) run = false; }).observe(cv);
    document.addEventListener('visibilitychange', function () { if (document.hidden) run = false; else if (!STILL && !run) { run = true; last = 0; requestAnimationFrame(frame); } });
    requestAnimationFrame(frame);
    return st;
  }
  function text(ctx, s, x, y, c, align) { ctx.fillStyle = c || rgba(INK, 0.72); ctx.textAlign = align || 'left'; ctx.fillText(s, x, y); ctx.textAlign = 'left'; }
  function glowDot(ctx, x, y, r, c, a) { var g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(c, a)); g.addColorStop(1, rgba(c, 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); }

  var FIGS = {};

  /* ---------- the working day as an hourglass: sand that falls after your wage is covered is unpaid ---------- */
  FIGS.hourglass = function (fig) {
    var g = function (id, d) { var e = document.getElementById(id); var v = e ? parseFloat(e.value) : NaN; return isFinite(v) ? v : d; };
    function calcShare() {
      var firm = document.querySelector('input[name="up-m"][value="firm"]');
      if (firm && firm.checked) { var h = g('up-h', 8), va = (g('up-r', 5e7) - g('up-c', 2.5e7)) / (g('up-e', 300) * h * g('up-d', 230)); return va > 0 ? Math.min(100, g('up-w', 20) / va * 100) : 100; }
      return g('up-s', 55);
    }
    function push(id, v) { var e = document.getElementById(id); if (!e) return; e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); }
    var ins = instrument(fig, { read: ['Hour of the day', 'Working for', 'Paid', 'Unpaid', 'Rate of surplus value'], ctl: [
      { type: 'range', key: 'h', label: 'Hours a day', min: 4, max: 14, step: 0.5, value: g('up-h', 8), fmt: function (v) { return v + ' h'; }, on: function (v) { push('up-h', v); } },
      { type: 'range', key: 's', label: 'Wage share', min: 10, max: 100, step: 1, value: Math.round(calcShare()), fmt: function (v) { return v + '%'; },
        on: function (v) { var r = document.querySelector('input[name="up-m"][value="share"]'); if (r && !r.checked) { r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); } push('up-s', v); } },
      { type: 'range', key: 'spd', label: 'Speed', min: 0.25, max: 3, step: 0.25, value: 1, fmt: function (v) { return v + '×'; } }
    ] });
    // the calculator and the glass follow each other
    var form = document.getElementById('up-f');
    if (form) form.addEventListener('input', function (e) { if (e.isTrusted) { ins.ctl[0].sync(g('up-h', 8)); ins.ctl[1].sync(Math.round(calcShare())); } });
    var f = 0, grains = [], CYCLE = 9;
    stage(fig, function (ctx, W, H, t, dt) {
      var hrs = ins.v.h, p = Math.max(0.02, Math.min(1, ins.v.s / 100));
      f = STILL ? 1 : f + dt * ins.v.spd / CYCLE; if (f > 1.25) { f = 0; grains = []; }
      var fe = Math.min(1, f), cx = W * 0.5, y0 = 18, y1 = H - 58, ym = (y0 + y1) / 2, L = ym - y0, hw = Math.min(L * 0.62, W * 0.2, 120);
      // the glass: an outer line and a faint inner one
      [[0, 0.85], [-5, 0.22]].forEach(function (k) {
        var e = k[0]; ctx.strokeStyle = rgba(INK, k[1]); ctx.beginPath();
        ctx.moveTo(cx - hw - e, y0 - e * 0.3); ctx.lineTo(cx + hw + e, y0 - e * 0.3); ctx.lineTo(cx + 3 + e * 0.2, ym); ctx.lineTo(cx + hw + e, y1 + e * 0.3); ctx.lineTo(cx - hw - e, y1 + e * 0.3); ctx.lineTo(cx - 3 - e * 0.2, ym); ctx.closePath(); ctx.stroke();
      });
      ctx.strokeStyle = rgba(INK, 0.6); ctx.beginPath(); ctx.moveTo(cx - hw - 16, y0); ctx.lineTo(cx + hw + 16, y0); ctx.moveTo(cx - hw - 16, y1); ctx.lineTo(cx + hw + 16, y1); ctx.stroke();
      // sand left above: a cone, so its height goes as the square root of what is left
      var top = L * Math.sqrt(1 - fe);
      if (top > 0.5) { var gr = ctx.createLinearGradient(0, ym - top, 0, ym); gr.addColorStop(0, rgba(INK, 0.5)); gr.addColorStop(1, rgba(INK, 0.8)); ctx.fillStyle = gr; ctx.beginPath(); ctx.moveTo(cx - hw * top / L, ym - top); ctx.lineTo(cx + hw * top / L, ym - top); ctx.lineTo(cx, ym); ctx.closePath(); ctx.fill(); }
      function level(q) { return ym + L * Math.sqrt(1 - q); }
      function pile(q0, q1, c, a) {
        if (q1 <= q0) return; var A = level(q1), B = level(q0), wa = hw * (A - ym) / L, wb = hw * (B - ym) / L;
        ctx.fillStyle = rgba(c, a); ctx.beginPath(); ctx.moveTo(cx - wa, A); ctx.lineTo(cx + wa, A); ctx.lineTo(cx + wb, B); ctx.lineTo(cx - wb, B); ctx.closePath(); ctx.fill();
        ctx.strokeStyle = rgba(c, Math.min(1, a + 0.2)); ctx.beginPath(); ctx.moveTo(cx - wa, A); ctx.lineTo(cx + wa, A); ctx.stroke();
      }
      pile(0, Math.min(fe, p), INK, 0.62); pile(p, fe, RED, 0.95);
      // grains falling through the neck, white while the wage is being earned, red after
      if (fe < 1 && !STILL) for (var n = 0; n < 3; n++) grains.push({ x: cx + (Math.random() - 0.5) * 2.5, y: ym + 1, v: 40 + Math.random() * 30, red: fe >= p });
      var surf = level(fe);
      grains = grains.filter(function (q) { q.v += 900 * dt; q.y += q.v * dt; if (q.y >= surf) return false; ctx.fillStyle = q.red ? rgba(RED, 1) : rgba(INK, 0.95); ctx.fillRect(q.x - 0.7, q.y, 1.4, 2.2); return true; });
      // the line where the wage is covered
      var yp = level(p), wp = hw * (yp - ym) / L;
      ctx.setLineDash([3, 4]); ctx.strokeStyle = rgba(INK, 0.6); ctx.beginPath(); ctx.moveTo(Math.max(4, cx - hw - 70), yp); ctx.lineTo(cx + wp, yp); ctx.stroke(); ctx.setLineDash([]);
      if (cx - hw - 74 - ctx.measureText('WAGE COVERED').width > 4) text(ctx, 'WAGE COVERED', cx - hw - 74, yp - 6, rgba(INK, 0.75), 'right'); else text(ctx, 'WAGE COVERED', cx + wp + 10, yp + 4, rgba(INK, 0.85));
      // the day as a ruler, the paid part white, the unpaid part red, a cursor at the hour
      var rx0 = Math.max(20, W * 0.08), rx1 = W - Math.max(20, W * 0.08), ry = H - 24, X = function (q) { return rx0 + q * (rx1 - rx0); };
      ctx.strokeStyle = rgba(INK, 0.35); ctx.beginPath(); ctx.moveTo(rx0, ry); ctx.lineTo(rx1, ry); ctx.stroke();
      for (var hh = 0; hh <= hrs + 1e-6; hh += 0.5) { var big = Math.abs(hh % 1) < 1e-6, xx = X(hh / hrs); ctx.beginPath(); ctx.moveTo(xx, ry - (big ? 6 : 3)); ctx.lineTo(xx, ry); ctx.stroke(); if (big && (W > 520 || hh % 2 === 0)) text(ctx, String(hh), xx, ry + 15, rgba(INK, 0.55), 'center'); }
      ctx.lineWidth = 3; ctx.strokeStyle = rgba(INK, 0.85); ctx.beginPath(); ctx.moveTo(X(0), ry); ctx.lineTo(X(Math.min(fe, p)), ry); ctx.stroke();
      if (fe > p) { ctx.strokeStyle = rgba(RED, 1); ctx.beginPath(); ctx.moveTo(X(p), ry); ctx.lineTo(X(fe), ry); ctx.stroke(); }
      ctx.lineWidth = 1; ctx.strokeStyle = rgba(INK, 0.9); ctx.beginPath(); ctx.moveTo(X(p), ry - 12); ctx.lineTo(X(p), ry + 3); ctx.stroke();
      glowDot(ctx, X(fe), ry, 10, fe < p ? INK : RED, 0.9);
      ins.set({ 'Hour of the day': [hm(hrs * fe), fe >= p], 'Working for': fe < p ? 'Your wage' : ['Nothing', true], 'Paid': hm(hrs * p), 'Unpaid': [hm(hrs * (1 - p)), true], 'Rate of surplus value': fmt((1 - p) / p * 100) + '%' });
    }, { trail: 0.86 });
  };

  /* ---------- the old mole: revolution works out of sight, then breaks the surface ---------- */
  FIGS.mole = function (fig) {
    var EV = [[1848, 'Europe 1848'], [1871, 'Paris Commune 1871'], [1905, 'Russia 1905'], [1918, 'October and after, 1917–19'], [1936, 'Spain 1936'], [1968, 'May 1968']];
    var Y0 = 1840, Y1 = 2026, yr = Y0, hold = 0;
    var ins = instrument(fig, { read: ['Year', 'Risings', 'Last rising', 'Underground for'], ctl: [
      { type: 'range', key: 'spd', label: 'Speed', min: 0.25, max: 3, step: 0.25, value: 1, fmt: function (v) { return v + '×'; } },
      { type: 'button', label: 'From 1840', on: function () { yr = Y0; hold = 0; } }
    ] });
    function depth(y) { var d = 1; for (var i = 0; i < EV.length; i++) { var k = Math.abs(y - EV[i][0]); if (k < 7) d = Math.min(d, -0.15 + k / 7 * 1.15); } return d + Math.sin(y * 0.45) * 0.05; }
    stage(fig, function (ctx, W, H, t, dt) {
      if (STILL) yr = Y1; else if (yr < Y1) yr += dt * ins.v.spd * (Y1 - Y0) / 22; else { hold += dt; if (hold > 6) { hold = 0; yr = Y0; } }
      yr = Math.min(Y1, yr);
      var gx0 = 24, gx1 = W - 24, gy = H * 0.5, X = function (y) { return gx0 + (y - Y0) / (Y1 - Y0) * (gx1 - gx0); }, deep = H * 0.3, up = function (d) { return gy + (d > 0 ? d * deep : d * H * 0.36); };
      for (var k = 1; k <= 4; k++) { ctx.strokeStyle = rgba(INK, 0.07 + 0.02 * k); ctx.setLineDash([2, 6 + k * 2]); ctx.beginPath(); ctx.moveTo(gx0, gy + k * deep / 4); ctx.lineTo(gx1, gy + k * deep / 4); ctx.stroke(); }
      ctx.setLineDash([]);
      ctx.strokeStyle = rgba(INK, 0.8); ctx.beginPath(); ctx.moveTo(gx0, gy); ctx.lineTo(gx1, gy); ctx.stroke();
      for (var y = 1840; y <= 2020; y += 20) { ctx.strokeStyle = rgba(INK, 0.45); ctx.beginPath(); ctx.moveTo(X(y), gy); ctx.lineTo(X(y), gy + 5); ctx.stroke(); text(ctx, String(y), X(y), H - 8, rgba(INK, 0.5), 'center'); }
      ctx.lineWidth = 1.4; ctx.strokeStyle = rgba(INK, 0.7); ctx.beginPath();
      for (var y2 = Y0; y2 <= yr; y2 += 0.25) { var py = up(depth(y2)); if (y2 === Y0) ctx.moveTo(X(y2), py); else ctx.lineTo(X(y2), py); }
      ctx.stroke(); ctx.lineWidth = 1;
      var risen = 0, lastR = null;
      EV.forEach(function (e, i) {
        if (yr < e[0]) return; risen++; lastR = e;
        var x = X(e[0]), hgt = H * (0.2 + (i % 3) * 0.08), age = Math.min(1, (yr - e[0]) / 4);
        ctx.strokeStyle = rgba(RED, 1); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x, gy); ctx.lineTo(x, gy - hgt); ctx.stroke(); ctx.lineWidth = 1;
        glowDot(ctx, x, gy - hgt, 14 - age * 8, RED, 1); glowDot(ctx, x, gy, 9, RED, 0.8);
        var lab = e[1].toUpperCase(), over = x + 8 + ctx.measureText(lab).width > W - 8;
        text(ctx, lab, over ? x - 8 : x + 8, gy - hgt + 4, rgba(INK, 0.85), over ? 'right' : 'left');
      });
      var hx = X(yr), hy = up(depth(yr));
      glowDot(ctx, hx, hy, 12, INK, 0.9); ctx.fillStyle = rgba(INK, 1); ctx.beginPath(); ctx.arc(hx, hy, 2.6, 0, 7); ctx.fill();
      ins.set({ 'Year': Math.floor(yr) + (yr >= Y1 ? ' · still digging' : ''), 'Risings': String(risen), 'Last rising': lastR ? lastR[1] : '–', 'Underground for': (lastR ? Math.max(0, Math.floor(yr - lastR[0])) : Math.floor(yr - Y0)) + ' years' });
    }, { trail: 0.0 });
  };

  /* ---------- chokepoints: one valve shuts and a pressure wave runs down every branch below it ---------- */
  FIGS.pressure = function (fig) {
    var c = 0, ins = instrument(fig, { read: ['State', 'Branches stopped', 'Wave front', 'Valve at'], ctl: [
      { type: 'range', key: 'lv', label: 'Valve at level', min: 1, max: 3, step: 1, value: 1, fmt: String },
      { type: 'range', key: 'spd', label: 'Speed', min: 0.25, max: 3, step: 0.25, value: 1, fmt: function (v) { return v + '×'; } }
    ] });
    stage(fig, function (ctx, W, H, t, dt) {
      c = STILL ? 0.62 : (c + dt * ins.v.spd / 9) % 1;
      var x0 = 24, x1 = W - 24, segs = [], lv = 4, cy = H / 2;
      (function grow(x, y, d, spread, parent) {
        var nx = x + (x1 - x0) / lv; if (d >= lv) return;
        (d === 0 ? [0] : [-1, 1]).forEach(function (k) { var sg = { x: x, y: y, nx: nx, ny: y + k * spread, d: d, parent: parent }; segs.push(sg); grow(nx, sg.ny, d + 1, d === 0 ? H * 0.24 : spread / 2, sg); });
      })(x0, cy, 0, 0, null);
      var lvl = Math.round(ins.v.lv), shut = segs.filter(function (s) { return s.d === lvl; })[0] || segs[1];
      var closed = c > 0.25 && c < 0.92, front = closed ? Math.min(1, (c - 0.25) / 0.4) : 0;
      function below(sg) { for (var p = sg; p; p = p.parent) if (p === shut) return true; return false; }
      var stopped = 0;
      segs.forEach(function (sg) {
        var hit = below(sg), dd = sg.d - shut.d, reached = closed && hit && front * (lv - shut.d) >= dd;
        if (reached) stopped++;
        ctx.strokeStyle = reached ? rgba(RED, 0.95) : rgba(INK, 0.5); ctx.lineWidth = reached ? 1.8 : 1;
        ctx.beginPath(); ctx.moveTo(sg.x, sg.y); ctx.lineTo(sg.nx, sg.ny); ctx.stroke(); ctx.lineWidth = 1;
        var L = Math.hypot(sg.nx - sg.x, sg.ny - sg.y);
        if (!reached) { var off = (t * 46) % 16; ctx.fillStyle = rgba(INK, 0.95); for (var u = off; u < L; u += 16) { var q = u / L; ctx.fillRect(sg.x + (sg.nx - sg.x) * q - 1, sg.y + (sg.ny - sg.y) * q - 1, 2.2, 2.2); } }
        else { var fq = Math.min(1, front * (lv - shut.d) - dd); if (fq > 0 && fq < 1) glowDot(ctx, sg.x + (sg.nx - sg.x) * fq, sg.y + (sg.ny - sg.y) * fq, 12, RED, 1); }
        if (sg.d === lv - 1) { ctx.strokeStyle = rgba(reached ? RED : INK, reached ? 0.9 : 0.6); ctx.beginPath(); ctx.arc(sg.nx, sg.ny, 3, 0, 7); ctx.stroke(); }
      });
      var vx = shut.x + (shut.nx - shut.x) * 0.15, vy = shut.y + (shut.ny - shut.y) * 0.15;
      if (closed) glowDot(ctx, vx, vy, 18, RED, 0.9);
      ctx.strokeStyle = closed ? rgba(RED, 1) : rgba(INK, 0.85); ctx.beginPath(); ctx.arc(vx, vy, 7, 0, 7); ctx.stroke();
      ctx.beginPath(); if (closed) { ctx.moveTo(vx - 4, vy - 4); ctx.lineTo(vx + 4, vy + 4); ctx.moveTo(vx + 4, vy - 4); ctx.lineTo(vx - 4, vy + 4); } else { ctx.moveTo(vx - 5, vy); ctx.lineTo(vx + 5, vy); } ctx.stroke();
      text(ctx, 'INPUT', x0, cy - 12, rgba(INK, 0.6)); text(ctx, 'FINAL USE', x1, 16, rgba(INK, 0.6), 'right');
      ins.set({ 'State': closed ? ['One sector stopped', true] : 'Flowing', 'Branches stopped': stopped + ' of ' + segs.length, 'Wave front': closed ? Math.round(front * 100) + '%' : '–', 'Valve at': 'Level ' + lvl + ' of 3' });
    }, { trail: 0.8 });
  };

  /* ---------- capital: the heavy pull in the light until a few bodies hold most of the mass ---------- */
  FIGS.gravity = function (fig) {
    var real = parseFloat(fig.getAttribute('data-top') || '0'), P = [], merges = 0, done = false, hold = 0, W0 = 0, H0 = 0;
    var ins = instrument(fig, { read: ['Held by the ten largest', 'Bodies', 'Mergers', 'S&P 500 today'], ctl: [
      { type: 'range', key: 'n', label: 'Bodies', min: 80, max: 400, step: 20, value: 180, fmt: String, on: function () { reset(); } },
      { type: 'range', key: 'g', label: 'Pull', min: 0.5, max: 3, step: 0.25, value: 1, fmt: function (v) { return v + '×'; } },
      { type: 'toggle', key: 'stop', label: 'Stop at today’s share', value: true, on: function (v) { if (!v) done = false; } },
      { type: 'button', label: 'Start again', on: function () { reset(); } }
    ] });
    function reset() { P = []; merges = 0; done = false; hold = 0; for (var i = 0; i < ins.v.n; i++) { var m = Math.pow(Math.random(), 1.6) * 2.5 + 1, a = Math.random() * 6.283, r = Math.sqrt(Math.random()); P.push({ x: W0 / 2 + Math.cos(a) * r * W0 * 0.46, y: H0 / 2 + Math.sin(a) * r * H0 * 0.44, vx: -Math.sin(a) * 6, vy: Math.cos(a) * 6, m: m }); } }
    function share() { var tot = 0, ms = P.map(function (p) { tot += p.m; return p.m; }).sort(function (a, b) { return b - a; }); return { top: ms.slice(0, 10).reduce(function (a, b) { return a + b; }, 0) / tot, cut: ms[Math.min(9, ms.length - 1)] }; }
    function step(h) {
      var big = P.slice().sort(function (a, b) { return b.m - a.m; }).slice(0, 10), G = 5 * ins.v.g;
      P.forEach(function (p) {
        big.forEach(function (b) { if (b === p) return; var dx = b.x - p.x, dy = b.y - p.y, d2 = dx * dx + dy * dy + 80; var f = G * b.m / d2 / Math.sqrt(d2); p.vx += dx * f * h * 60; p.vy += dy * f * h * 60; });
        p.vx *= 0.996; p.vy *= 0.996; p.x += p.vx * h; p.y += p.vy * h;
        if (p.x < 6 || p.x > W0 - 6) { p.vx *= -0.6; p.x = Math.max(6, Math.min(W0 - 6, p.x)); } if (p.y < 6 || p.y > H0 - 6) { p.vy *= -0.6; p.y = Math.max(6, Math.min(H0 - 6, p.y)); }
      });
      if (ins.v.stop && real && share().top >= real / 100) { done = true; return; }
      for (var i = 0; i < P.length; i++) for (var j = i + 1; j < P.length; j++) {
        var a = P[i], b = P[j]; if (!a || !b) continue; var r = Math.sqrt(a.m) + Math.sqrt(b.m);
        if ((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y) < r * r) { var B = a.m >= b.m ? a : b, S = B === a ? b : a; B.vx = (B.vx * B.m + S.vx * S.m) / (B.m + S.m); B.vy = (B.vy * B.m + S.vy * S.m) / (B.m + S.m); B.m += S.m; P[P.indexOf(S)] = null; merges++; }
      }
      P = P.filter(Boolean);
    }
    stage(fig, function (ctx, W, H, t, dt, st) {
      if (st.resized || !P.length) { W0 = W; H0 = H; reset(); st.resized = false; }
      if (STILL) { for (var s = 0; s < 3000 && !done; s++) step(0.03); } else if (!done) step(dt); else { P.forEach(function (p) { p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= 0.99; p.vy *= 0.99; }); hold += dt; if (hold > 10) reset(); }
      var sh = share();
      if (!ins.v.stop && sh.top > 0.92) { hold += dt; if (hold > 4) reset(); }
      ctx.strokeStyle = rgba(INK, 0.06); for (var k = 1; k <= 4; k++) { ctx.beginPath(); ctx.ellipse(W / 2, H / 2, W * 0.12 * k, H * 0.11 * k, 0, 0, 7); ctx.stroke(); }
      P.forEach(function (p) {
        var r = Math.max(1, Math.sqrt(p.m) * 1.5), top = p.m >= sh.cut;
        if (top) glowDot(ctx, p.x, p.y, r * 4 + 4, RED, 0.5);
        ctx.fillStyle = top ? rgba(RED, 1) : rgba(INK, 0.85); ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, 7); ctx.fill();
      });
      ins.set({ 'Held by the ten largest': [Math.round(sh.top * 100) + '%' + (done ? ' · where we are' : ''), true], 'Bodies': fmt(P.length), 'Mergers': fmt(merges), 'S&P 500 today': real ? Math.round(real) + '% in the top ten' : '–' });
    }, { trail: 0.9 });
  };

  /* ---------- the archive: every text a star whose light is still arriving ---------- */
  FIGS.stars = function (fig) {
    var years = (fig.getAttribute('data-years') || '').split(',').map(Number).filter(function (y) { return y; }).sort(function (a, b) { return a - b; }), S = [], tt = 0;
    var ins = instrument(fig, { read: ['Texts', 'Oldest', 'Newest', 'Median age'], ctl: [
      { type: 'range', key: 'spd', label: 'Speed of light', min: 0.25, max: 3, step: 0.25, value: 1, fmt: function (v) { return v + '×'; } }
    ] });
    var now = new Date().getFullYear(), med = years.length ? now - years[Math.floor(years.length / 2)] : 0;
    stage(fig, function (ctx, W, H, t, dt, st) {
      tt += dt * ins.v.spd;
      var Y0 = 1780, x0 = 30, x1 = W - 110, X = function (y) { return x0 + (Math.max(Y0, y) - Y0) / (now - Y0) * (x1 - x0); }, ox = W - 56, oy = H / 2;
      if (st.resized || !S.length) { S = years.map(function (y, i) { var r = Math.sin(i * 91.7) * 43758.5; r -= Math.floor(r); return { y: y, x: X(y), sy: 20 + r * (H - 56), ph: r }; }); st.resized = false; }
      ctx.strokeStyle = rgba(INK, 0.3); ctx.beginPath(); ctx.moveTo(x0, H - 18); ctx.lineTo(x1, H - 18); ctx.stroke();
      [1800, 1850, 1900, 1950, 2000].forEach(function (y) { ctx.beginPath(); ctx.moveTo(X(y), H - 22); ctx.lineTo(X(y), H - 18); ctx.stroke(); text(ctx, String(y), X(y), H - 4, rgba(INK, 0.5), 'center'); });
      text(ctx, 'EARLIER', x0, H - 4, rgba(INK, 0.5));
      S.forEach(function (s) {
        ctx.strokeStyle = rgba(INK, 0.05); ctx.beginPath(); ctx.moveTo(s.x, s.sy); ctx.lineTo(ox, oy); ctx.stroke();
        var q = STILL ? s.ph : (tt * 0.12 + s.ph) % 1, px = s.x + (ox - s.x) * q, py = s.sy + (oy - s.sy) * q;
        ctx.fillStyle = rgba(RED, 0.95); ctx.fillRect(px - 1, py - 1, 2, 2);
        ctx.fillStyle = rgba(INK, 0.9); ctx.fillRect(s.x - 1, s.sy - 1, 2.2, 2.2);
      });
      glowDot(ctx, ox, oy, 26, RED, 0.35); ctx.strokeStyle = rgba(INK, 0.95); ctx.beginPath(); ctx.arc(ox, oy, 8, 0, 7); ctx.stroke();
      text(ctx, 'YOU, READING', ox + 4, oy + 26, rgba(INK, 0.8), 'center');
      ins.set({ 'Texts': fmt(years.length), 'Oldest': years.length ? (years[0] < 0 ? -years[0] + ' BC' : String(years[0])) : '–', 'Newest': years.length ? String(years[years.length - 1]) : '–', 'Median age': fmt(med) + ' years' });
    }, { trail: 0.88 });
  };

  /* ---------- a writer as a comet: brightest where they wrote most, with a tail of what came out after their death ---------- */
  FIGS.comet = function (fig) {
    var born = +fig.getAttribute('data-born'), died = +fig.getAttribute('data-died'), N = {}, peak = [0, 0], last = died, after = 0;
    var first = 0, lastw = 0; (fig.getAttribute('data-n') || '').split(',').forEach(function (kv) { var a = kv.split(':'); if (a.length === 2) { N[+a[0]] = +a[1]; if (+a[1] > peak[1]) peak = [+a[0], +a[1]]; last = Math.max(last, +a[0]); if (+a[0] > died) after += +a[1]; if (+a[0] <= died) { if (!first || +a[0] < first) first = +a[0]; lastw = Math.max(lastw, +a[0]); } } });
    var ins = instrument(fig, { read: ['Year', 'Items that year', 'Brightest', 'Writing life'], ctl: [
      { type: 'range', key: 'spd', label: 'Speed', min: 0.25, max: 3, step: 0.25, value: 1, fmt: function (v) { return v + '×'; } }
    ] });
    var Y0 = born - 2, Y1 = Math.max(died + 10, last + 2), yr = Y0, hold = 0, dust = [];
    stage(fig, function (ctx, W, H, t, dt) {
      if (STILL) yr = Y1; else if (yr < Y1) yr += dt * ins.v.spd * (Y1 - Y0) / 12; else { hold += dt; if (hold > 4) { hold = 0; yr = Y0; dust = []; } }
      yr = Math.min(Y1, yr);
      var x0 = 20, x1 = W - 20, X = function (y) { return x0 + (y - Y0) / (Y1 - Y0) * (x1 - x0); }, path = function (y) { var q = (y - Y0) / (Y1 - Y0); return H * 0.8 - Math.sin(q * Math.PI) * H * 0.55; };
      ctx.strokeStyle = rgba(INK, 0.3); ctx.beginPath(); ctx.moveTo(x0, H - 22); ctx.lineTo(x1, H - 22); ctx.stroke();
      [[born, 'BORN '], [died, 'DIED ']].forEach(function (b) { ctx.beginPath(); ctx.moveTo(X(b[0]), H - 26); ctx.lineTo(X(b[0]), H - 18); ctx.stroke(); text(ctx, b[1] + b[0], X(b[0]), H - 6, rgba(INK, 0.6), 'center'); });
      ctx.setLineDash([2, 5]); ctx.strokeStyle = rgba(INK, 0.25); ctx.beginPath(); for (var y = Y0; y <= Y1; y += 0.5) { if (y === Y0) ctx.moveTo(X(y), path(y)); else ctx.lineTo(X(y), path(y)); } ctx.stroke(); ctx.setLineDash([]);
      for (var y2 = Math.ceil(Y0); y2 <= yr; y2++) { var n = N[y2] || 0; if (!n) continue; var aft = y2 > died; ctx.fillStyle = aft ? rgba(RED, 0.9) : rgba(INK, Math.min(0.95, 0.25 + n / peak[1] * 0.7)); ctx.beginPath(); ctx.arc(X(y2), path(y2), aft ? 2 : Math.max(1.2, Math.min(9, Math.sqrt(n) * 0.8)), 0, 7); ctx.fill(); }
      var alive = yr <= died, hx = X(yr), hy = path(yr), nn = N[Math.floor(yr)] || 0;
      if (alive) {
        glowDot(ctx, hx, hy, 10 + Math.sqrt(nn) * 3, INK, 0.95);
        if (!STILL) for (var k = 0; k < 2 + Math.min(6, nn / 20); k++) dust.push({ x: hx, y: hy, vx: -20 - Math.random() * 40, vy: (Math.random() - 0.5) * 30 - 10, a: 1 });
      }
      dust = dust.filter(function (d) { d.x += d.vx * dt; d.y += d.vy * dt; d.a -= dt * 0.7; if (d.a <= 0) return false; ctx.fillStyle = rgba(INK, d.a * 0.6); ctx.fillRect(d.x, d.y, 1.4, 1.4); return true; });
      ins.set({ 'Year': [String(Math.floor(yr)), !alive], 'Items that year': alive ? fmt(nn) : (N[Math.floor(yr)] ? [fmt(N[Math.floor(yr)]) + ' after death', true] : '–'), 'Brightest': peak[1] ? peak[0] + ' · ' + fmt(peak[1]) + ' items' : '–', 'Writing life': first ? first + '–' + lastw + ' · ' + (lastw - first + 1) + ' years' : '–' });
    }, { trail: 0.9 });
  };

  Array.prototype.forEach.call(document.querySelectorAll('[data-fig]'), function (f) {
    var k = f.getAttribute('data-fig'); if (FIGS[k] && getComputedStyle(f).display !== 'none' && !f.hasAttribute('data-on')) { f.setAttribute('data-on', ''); FIGS[k](f); }
  });
})();
