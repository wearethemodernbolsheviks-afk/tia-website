/* Models: Marx's theory and planning, as machines you can run. Each page holds <figure class="fx md" data-md="NAME"> with a canvas.
     repro    the reproduction schemes of Capital volume II: two departments trading, year after year
     profit   the tendency of the rate of profit to fall, Capital volume III, beside the real US rate since 1946
     plan     input-output planning on the real world economy of 2014 (WIOD): change what is wanted, solve for what must be made
   Drawn in 2D canvas, in isometric projection; read-outs above and controls below, as on the Futures pages. */
(function () {
  'use strict';
  var STILL = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var MONO = '"JetBrains Mono", ui-monospace, monospace';
  var INK = '#d6e4ff', DIM = 'rgba(200,220,255,.6)', FAINT = 'rgba(200,220,255,.18)', RED = '#FF2A2A', PINK = '#FF4FA3', CYAN = '#7FE3FF', GOLD = '#F2C14E';

  function instrument(fig, spec) {
    var top = document.createElement('div'); top.className = 's-ins'; var cells = {};
    spec.read.forEach(function (r) { var d = document.createElement('div'); d.className = 's-ro'; var k = document.createElement('span'); k.textContent = r; var v = document.createElement('b'); v.textContent = '–'; d.appendChild(k); d.appendChild(v); top.appendChild(d); cells[r] = v; });
    fig.insertBefore(top, fig.firstChild);
    var vals = {}, ctl = document.createElement('div'); ctl.className = 's-ctl'; var subs = [];
    spec.ctl.forEach(function (c) {
      vals[c.key] = c.value;
      if (c.type === 'range') {
        var lab = document.createElement('label'), sp = document.createElement('span'), inp = document.createElement('input'), out = document.createElement('output');
        sp.textContent = c.label; inp.type = 'range'; inp.min = c.min; inp.max = c.max; inp.step = c.step; inp.value = c.value;
        var show = function () { out.textContent = c.fmt ? c.fmt(+inp.value) : inp.value; };
        inp.addEventListener('input', function () { vals[c.key] = +inp.value; show(); subs.forEach(function (f) { f(c.key); }); });
        lab.appendChild(sp); lab.appendChild(inp); lab.appendChild(out); ctl.appendChild(lab); show();
      } else {
        var b = document.createElement('button'); b.type = 'button'; b.textContent = c.label; b.setAttribute('aria-pressed', c.value ? 'true' : 'false');
        b.addEventListener('click', function () { if (c.type === 'button') { subs.forEach(function (f) { f(c.key); }); return; } vals[c.key] = !vals[c.key]; b.setAttribute('aria-pressed', vals[c.key] ? 'true' : 'false'); subs.forEach(function (f) { f(c.key); }); });
        if (c.type === 'button') b.removeAttribute('aria-pressed');
        ctl.appendChild(b);
      }
    });
    var cap = fig.querySelector('figcaption'); fig.insertBefore(ctl, cap || null);
    return { v: vals, on: function (f) { subs.push(f); }, set: function (o) {
      for (var k in o) { var c = cells[k]; if (!c) continue; var val = o[k], red = false; if (Array.isArray(val)) { red = val[1]; val = val[0]; } if (c.textContent !== String(val)) c.textContent = val; c.classList.toggle('s-r', !!red); } } };
  }

  // ---------------------------------------------------------------- isometric drawing
  function Iso(g, cx, cy, s) { this.g = g; this.cx = cx; this.cy = cy; this.s = s; }
  Iso.prototype.p = function (x, y, z) { var s = this.s; return [this.cx + (x - y) * 0.866 * s, this.cy + (x + y) * 0.5 * s - z * s]; };
  Iso.prototype.poly = function (pts, fill, stroke) { var g = this.g; g.beginPath(); pts.forEach(function (q, i) { i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); }); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.stroke(); } };
  Iso.prototype.box = function (x, y, z, w, d, h, col, edge) {   // a prism from (x, y, z), w along x, d along y, h up; col = [r, g, b]
    if (h <= 0) return; var P = this.p.bind(this), sh = function (k) { return 'rgb(' + col.map(function (c) { return Math.round(c * k); }).join(',') + ')'; };
    this.poly([P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)], sh(0.55), edge);   // the face towards the viewer on the left
    this.poly([P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)], sh(0.75), edge);   // and on the right
    this.poly([P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)], sh(1.0), edge);
  };
  function txt(g, s, x, y, size, col, align, bold) { g.font = (bold ? '600 ' : '') + size + 'px ' + MONO; g.fillStyle = col; g.textAlign = align || 'left'; g.fillText(s, x, y); }
  function fmt(n) { return Math.round(n).toLocaleString('en-GB'); }
  function bn(m) { var a = Math.abs(m); return (m < 0 ? '−' : '+') + (a >= 1e6 ? '$' + (a / 1e6).toFixed(2) + ' trillion' : '$' + (a / 1e3).toFixed(a < 1e4 ? 1 : 0) + ' billion'); }

  function stage(fig, draw) {
    var cv = fig.querySelector('canvas'), g = cv.getContext('2d'), W = 0, H = 0, dpr = 1, run = false, inView = false, last = 0;
    function size() { var r = cv.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; cv.width = W * dpr | 0; cv.height = H * dpr | 0; }
    size(); addEventListener('resize', size);
    function frame(now) { if (!run) return; var dt = Math.min(0.05, (now - (last || now)) / 1000); last = now; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H); draw(g, W, H, dt); requestAnimationFrame(frame); }
    function go() { var want = inView && !document.hidden; if (want && !run) { run = true; last = 0; requestAnimationFrame(frame); } else if (!want) run = false; }
    new IntersectionObserver(function (e) { inView = e[0].isIntersecting; go(); }, { rootMargin: '80px' }).observe(fig);
    document.addEventListener('visibilitychange', go);
    return cv;
  }

  var M = {};

  // ---------------------------------------------------------------- Capital II: the reproduction schemes
  // Marx's expanded reproduction (Capital II, ch. 21): Department I makes means of production, II consumer goods.
  // I accumulates a share of its surplus value at its own composition; what I makes beyond its own needs is II's constant capital next year.
  M.repro = {
    read: ['Year', 'Department I', 'Department II', 'Total product', 'Growth', 'The exchange', 'Balance'],
    ctl: [{ type: 'range', key: 'a', label: 'I accumulates', min: 0, max: 1, step: 0.01, value: 0.5, fmt: function (v) { return Math.round(v * 100) + '% of s'; } },
          { type: 'range', key: 'k1', label: 'c : v in I', min: 1, max: 8, step: 0.1, value: 4, fmt: function (v) { return v.toFixed(1) + ' : 1'; } },
          { type: 'range', key: 'k2', label: 'c : v in II', min: 1, max: 8, step: 0.1, value: 2, fmt: function (v) { return v.toFixed(1) + ' : 1'; } },
          { type: 'range', key: 'e', label: 's : v', min: 0.5, max: 3, step: 0.05, value: 1, fmt: function (v) { return Math.round(v * 100) + '%'; } },
          { type: 'range', key: 'spd', label: 'Speed', min: 0, max: 4, step: 0.1, value: 1, fmt: function (v) { return v.toFixed(1) + '×'; } },
          { type: 'button', key: 'reset', label: 'Start again' }, { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    init: function (fig) {
      var ins = instrument(fig, this), v = ins.v, st, hist, clock = 0, flow = 0;
      function reset() { st = { y: 1, c1: 4000, v1: 1000, c2: v.k2 * 750, v2: 750, note: '', bad: false }; st.c1 = v.k1 * st.v1; hist = [[1, total()]]; clock = 0; }
      function total() { return st.c1 + st.v1 * (1 + v.e) + st.c2 + st.v2 * (1 + v.e); }
      function step() {   // one year
        var s1 = v.e * st.v1, s2 = v.e * st.v2, x1 = st.c1 + st.v1 + s1;
        var acc = v.a * s1, dc1 = acc * v.k1 / (1 + v.k1), dv1 = acc / (1 + v.k1);
        var c2n = x1 - st.c1 - dc1, dc2 = c2n - st.c2, dv2 = dc2 / v.k2, need = dc2 + dv2; st.note = ''; st.bad = false;
        if (need > s2) {   // II cannot pay for all the means of production I has made: the rest goes unsold
          var can = s2, dc2b = can * v.k2 / (1 + v.k2), unsold = c2n - (st.c2 + dc2b); dc2 = dc2b; dv2 = can / (1 + v.k2);
          var cut = Math.max(0, 1 - unsold / Math.max(1, st.c1 + dc1)); dc1 = (st.c1 + dc1) * cut - st.c1; dv1 = (st.v1 + dv1) * cut - st.v1;
          st.note = 'overproduction in I: ' + fmt(unsold) + ' of means of production unsold'; st.bad = true;
        } else if (c2n < st.c2) { st.note = 'II must shrink: I leaves it ' + fmt(st.c2 - c2n) + ' short of means of production'; st.bad = true; }
        st.c1 += dc1; st.v1 += dv1; st.c2 = st.c2 + dc2; st.v2 += dv2; st.y++;
        if (st.c2 < 1 || st.v2 < 1) { st.c2 = Math.max(st.c2, 1); st.v2 = Math.max(st.v2, 1); }
        hist.push([st.y, total()]); if (hist.length > 60) hist.shift();
      }
      reset();
      ins.on(function (k) { if (k !== 'spd' && k !== 'lab') reset(); });
      var self = this;
      stage(fig, function (g, W, H, dt) {
        clock += dt * v.spd * (STILL ? 0.2 : 1); flow += dt * (STILL ? 0.1 : 1);
        if (clock > 1.6) { clock = 0; if (st.y < 400) step(); }
        var s1 = v.e * st.v1, s2 = v.e * st.v2, x1 = st.c1 + st.v1 + s1, x2 = st.c2 + st.v2 + s2;
        var hmax = Math.max(x1, x2), sc = Math.min(W / 14, H / 12), iso = new Iso(g, W * 0.42, H * 0.7, sc), k = 4.4 / hmax;
        // the floor grid
        g.lineWidth = 1; for (var i = -6; i <= 6; i++) { var a = iso.p(i, -6, 0), b = iso.p(i, 6, 0), c = iso.p(-6, i, 0), d = iso.p(6, i, 0); g.strokeStyle = FAINT; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.moveTo(c[0], c[1]); g.lineTo(d[0], d[1]); g.stroke(); }
        function tower(x, y, c, vv, s, name) {
          var z = 0; iso.box(x, y, z, 2, 2, c * k, [90, 130, 200], 'rgba(0,0,0,.3)'); z += c * k;
          iso.box(x, y, z, 2, 2, vv * k, [255, 42, 42], 'rgba(0,0,0,.3)'); z += vv * k;
          iso.box(x, y, z, 2, 2, s * k, [242, 193, 78], 'rgba(0,0,0,.3)');
          if (v.lab) { var q = iso.p(x + 2, y, c * k / 2); txt(g, 'c ' + fmt(c), q[0] + 8, q[1], 12, INK);
            q = iso.p(x + 2, y, c * k + vv * k / 2); txt(g, 'v ' + fmt(vv), q[0] + 8, q[1], 12, '#ff8a8a');
            q = iso.p(x + 2, y, c * k + vv * k + s * k / 2); txt(g, 's ' + fmt(s), q[0] + 8, q[1], 12, GOLD); }
          var t = iso.p(x + 1, y + 1, (c + vv + s) * k); txt(g, name, t[0], t[1] - 14, 12, INK, 'center', true);
        }
        tower(-4.5, -1, st.c1, st.v1, s1, 'I · MEANS OF PRODUCTION');
        tower(2.5, -1, st.c2, st.v2, s2, 'II · CONSUMER GOODS');
        // the exchange between them: I's (v + s) for II's c
        var ex1 = st.v1 + s1 * (1 - v.a) + (v.a * s1) / (1 + v.k1), ex2 = st.c2;
        function pipe(z0, z1, col, dir, label, val, up) {
          var a = iso.p(-2.5, 0, z0), b = iso.p(2.5, 0, z1), mx = (a[0] + b[0]) / 2, my = Math.min(a[1], b[1]) - 40;
          g.strokeStyle = col; g.lineWidth = 2; g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(mx, my, b[0], b[1]); g.stroke();
          for (var j = 0; j < 7; j++) { var f = (j / 7 + flow * 0.25) % 1; if (dir < 0) f = 1 - f; var X = (1 - f) * (1 - f) * a[0] + 2 * f * (1 - f) * mx + f * f * b[0], Y = (1 - f) * (1 - f) * a[1] + 2 * f * (1 - f) * my + f * f * b[1]; g.fillStyle = col; g.fillRect(X - 3, Y - 3, 6, 6); }
          if (v.lab && W >= 640) { var ty = up ? my - 40 : Math.max(a[1], b[1]) + 24, tx = up ? mx + 90 : mx; txt(g, label, tx, ty, 11, col, 'center'); txt(g, fmt(val), tx, ty + 14, 12, col, 'center', true); }
        }
        pipe(st.c1 * k + st.v1 * k * 0.5, st.c2 * k * 0.6, PINK, 1, 'I sells means of production to II', ex1, true);
        pipe(st.c1 * k * 0.3, st.c2 * k * 0.2, CYAN, -1, 'II sells consumer goods to I', ex2, false);
        // the history of the total product
        var hx = W - 230, hy = 24, hw = 200, hh = 90; g.strokeStyle = FAINT; g.strokeRect(hx, hy, hw, hh);
        txt(g, 'TOTAL PRODUCT, BY YEAR', hx, hy - 6, 10, DIM);
        var mx = Math.max.apply(null, hist.map(function (q) { return q[1]; })), mn = Math.min.apply(null, hist.map(function (q) { return q[1]; }));
        g.strokeStyle = RED; g.lineWidth = 1.6; g.beginPath(); hist.forEach(function (q, j) { var X = hx + j / Math.max(1, hist.length - 1) * hw, Y = hy + hh - (q[1] - mn) / Math.max(1, mx - mn) * (hh - 8) - 4; j ? g.lineTo(X, Y) : g.moveTo(X, Y); }); g.stroke();
        var gr = hist.length > 1 ? hist[hist.length - 1][1] / hist[hist.length - 2][1] - 1 : 0;
        ins.set({ 'Year': String(st.y), 'Department I': fmt(st.c1) + 'c + ' + fmt(st.v1) + 'v + ' + fmt(s1) + 's = ' + fmt(x1), 'Department II': fmt(st.c2) + 'c + ' + fmt(st.v2) + 'v + ' + fmt(s2) + 's = ' + fmt(x2),
                  'Total product': fmt(x1 + x2), 'Growth': (gr * 100).toFixed(1) + '% a year', 'The exchange': 'I(v + s) = ' + fmt(st.v1 + s1) + ' against IIc = ' + fmt(st.c2),
                  'Balance': st.note ? [st.note, true] : (st.v1 + s1 > st.c2 + 0.5 ? 'I(v + s) > IIc: room to expand' : 'I(v + s) = IIc: simple reproduction') });
      });
    }
  };

  // ---------------------------------------------------------------- Capital III: the falling rate of profit
  M.profit = {
    read: ['Year', 'Organic composition, c : v', 'Rate of surplus value, s : v', 'Rate of profit, the model', 'Rate of profit, US', 'US trend, 1946–2025', 'US high and low'],
    ctl: [{ type: 'range', key: 'mech', label: 'Mechanisation', min: 0, max: 5, step: 0.1, value: 2.0, fmt: function (v) { return '+' + v.toFixed(1) + '% c a year'; } },
          { type: 'range', key: 'expl', label: 'Exploitation', min: 0, max: 3, step: 0.1, value: 0.6, fmt: function (v) { return '+' + v.toFixed(1) + '% s/v a year'; } },
          { type: 'range', key: 'cheap', label: 'Cheapening of c', min: 0, max: 3, step: 0.1, value: 0.8, fmt: function (v) { return '−' + v.toFixed(1) + '% a year'; } },
          { type: 'range', key: 'spd', label: 'Speed', min: 0, max: 4, step: 0.1, value: 1, fmt: function (v) { return v.toFixed(1) + '×'; } },
          { type: 'toggle', key: 'us', label: 'US data', value: true }, { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    init: function (fig) {
      var ins = instrument(fig, this), v = ins.v, D = null, clock = 0, yr = 1946;
      fetch('/assets/models/us-profit-rate.json').then(function (r) { return r.json(); }).then(function (d) { D = d;
        var xs = d.rows.map(function (r) { return r[0]; }), ys = d.rows.map(function (r) { return r[3]; }), n = xs.length, mx = xs.reduce(function (a, b) { return a + b; }) / n, my = ys.reduce(function (a, b) { return a + b; }) / n;
        var sxy = 0, sxx = 0; for (var i = 0; i < n; i++) { sxy += (xs[i] - mx) * (ys[i] - my); sxx += (xs[i] - mx) * (xs[i] - mx); } D.slope = sxy / sxx; D.icpt = my - D.slope * mx;
        D.hi = d.rows.reduce(function (a, r) { return r[3] > a[3] ? r : a; }); D.lo = d.rows.reduce(function (a, r) { return r[3] < a[3] ? r : a; }); });
      function model(t) {   // t years after 1946: c per unit of v grows by mechanisation, falls by cheapening; s/v grows by exploitation
        var k = 4 * Math.pow((1 + v.mech / 100) / (1 + v.cheap / 100), t), e = 0.6 * Math.pow(1 + v.expl / 100, t); return { k: k, e: e, r: e / (1 + k) };
      }
      stage(fig, function (g, W, H, dt) {
        clock += dt * v.spd * (STILL ? 0.2 : 1); if (clock > 0.35) { clock = 0; yr = yr >= 2025 ? 1946 : yr + 1; }
        var t = yr - 1946, m = model(t);
        // the capital: c, v and s as blocks, in proportion
        var iso = new Iso(g, W * 0.24, H * 0.5, Math.min(W / 16, H / 9)), tot = m.k + 1 + m.e, k = 5.2 / Math.max(5.2, 1 + m.k * 0.5);
        var cw = Math.sqrt(m.k) * 1.1 * k, vw = 1.1 * k;
        iso.box(-cw - 0.3, -1, 0, cw, 2, cw * 0.9, [90, 130, 200], 'rgba(0,0,0,.3)');
        iso.box(0.3, -1, 0, vw, 2, vw * 0.9, [255, 42, 42], 'rgba(0,0,0,.3)');
        iso.box(0.3, -1, vw * 0.9, vw, 2, vw * 0.9 * m.e, [242, 193, 78], 'rgba(0,0,0,.3)');
        if (v.lab) { var q = iso.p(-cw / 2 - 0.3, 1, 0); txt(g, 'c  constant capital: machines, materials', q[0] - 10, q[1] + 22, 11, INK, 'center');
          q = iso.p(0.3 + vw, -1, vw * 0.45); txt(g, 'v  wages', q[0] + 10, q[1], 11, '#ff8a8a');
          q = iso.p(0.3 + vw, -1, vw * 0.9 * (1 + m.e / 2)); txt(g, 's  surplus value', q[0] + 10, q[1], 11, GOLD);
          q = iso.p(0, -1, Math.max(cw * 0.9, vw * 0.9 * (1 + m.e)) + 0.5); txt(g, 'r = s / (c + v) = ' + (m.r * 100).toFixed(1) + '%', q[0], q[1] - 6, 13, INK, 'center', true); }
        // the chart: model and data, 1946–2025
        var cx = W * 0.5, cy = 30, cwid = W * 0.47, ch = H - 80, X = function (y) { return cx + (y - 1946) / 79 * cwid; }, Y = function (r) { return cy + ch - r / 20 * ch; };
        g.strokeStyle = FAINT; g.lineWidth = 1; for (var p = 0; p <= 20; p += 5) { g.beginPath(); g.moveTo(cx, Y(p)); g.lineTo(cx + cwid, Y(p)); g.stroke(); txt(g, p + '%', cx - 6, Y(p) + 4, 10, DIM, 'right'); }
        for (var yy = 1950; yy <= 2020; yy += 10) txt(g, String(yy), X(yy), cy + ch + 16, 10, DIM, 'center');
        if (D && v.us) {
          g.strokeStyle = INK; g.lineWidth = 1.6; g.beginPath(); D.rows.forEach(function (r, j) { j ? g.lineTo(X(r[0]), Y(r[3])) : g.moveTo(X(r[0]), Y(r[3])); }); g.stroke();
          g.setLineDash([5, 4]); g.strokeStyle = DIM; g.beginPath(); g.moveTo(X(1946), Y(D.icpt + D.slope * 1946)); g.lineTo(X(2025), Y(D.icpt + D.slope * 2025)); g.stroke(); g.setLineDash([]);
          if (v.lab) { txt(g, 'US nonfinancial corporations', X(1990), Y(11.8), 11, INK, 'center'); }
        }
        g.strokeStyle = RED; g.lineWidth = 2; g.beginPath(); for (var y2 = 1946; y2 <= yr; y2++) { var mm = model(y2 - 1946); y2 > 1946 ? g.lineTo(X(y2), Y(mm.r * 100)) : g.moveTo(X(y2), Y(mm.r * 100)); } g.stroke();
        g.fillStyle = RED; g.beginPath(); g.arc(X(yr), Y(m.r * 100), 4, 0, 7); g.fill();
        if (v.lab) txt(g, 'the model', X(yr) + 8, Y(m.r * 100) - 8, 11, RED);
        var row = D && D.rows.find(function (r) { return r[0] === yr; });
        ins.set({ 'Year': String(yr), 'Organic composition, c : v': m.k.toFixed(2) + ' : 1', 'Rate of surplus value, s : v': Math.round(m.e * 100) + '%', 'Rate of profit, the model': [(m.r * 100).toFixed(1) + '%', m.r < 0.06],
                  'Rate of profit, US': row ? row[3].toFixed(1) + '%' : '–', 'US trend, 1946–2025': D ? (D.slope * 10 >= 0 ? '+' : '−') + Math.abs(D.slope * 10).toFixed(2) + ' points a decade' : '–',
                  'US high and low': D ? D.hi[3].toFixed(1) + '% in ' + D.hi[0] + ', ' + D.lo[3].toFixed(1) + '% in ' + D.lo[0] : '–' });
      });
    }
  };

  // ---------------------------------------------------------------- planning the world economy
  var GROUPS = [['Food', [0, 1, 2, 4]], ['Fossil fuels and mining', [3, 9]], ['Energy and water', [23, 24]], ['Housing', [26, 43]], ['Health and care', [52]], ['Education', [51]],
                ['Transport', [30, 31, 32, 33, 34]], ['Manufactured goods', [5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]], ['Finance and advertising', [40, 41, 42, 44, 47]], ['Public administration and defence', [50]]];
  M.plan = {
    read: ['World output', 'Value added', 'Biggest rise', 'Biggest fall', 'Where', 'Solved'],
    ctl: [],
    init: function (fig) {
      var spec = { read: this.read, ctl: GROUPS.map(function (gp, i) { return { type: 'range', key: 'g' + i, label: gp[0], min: -100, max: 100, step: 5, value: 0, fmt: function (v) { return (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v) + '%'; } }; }) };
      spec.ctl.push({ type: 'range', key: 'reg', label: 'Where', min: 0, max: 44, step: 1, value: 0, fmt: function (v) { return v === 0 ? 'the whole world' : (meta ? meta.countries[v - 1][1] : ''); } });
      spec.ctl.push({ type: 'button', key: 'reset', label: 'Clear' }); spec.ctl.push({ type: 'toggle', key: 'lab', label: 'Labels', value: true });
      var meta = null, ins = instrument(fig, spec), v = ins.v, n = 0, ptr, col, val, y0, xm, xt, vac, dx = null, info = '', hover = -1, order = null, solveMs = 0, iters = 0;
      var groupOf = new Int8Array(56).fill(-1); GROUPS.forEach(function (gp, i) { gp[1].forEach(function (s) { groupOf[s] = i; }); });
      Promise.all([fetch('/assets/models/wiod2014.json').then(function (r) { return r.json(); }), fetch('/assets/models/wiod2014.bin').then(function (r) { return r.arrayBuffer(); })]).then(function (res) {
        meta = res[0]; var b = res[1], h = new Uint32Array(b, 0, 4); n = h[0]; var nnz = h[1], o = 16;
        ptr = new Uint32Array(b, o, n + 1); o += (n + 1) * 4; col = new Uint16Array(b, o, nnz); o += nnz * 2; var q = new Uint16Array(b, o, nnz); o += nnz * 2; if (o % 4) o += 4 - o % 4;
        val = new Float32Array(nnz); for (var i = 0; i < nnz; i++) val[i] = Math.exp(meta.lo + q[i] / 65535 * (-meta.lo));
        var f = new Float32Array(b.slice(o)); y0 = f.subarray(0, n); xm = f.subarray(n, 2 * n); xt = f.subarray(2 * n, 3 * n); vac = f.subarray(3 * n, 4 * n);
        var tot = []; for (var c = 0; c < 44; c++) { var s = 0; for (var j = 0; j < 56; j++) s += xt[c * 56 + j]; tot.push([c, s]); } order = tot.sort(function (a, b) { return b[1] - a[1]; }).map(function (q) { return q[0]; });
        solve(); var rg = fig.querySelectorAll('.s-ctl input')[GROUPS.length]; if (rg) rg.dispatchEvent(new Event('input'));
      });
      function solve() {   // dx = A dx + dy, by Jacobi iteration on the sparse rows: the Leontief inverse without ever forming it
        if (!n) return; var t0 = performance.now(), dy = new Float64Array(n), any = false;
        for (var i = 0; i < n; i++) { var gi = groupOf[i % 56], c = (i / 56) | 0; if (gi < 0) continue; var pct = v['g' + gi]; if (!pct) continue; if (v.reg && c !== v.reg - 1) continue; dy[i] = y0[i] * pct / 100; any = true; }
        var x = new Float64Array(n), nx = new Float64Array(n); x.set(dy); iters = 0;
        if (any) for (var it = 0; it < 200; it++) { var diff = 0, norm = 0; for (i = 0; i < n; i++) { var s = dy[i]; for (var k = ptr[i]; k < ptr[i + 1]; k++) s += val[k] * x[col[k]]; nx[i] = s; diff += Math.abs(s - x[i]); norm += Math.abs(s); } var tmp = x; x = nx; nx = tmp; iters = it + 1; if (diff <= 1e-7 * Math.max(norm, 1)) break; }
        for (i = 0; i < n; i++) if (x[i] < -xt[i]) x[i] = -xt[i];   // an industry cannot make less than nothing
        dx = x; solveMs = performance.now() - t0;
      }
      ins.on(function (k) { if (k === 'reset') { GROUPS.forEach(function (gp, i) { v['g' + i] = 0; }); fig.querySelectorAll('.s-ctl input').forEach(function (inp, i) { if (i < GROUPS.length) { inp.value = 0; inp.dispatchEvent(new Event('input')); } }); }
        if (k !== 'lab') solve(); });
      var cv = stage(fig, function (g, W, H) {
        if (!dx || !order) { txt(g, 'Loading the world economy…', W / 2, H / 2, 13, DIM, 'center'); return; }
        var small = W < 640, RX = small ? 12 : 44, SX = 56, s = small ? Math.min(W / 64, H * 0.7 / 34) : Math.min(W / 118, H * 0.66 / 50), iso = new Iso(g, small ? W / 2 - (SX - RX) / 2 * 0.866 * s : W * 0.43, small ? (H - (SX + RX) * 0.5 * s) / 2 + 40 : H * 0.17, s);
        // the plate
        iso.poly([iso.p(0, 0, 0), iso.p(SX, 0, 0), iso.p(SX, RX, 0), iso.p(0, RX, 0)], 'rgba(120,170,255,.04)', FAINT);
        var hz = []; for (var r = RX - 1; r >= 0; r--) hz.push(r);
        var best = [-1, 0], worst = [-1, 0], DX = 0, DV = 0; for (var i = 0; i < n; i++) { DX += dx[i]; DV += dx[i] * vac[i]; if (dx[i] > best[1]) best = [i, dx[i]]; if (dx[i] < worst[1]) worst = [i, dx[i]]; }
        // bars, drawn back to front: each is an industry in a country, height its change in output, as a share of what it made in 2014
        for (var row = 0; row < RX; row++) {
          var c = order[row];
          for (var sx = 0; sx < SX; sx++) {
            var i2 = c * 56 + sx, base = Math.max(xt[i2], 1), rel = xt[i2] < 200 ? 0 : dx[i2] / base, h = Math.min(14, Math.abs(rel) * 12);
            var colr = rel >= 0 ? [255, 60, 60] : [127, 227, 255];
            if (h < 0.04) { if (i2 === hover) iso.box(sx + 0.1, row + 0.1, 0, 0.8, 0.8, 0.05, [255, 255, 255]); continue; }
            iso.box(sx + 0.12, row + 0.12, 0, 0.76, 0.76, h, i2 === hover ? [255, 255, 255] : colr, null);
          }
        }
        if (v.lab && !small) {
          var lx = iso.p(SX, 0, 0)[0] + 40, ly = iso.p(SX, 0, 0)[1] + 10;   // the six biggest economies, on leaders to their rows
          for (var rr = 0; rr < 6; rr++) { var p0 = iso.p(SX + 0.3, rr + 0.5, 0), Ly = ly + rr * 15; g.strokeStyle = FAINT; g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(lx - 6, Ly - 4); g.stroke(); txt(g, meta.countries[order[rr]][1], lx, Ly, 10, DIM); }
          txt(g, 'then 38 more, by size', lx, ly + 6 * 15, 10, FAINT);
          GROUPS.forEach(function (gp, gi) { var sx0 = gp[1][0], pp = iso.p(sx0 + 0.5, RX + 0.6, 0); g.save(); g.translate(pp[0], pp[1]); g.rotate(-0.52); txt(g, gp[0], -4, 10, 9.5, gi === 0 ? DIM : DIM, 'right'); g.restore(); });
          txt(g, small ? 'The 12 biggest economies. Bar: change in output, share of 2014.' : 'Each bar: one industry in one economy. Height: change in its output, as a share of its 2014 output (full height = 100%+).', 16, H - 16, small ? 10 : 11, DIM);
        }
        if (!iters) txt(g, small ? 'Move a dial below.' : 'Move a dial below to change what the world wants.', W / 2, H * 0.2, small ? 12 : 14, '#FF2A2A', 'center');
        if (hover >= 0) { var hc = (hover / 56) | 0, hs = hover % 56; info = meta.sectors[hs] + ', ' + meta.countries[hc][1] + ': ' + bn(dx[hover]) + ' (' + (dx[hover] / Math.max(xt[hover], 1) * 100).toFixed(1) + '%)'; }
        var nm = function (q) { return q[0] < 0 || Math.abs(q[1]) < 1 ? 'none' : meta.sectors[q[0] % 56] + ', ' + meta.countries[(q[0] / 56) | 0][1] + ', ' + bn(q[1]); };
        ins.set({ 'World output': bn(DX) + ' (' + (DX / (meta.world_x * 1e6) * 100).toFixed(2) + '%)', 'Value added': bn(DV), 'Biggest rise': nm(best), 'Biggest fall': nm(worst),
                  'Where': hover >= 0 ? info : 'point at a bar', 'Solved': iters ? iters + ' rounds, ' + solveMs.toFixed(0) + ' ms, on this device' : 'nothing asked yet' });
        cv._iso = iso;
      });
      cv.addEventListener('pointermove', function (e) { var iso = cv._iso; if (!iso || !order) return; var r = cv.getBoundingClientRect(), X = e.clientX - r.left - iso.cx, Y = e.clientY - r.top - iso.cy;
        var a = X / (0.866 * iso.s), b = Y / (0.5 * iso.s), x = (a + b) / 2, y = (b - a) / 2; var sx = Math.floor(x), row = Math.floor(y);
        hover = sx >= 0 && sx < 56 && row >= 0 && row < (cv.clientWidth < 640 ? 12 : 44) ? order[row] * 56 + sx : -1; });
      cv.addEventListener('pointerleave', function () { hover = -1; });
    }
  };


  // ---------------------------------------------------------------- Capital III, part 2: values into prices of production
  // Marx's own table (Capital III, ch. 9): five capitals of 100, rate of surplus value 100%, different compositions and turnover.
  var CAPS = [['I', 80, 20, 50], ['II', 70, 30, 51], ['III', 60, 40, 51], ['IV', 85, 15, 40], ['V', 95, 5, 10]];   // name, c, v, c used up
  M.prices = {
    read: ['Average rate of profit', 'Total value', 'Total price', 'Surplus value made', 'Profit paid out', 'Biggest gain', 'Biggest loss'],
    ctl: [{ type: 'range', key: 'e', label: 's : v', min: 0.2, max: 3, step: 0.05, value: 1, fmt: function (v) { return Math.round(v * 100) + '%'; } },
          { type: 'range', key: 'mix', label: 'Competition', min: 0, max: 1, step: 0.01, value: 1, fmt: function (v) { return v === 0 ? 'none: sold at value' : v === 1 ? 'full: profit equalised' : Math.round(v * 100) + '%'; } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    init: function (fig) {
      var ins = instrument(fig, this), v = ins.v, show = 0;
      ins.on(function () {});
      stage(fig, function (g, W, H, dt) {
        show += (v.mix - show) * Math.min(1, dt * 3);
        var e = v.e, rows = CAPS.map(function (c) { var s = c[2] * e, cost = c[3] + c[2]; return { n: c[0], c: c[1], v: c[2], cu: c[3], s: s, val: cost + s, cost: cost }; });
        var S = rows.reduce(function (a, r) { return a + r.s; }, 0), K = rows.reduce(function (a, r) { return a + r.c + r.v; }, 0), rbar = S / K;
        rows.forEach(function (r) { r.pp = r.cost + rbar * (r.c + r.v); r.p = r.val + (r.pp - r.val) * show; r.d = r.pp - r.val; });
        var sc = Math.min(W / 14.5, H / 9), iso = new Iso(g, W * 0.1, H * 0.72, sc), mx = Math.max.apply(null, rows.map(function (r) { return Math.max(r.val, r.pp); })), k = 4.6 / mx;
        g.lineWidth = 1; for (var i = -1; i <= 9; i++) { var a = iso.p(i, -i - 1.5, 0), b = iso.p(i + 3, -i + 1.5, 0); g.strokeStyle = FAINT; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
        rows.forEach(function (r, j) {
          var x = j * 1.75, y = -j * 1.75, z = 0;
          iso.box(x, y, z, 1.5, 1.5, r.cu * k, [90, 130, 200], 'rgba(0,0,0,.3)'); z += r.cu * k;
          iso.box(x, y, z, 1.5, 1.5, r.v * k, [255, 42, 42], 'rgba(0,0,0,.3)'); z += r.v * k;
          var top = r.p - r.cost;   // what the capital takes as profit at the price it sells at
          iso.box(x, y, z, 1.5, 1.5, Math.max(0, top) * k, show > 0.5 ? [242, 193, 78] : [242, 193, 78], 'rgba(0,0,0,.3)');
          var ghost = iso.p(x + 0.75, y + 0.75, (r.cost + r.s) * k);   // where its own surplus value would have reached
          if (Math.abs(r.d) * show > 0.5) { g.strokeStyle = r.d > 0 ? '#34CFB0' : '#FF2A2A'; g.setLineDash([4, 3]); g.beginPath(); var q = iso.p(x + 1.5, y, (r.cost + r.s) * k); g.moveTo(q[0] - 1.5 * 0.866 * sc * 2, q[1]); g.lineTo(q[0] + 8, q[1]); g.stroke(); g.setLineDash([]); }
          var t = iso.p(x + 0.75, y + 0.75, Math.max(r.p, r.val) * k);
          txt(g, r.n, t[0], t[1] - 30, 14, INK, 'center', true);
          if (v.lab) { txt(g, 'c ' + r.c + ' · v ' + r.v, t[0], t[1] - 14, 10, DIM, 'center'); var bt = iso.p(x + 0.75, y + 1.5, 0); txt(g, (r.d >= 0 ? '+' : '−') + Math.abs(r.d * show).toFixed(0), bt[0], bt[1] + 22, 13, r.d >= 0 ? '#34CFB0' : RED, 'center', true); }
        });
        if (v.lab) { txt(g, 'blue: machines and materials used up · red: wages · gold: profit taken', 16, H - 14, 11, DIM); txt(g, 'Under each: surplus value gained or lost in the averaging', W - 16, H - 14, 11, DIM, 'right'); }
        var best = rows.reduce(function (a, r) { return r.d > a.d ? r : a; }), worst = rows.reduce(function (a, r) { return r.d < a.d ? r : a; });
        var TV = rows.reduce(function (a, r) { return a + r.val; }, 0), TP = rows.reduce(function (a, r) { return a + r.p; }, 0);
        ins.set({ 'Average rate of profit': (rbar * 100).toFixed(1) + '%', 'Total value': TV.toFixed(0), 'Total price': TP.toFixed(0) + (Math.abs(TP - TV) < 0.5 ? ' (the same)' : ''),
                  'Surplus value made': S.toFixed(0), 'Profit paid out': (TP - rows.reduce(function (a, r) { return a + r.cost; }, 0)).toFixed(0),
                  'Biggest gain': best.n + ', machine-heavy: +' + (best.d * show).toFixed(0), 'Biggest loss': [worst.n + ', labour-heavy: −' + Math.abs(worst.d * show).toFixed(0), true] });
      });
    }
  };

  // ---------------------------------------------------------------- Capital I: the working day
  M.day = {
    read: ['Working day', 'Paying for the wage', 'Unpaid', 'Rate of surplus value', 'Of a 40-hour week', 'Where it comes from'],
    ctl: [{ type: 'range', key: 'L', label: 'Length of the day', min: 4, max: 16, step: 0.25, value: 8, fmt: function (v) { return v.toFixed(2).replace(/\.00$/, '').replace(/\.?0+$/, '') + ' h'; } },
          { type: 'range', key: 'n0', label: 'Hours to make the wage', min: 1, max: 10, step: 0.1, value: 4.5, fmt: function (v) { return v.toFixed(1) + ' h'; } },
          { type: 'range', key: 'prod', label: 'Productivity of wage goods', min: 0.5, max: 3, step: 0.05, value: 1, fmt: function (v) { return '×' + v.toFixed(2); } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    init: function (fig) {
      var ins = instrument(fig, this), v = ins.v, rot = 0;
      stage(fig, function (g, W, H, dt) {
        rot += dt * 0.25 * (STILL ? 0 : 1);
        var nec = Math.min(v.L, v.n0 / v.prod), sur = Math.max(0, v.L - nec), cx = W * 0.32, cy = H * 0.52, R = Math.min(W * 0.26, H * 0.4);
        // the day as a dial of 24 hours: work starts at the top
        g.strokeStyle = FAINT; g.lineWidth = 1; g.beginPath(); g.arc(cx, cy, R + 14, 0, 7); g.stroke();
        for (var h = 0; h < 24; h++) { var a = -Math.PI / 2 + h / 24 * 2 * Math.PI, r1 = R + 8, r2 = R + (h % 6 ? 14 : 22); g.strokeStyle = h % 6 ? FAINT : DIM; g.beginPath(); g.moveTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); g.lineTo(cx + Math.cos(a) * r2, cy + Math.sin(a) * r2); g.stroke(); if (!(h % 6)) txt(g, String(h), cx + Math.cos(a) * (R + 36), cy + Math.sin(a) * (R + 36) + 4, 11, DIM, 'center'); }
        function arc(h0, h1, col, w) { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.arc(cx, cy, R - w / 2, -Math.PI / 2 + h0 / 24 * 2 * Math.PI, -Math.PI / 2 + h1 / 24 * 2 * Math.PI); g.stroke(); }
        arc(0, 24, 'rgba(241,238,234,.06)', R * 0.42);
        arc(0, nec, '#5A82C8', R * 0.42); arc(nec, v.L, RED, R * 0.42);
        g.lineWidth = 1;
        var hand = -Math.PI / 2 + ((rot % 1) * v.L) / 24 * 2 * Math.PI; g.strokeStyle = INK; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(hand) * (R - 4), cy + Math.sin(hand) * (R - 4)); g.stroke();
        txt(g, (sur / nec * 100).toFixed(0) + '%', cx, cy + 8, Math.max(22, R * 0.22), INK, 'center', true);
        txt(g, 's : v', cx, cy + 8 + Math.max(16, R * 0.12), 11, DIM, 'center');
        if (v.lab) {
          var am = -Math.PI / 2 + nec / 2 / 24 * 2 * Math.PI; txt(g, 'paid: ' + nec.toFixed(1) + ' h', cx + Math.cos(am) * (R + 60), cy + Math.sin(am) * (R + 60), 12, '#8FB0E6', 'center');
          var as = -Math.PI / 2 + (nec + sur / 2) / 24 * 2 * Math.PI; txt(g, 'unpaid: ' + sur.toFixed(1) + ' h', cx + Math.cos(as) * (R + 64), cy + Math.sin(as) * (R + 64), 12, RED, 'center');
        }
        // the two roads to more surplus value
        var bx = W * 0.62, bw = W * 0.34, by = H * 0.24, bh = 26;
        function bar(y, label, n, l, note) { txt(g, label, bx, y - 8, 11, DIM); var u = bw / 16; g.fillStyle = '#5A82C8'; g.fillRect(bx, y, n * u, bh); g.fillStyle = RED; g.fillRect(bx + n * u, y, (l - n) * u, bh); g.strokeStyle = FAINT; g.strokeRect(bx, y, 16 * u, bh); txt(g, note, bx, y + bh + 16, 11, INK); }
        bar(by, 'NOW', nec, v.L, nec.toFixed(1) + ' paid + ' + sur.toFixed(1) + ' unpaid');
        bar(by + 90, 'ABSOLUTE: TWO HOURS LONGER', nec, Math.min(16, v.L + 2), 'the same pay, ' + (Math.min(16, v.L + 2) - nec).toFixed(1) + ' unpaid');
        bar(by + 180, 'RELATIVE: WAGE GOODS TWICE AS CHEAP', nec / 2, v.L, 'the same day, ' + (v.L - nec / 2).toFixed(1) + ' unpaid');
        ins.set({ 'Working day': v.L + ' h', 'Paying for the wage': nec.toFixed(1) + ' h', 'Unpaid': [sur.toFixed(1) + ' h', sur > nec], 'Rate of surplus value': (sur / nec * 100).toFixed(0) + '%',
                  'Of a 40-hour week': (40 * nec / v.L).toFixed(1) + ' h for you, ' + (40 * sur / v.L).toFixed(1) + ' h for them',
                  'Where it comes from': v.prod > 1.01 ? 'relative: cheaper necessities' : v.L > 8.01 ? 'absolute: a longer day' : 'the wage bargain as it stands' });
      });
    }
  };

  // ---------------------------------------------------------------- Goodwin's growth cycle (1967), beside the US since 1950
  M.goodwin = {
    read: ['Year', 'US wage share', 'US employment', 'Model: wage share at rest', 'Model: employment at rest', 'Model: one cycle'],
    ctl: [{ type: 'range', key: 'sig', label: 'Capital : output', min: 1.5, max: 5, step: 0.05, value: 3, fmt: function (v) { return v.toFixed(2); } },
          { type: 'range', key: 'sp', label: 'Profit reinvested', min: 0.1, max: 0.6, step: 0.01, value: 0.24, fmt: function (v) { return Math.round(v * 100) + '%'; } },
          { type: 'range', key: 'rho', label: 'Workers’ bargaining power', min: 0.3, max: 3, step: 0.05, value: 1, fmt: function (v) { return '×' + v.toFixed(2); } },
          { type: 'range', key: 'spd', label: 'Speed', min: 0, max: 4, step: 0.1, value: 1, fmt: function (v) { return v.toFixed(1) + '×'; } },
          { type: 'toggle', key: 'us', label: 'US data', value: true }, { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    init: function (fig) {
      var ins = instrument(fig, this), v = ins.v, D = null, clock = 0, idx = 0, orbit = [], key = '', period = 0;
      fetch('/assets/models/us-goodwin.json').then(function (r) { return r.json(); }).then(function (d) { D = d.rows; });
      var A = 0.02, B = 0.01, VSTAR = 0.94;   // productivity growth, labour-force growth, employment at rest (the US mean since 1950)
      function solve() {   // integrate one closed orbit through the 1950 point
        var gam = v.rho * VSTAR - A, u = 0.628, e = 0.948, dt = 0.02, pts = [], t = 0, crossed = 0, lastSign = 0, ustar = 1 - v.sig * (A + B) / v.sp;
        for (var i = 0; i < 40000; i++) {
          var du = u * (v.rho * e - gam - A), de = e * (v.sp * (1 - u) / v.sig - (A + B));
          u += du * dt; e += de * dt; t += dt; if (i % 4 === 0) pts.push([e, u]);
          var sgn = u > ustar ? 1 : -1; if (lastSign && sgn !== lastSign && e > VSTAR) { crossed++; if (crossed === 1) var t0 = t; else if (crossed === 2) { period = t - t0; break; } } lastSign = sgn;
          if (u < 0 || e < 0 || u > 2 || e > 2) break;
        }
        orbit = pts;
      }
      stage(fig, function (g, W, H, dt) {
        var kk = v.sig + '|' + v.sp + '|' + v.rho; if (kk !== key) { key = kk; solve(); }
        clock += dt * v.spd * (STILL ? 0.2 : 1); if (D && clock > 0.25) { clock = 0; idx = (idx + 1) % D.length; }
        var x0 = 70, x1 = W - 30, y0 = 30, y1 = H - 50, EX = [0.89, 0.98], UY = [0.55, 0.67];
        var X = function (e) { return x0 + (e - EX[0]) / (EX[1] - EX[0]) * (x1 - x0); }, Y = function (u) { return y1 - (u - UY[0]) / (UY[1] - UY[0]) * (y1 - y0); };
        g.strokeStyle = FAINT; g.lineWidth = 1;
        for (var e = 0.90; e <= 0.98; e += 0.02) { g.beginPath(); g.moveTo(X(e), y0); g.lineTo(X(e), y1); g.stroke(); txt(g, Math.round(e * 100) + '%', X(e), y1 + 18, 10, DIM, 'center'); }
        for (var u = 0.56; u <= 0.665; u += 0.02) { g.beginPath(); g.moveTo(x0, Y(u)); g.lineTo(x1, Y(u)); g.stroke(); txt(g, Math.round(u * 100) + '%', x0 - 8, Y(u) + 4, 10, DIM, 'right'); }
        txt(g, 'EMPLOYMENT RATE →', x1, y1 + 36, 10, DIM, 'right'); txt(g, '↑ WAGE SHARE OF OUTPUT', x0, y0 - 12, 10, DIM);
        g.strokeStyle = RED; g.lineWidth = 2; g.beginPath(); orbit.forEach(function (p, i) { i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1])); }); g.stroke();
        var ustar = 1 - v.sig * (A + B) / v.sp; g.fillStyle = RED; g.beginPath(); g.arc(X(VSTAR), Y(ustar), 4, 0, 7); g.fill();
        if (v.lab) txt(g, 'the model: wages rise with employment, profits and so investment fall, jobs go, wages fall…', x0 + 10, y1 - 10, 11, RED);
        if (D && v.us) {
          for (var i = 0; i <= idx; i++) { var r = D[i], a = 0.25 + 0.75 * i / D.length; g.fillStyle = 'rgba(241,238,234,' + a.toFixed(2) + ')'; g.beginPath(); g.arc(X(r[2]), Y(r[1]), 3, 0, 7); g.fill(); if (i) { var q = D[i - 1]; g.strokeStyle = 'rgba(241,238,234,' + (a * 0.5).toFixed(2) + ')'; g.beginPath(); g.moveTo(X(q[2]), Y(q[1])); g.lineTo(X(r[2]), Y(r[1])); g.stroke(); } }
          var c = D[idx]; g.strokeStyle = INK; g.beginPath(); g.arc(X(c[2]), Y(c[1]), 7, 0, 7); g.stroke(); txt(g, String(c[0]), X(c[2]) + 10, Y(c[1]) - 8, 12, INK, 'left', true);
          if (v.lab) [1953, 1970, 1982, 2000, 2009, 2023].forEach(function (yy) { var r = D.find(function (q) { return q[0] === yy; }); if (r && D.indexOf(r) <= idx) txt(g, yy, X(r[2]) + 6, Y(r[1]) + 14, 10, DIM); });
        }
        var cur = D ? D[idx] : null;
        ins.set({ 'Year': cur ? String(cur[0]) : '–', 'US wage share': cur ? (cur[1] * 100).toFixed(1) + '%' : '–', 'US employment': cur ? (cur[2] * 100).toFixed(1) + '%' : '–',
                  'Model: wage share at rest': (ustar * 100).toFixed(1) + '%', 'Model: employment at rest': (VSTAR * 100).toFixed(0) + '%', 'Model: one cycle': period ? period.toFixed(0) + ' years' : 'no cycle' });
      });
    }
  };

  Array.prototype.forEach.call(document.querySelectorAll('figure.md[data-md]'), function (fig) { var m = M[fig.getAttribute('data-md')]; if (m) m.init(fig); });
})();
