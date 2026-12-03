/* The planning engine. Input-output planning on the real US economy (BEA, 2019, 71 industries):
   gross output x = (I − A)⁻¹ y for a chosen final demand y, labour needed = l · x.
   And a scale test: a synthetic economy of tens of thousands of industries solved by iteration, on this device. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var box = $('pl-app'); if (!box) return;
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function bn(m) { var b = m / 1e6; return b >= 1 ? '$' + b.toFixed(2) + ' trillion' : '$' + Math.round(m / 1e3).toLocaleString() + ' billion'; }

  fetch('/assets/plan/us2019.json').then(function (r) { return r.json(); }).then(function (D) {
    var HT = D.hours_total || 260.5e9, n = D.codes.length, G = D.groups, A = D.A, LW = D.l, LH = D.h || D.l, l = LH, unit = D.h ? 'hours' : 'wages', fd = D.fd.map(function (v) { return Math.max(0, v); });
    var compTotal = D.comp.reduce(function (a, b) { return a + b; }, 0);
    // LU of (I − A), once
    var M = [], i, j, k;
    for (i = 0; i < n; i++) { M.push(new Float64Array(n)); for (j = 0; j < n; j++) M[i][j] = (i === j ? 1 : 0) - A[i][j]; }
    var piv = new Int32Array(n);
    for (k = 0; k < n; k++) {
      var p = k, mx = Math.abs(M[k][k]);
      for (i = k + 1; i < n; i++) if (Math.abs(M[i][k]) > mx) { mx = Math.abs(M[i][k]); p = i; }
      piv[k] = p; if (p !== k) { var t = M[k]; M[k] = M[p]; M[p] = t; }
      for (i = k + 1; i < n; i++) { var f = M[i][k] / M[k][k]; M[i][k] = f; if (f) for (j = k + 1; j < n; j++) M[i][j] -= f * M[k][j]; }
    }
    function solve(y) {
      var b = Float64Array.from(y), x = new Float64Array(n);
      for (k = 0; k < n; k++) { var t = b[piv[k]]; b[piv[k]] = b[k]; b[k] = t; }
      for (i = 0; i < n; i++) { var s = b[i]; for (j = 0; j < i; j++) s -= M[i][j] * b[j]; b[i] = s; }
      for (i = n - 1; i >= 0; i--) { var s2 = b[i]; for (j = i + 1; j < n; j++) s2 -= M[i][j] * x[j]; x[i] = s2 / M[i][i]; }
      return x;
    }
    // labour embodied per dollar of each product: v = l (I − A)⁻¹, by solving the transposed system with the identity's columns
    var embH = new Float64Array(n), embW = new Float64Array(n);
    (function () { for (var c = 0; c < n; c++) { var e = new Float64Array(n); e[c] = 1; var col = solve(e), s = 0, w = 0; for (var r = 0; r < n; r++) { s += LH[r] * col[r]; w += LW[r] * col[r]; } embH[c] = s; embW[c] = w; } })();
    var embodied = embH;
    var x0 = solve(fd), L0 = 0;
    function base() { L0 = 0; for (i = 0; i < n; i++) L0 += l[i] * x0[i]; }
    base();

    // the controls
    var share = G.map(function () { return 100; });
    // a plan lives in the address: #health=150&military=0 (groups left out stay at 100%)
    function fromHash() {
      var h = location.hash.slice(1); if (!h) return false;
      var got = false;
      h.split('&').forEach(function (kv) { var m = kv.split('='), gi = G.findIndex(function (g) { return g[0] === m[0]; }), v = parseInt(m[1], 10); if (gi >= 0 && v >= 0 && v <= 200) { share[gi] = Math.round(v / 5) * 5; got = true; } });
      return got;
    }
    function toHash() {
      var parts = []; G.forEach(function (g, gi) { if (share[gi] !== 100) parts.push(g[0] + '=' + share[gi]); });
      try { history.replaceState(null, '', parts.length ? '#' + parts.join('&') : location.pathname); } catch (e) {}
    }
    var shared = fromHash();
    var PRESETS = {
      today: { label: 'As it is', v: {} },
      disarm: { label: 'Disarm', v: { military: 0 } },
      care: { label: 'Care first', v: { health: 150, public: 140, finance: 40, military: 30 } },
      needs: { label: 'Needs, not profit', v: { food: 110, housing: 140, health: 140, public: 130, transport: 110, finance: 15, military: 0, culture: 90 } },
      shorter: { label: 'Same goods, no finance or arms', v: { finance: 0, military: 0 } }
    };
    var ctl = $('pl-ctl');
    ctl.innerHTML = '<div class="pl-pre" role="group" aria-label="Start from">' + Object.keys(PRESETS).map(function (k) { return '<button type="button" data-p="' + k + '">' + esc(PRESETS[k].label) + '</button>'; }).join('') + '</div>' +
      G.map(function (g, gi) {
        var base = 0; for (i = 0; i < n; i++) if (D.group[i] === gi) base += fd[i];
        return '<div class="pl-s" style="--c:' + g[2] + '"><label for="pl-' + g[0] + '"><span>' + esc(g[1]) + '</span><b id="pl-v-' + g[0] + '">100%</b></label><input type="range" id="pl-' + g[0] + '" min="0" max="200" step="5" value="' + share[gi] + '" data-g="' + gi + '"><small>' + bn(base) + ' of final use today</small></div>';
      }).join('') + (D.h ? '<div class="pl-pre pl-unit" role="group" aria-label="Count labour as"><span>Count labour as</span><button type="button" data-u="hours" aria-pressed="true">Hours worked</button><button type="button" data-u="wages" aria-pressed="false">Wages paid</button></div>' : '') + '<p class="pl-share"><button type="button" id="pl-copy">Copy a link to this plan</button> <span id="pl-copied" aria-live="polite"></span></p>';
    $('pl-copy').addEventListener('click', function () {
      toHash(); var u = location.href, ok = function () { $('pl-copied').textContent = 'Copied.'; setTimeout(function () { $('pl-copied').textContent = ''; }, 2500); };
      if (navigator.share && matchMedia('(pointer: coarse)').matches) navigator.share({ title: 'My plan for the economy', url: u }).catch(function () {});
      else if (navigator.clipboard) navigator.clipboard.writeText(u).then(ok, function () { prompt('Copy this link', u); }); else prompt('Copy this link', u);
    });
    ctl.addEventListener('input', function (e) { var gi = e.target.getAttribute('data-g'); if (gi == null) return; share[+gi] = +e.target.value; run(); });
    ctl.addEventListener('click', function (e) {
      var u = e.target.closest('[data-u]');
      if (u) { unit = u.getAttribute('data-u'); l = unit === 'hours' ? LH : LW; embodied = unit === 'hours' ? embH : embW; base();
        ctl.querySelectorAll('[data-u]').forEach(function (x) { x.setAttribute('aria-pressed', x === u ? 'true' : 'false'); }); run(); emb(); return; }
      var b = e.target.closest('[data-p]'); if (!b) return; var p = PRESETS[b.getAttribute('data-p')].v;
      G.forEach(function (g, gi) { share[gi] = p[g[0]] != null ? p[g[0]] : 100; $('pl-' + g[0]).value = share[gi]; });
      run();
    });

    function run() {
      var t0 = performance.now(), y = new Float64Array(n);
      for (i = 0; i < n; i++) y[i] = fd[i] * share[D.group[i]] / 100;
      var x = solve(y), L = 0; for (i = 0; i < n; i++) L += l[i] * x[i];
      var ms = performance.now() - t0;
      G.forEach(function (g, gi) { $('pl-v-' + g[0]).textContent = share[gi] + '%'; });
      toHash();
      // labour by group, today and in the plan
      var lg = G.map(function () { return 0; }), lg0 = G.map(function () { return 0; });
      for (i = 0; i < n; i++) { lg[D.group[i]] += l[i] * x[i]; lg0[D.group[i]] += l[i] * x0[i]; }
      var mx = Math.max.apply(null, lg.concat(lg0)) || 1;
      var ch = []; for (i = 0; i < n; i++) if (x0[i] > 1000) ch.push([i, x[i] / x0[i]]);
      ch.sort(function (a, b) { return b[1] - a[1]; });
      var up = ch.filter(function (c) { return c[1] > 1.005; }).slice(0, 6), down = ch.filter(function (c) { return c[1] < 0.995; }).slice(-6).reverse();
      var pct = L / L0 * 100, free = 100 - pct;
      $('pl-out').innerHTML =
        '<p class="pl-big">This plan needs <b>' + pct.toFixed(1) + '%</b> of the ' + (unit === 'hours' ? 'hours of work' : 'labour, counted in wages,') + ' the economy uses today.</p>' +
        (unit === 'hours' ? '<p class="pl-sub">' + (L / L0 * HT / 1e9).toFixed(0) + ' billion hours a year, against ' + (HT / 1e9).toFixed(0) + ' billion worked in 2019: ' + (free > 0.5 ? 'a working week of about ' + (40 * pct / 100).toFixed(1) + ' hours instead of 40, for the same workforce.' : free < -0.5 ? 'about ' + (40 * pct / 100).toFixed(1) + ' hours a week instead of 40, unless more people work or methods improve.' : 'about the same working week.') + '</p>' : '') +
        '<p class="pl-sub">' + (unit === 'hours' ? '' : free > 0.5 ? 'The rest, ' + free.toFixed(1) + '%, could go to shorter hours or to raising other targets.' : free < -0.5 ? 'It needs ' + (-free).toFixed(1) + '% more labour than today: longer hours, more workers or more productive methods.' : 'About the same labour as today.') +
        ' Solved for all 71 industries in ' + (ms < 1 ? 'under a millisecond' : ms.toFixed(1) + ' ms') + '.</p>' +
        '<h3>Labour by sector of final use, today and in the plan</h3><ul class="pl-bars">' + G.map(function (g, gi) {
          return '<li style="--c:' + g[2] + '"><span>' + esc(g[1]) + '</span><span class="tr"><i class="t" style="width:' + (lg0[gi] / mx * 100).toFixed(1) + '%"></i><i class="p" style="width:' + (lg[gi] / mx * 100).toFixed(1) + '%"></i></span><em>' + (lg0[gi] ? Math.round(lg[gi] / lg0[gi] * 100) : 0) + '%</em></li>';
        }).join('') + '</ul><p class="pl-key"><i class="t"></i> today <i class="p"></i> the plan</p>' +
        '<div class="pl-two"><div><h3>Industries that must grow</h3>' + (up.length ? '<ol>' + up.map(function (c) { return '<li>' + esc(D.names[c[0]]) + ' <b>+' + Math.round((c[1] - 1) * 100) + '%</b></li>'; }).join('') + '</ol>' : '<p class="pl-n">None.</p>') + '</div>' +
        '<div><h3>Industries freed</h3>' + (down.length ? '<ol>' + down.map(function (c) { return '<li>' + esc(D.names[c[0]]) + ' <b>−' + Math.round((1 - c[1]) * 100) + '%</b></li>'; }).join('') + '</ol>' : '<p class="pl-n">None.</p>') + '</div></div>' +
        '<p class="pl-n">Each industry\'s output includes everything the others need from it: cutting arms also cuts the steel, chips and fuel that went into them.</p>';
    }
    run();
    if (shared) box.scrollIntoView({ block: 'start' });

    /* ---- the best plan: Kantorovich's problem, solved as a linear programme ----
       Choose how much of each kind of final use to make (s_g, as a share of today's), to get the most of what society
       values most, without more working hours than allowed, without any industry growing faster than it can, and
       within a ceiling on oil, gas and refining. Shops and distribution travel with the goods and food they deliver. */
    (function optimiser() {
      var ob = $('pl-opt'); if (!ob || !window.TIALP) return;
      var gid = G.map(function (g) { return g[0]; }), TR = gid.indexOf('trade');
      var base = G.map(function (g, gi) { var s = 0; for (var q = 0; q < n; q++) if (D.group[q] === gi) s += fd[q]; return s; });
      var V = G.map(function (g, gi) { return gi; }).filter(function (gi) { return gi !== TR; });   // the decision variables
      var carry = TR < 0 ? {} : { food: base[gid.indexOf('food')], goods: base[gid.indexOf('goods')] }, carryT = (carry.food || 0) + (carry.goods || 0);
      // x for each variable's bundle at today's size: (I - A)^-1 y_g, with distribution margins attached to food and goods
      var X = V.map(function (gi) {
        var y = new Float64Array(n), extra = carry[gid[gi]] ? carry[gid[gi]] / carryT : 0;
        for (var q = 0; q < n; q++) { if (D.group[q] === gi) y[q] += fd[q]; if (extra && D.group[q] === TR) y[q] += fd[q] * extra; }
        return solve(y);
      });
      var FOSSIL = D.names.map(function (nm, q) { return /^(Oil and gas extraction|Petroleum and coal products)$/.test(nm) ? q : -1; }).filter(function (q) { return q >= 0; });
      var fossil0 = FOSSIL.reduce(function (a, q) { return a + x0[q]; }, 0);
      var DEF = { food: [4, 100], housing: [4, 100], health: [5, 100], public: [4, 100], transport: [3, 80], energy: [2, 70], goods: [3, 70], culture: [2, 50], finance: [0, 0], business: [0, 0], military: [0, 0], other: [2, 50] };
      var pr = V.map(function (gi) { return (DEF[gid[gi]] || [1, 0])[0]; }), fl = V.map(function (gi) { return (DEF[gid[gi]] || [1, 0])[1]; });
      var opt = { week: 32, grow: 25, fossil: 80 };
      ob.querySelector('.pl-o-ctl').innerHTML =
        '<label>Working week <b id="po-wv"></b><input type="range" id="po-week" min="16" max="48" step="1" value="' + opt.week + '"><small>Today: about 40 hours, for the same workforce</small></label>' +
        '<label>How fast any industry can grow <b id="po-gv"></b><input type="range" id="po-grow" min="0" max="100" step="5" value="' + opt.grow + '"><small>Most above today\'s output any one industry can reach: new plants and training take time</small></label>' +
        '<label>Oil, gas and refining <b id="po-fv"></b><input type="range" id="po-fossil" min="0" max="120" step="5" value="' + opt.fossil + '"><small>Ceiling, as a share of today\'s output</small></label>' +
        '<div class="pl-o-tbl" role="group" aria-label="Priorities and minimums"><span class="h">Kind of use</span><span class="h">Priority</span><span class="h">At least</span>' +
        V.map(function (gi, k) { var g = G[gi]; return '<span style="--c:' + g[2] + '" class="nm">' + esc(g[1]) + '</span><input type="range" min="0" max="5" step="1" value="' + pr[k] + '" data-pr="' + k + '" aria-label="' + esc(g[1]) + ' priority"><select data-fl="' + k + '" aria-label="' + esc(g[1]) + ' minimum">' + [0, 25, 50, 70, 80, 90, 100, 110, 125, 150].map(function (v) { return '<option value="' + v + '"' + (v === fl[k] ? ' selected' : '') + '>' + v + '%</option>'; }).join('') + '</select>'; }).join('') + '</div>';
      ob.addEventListener('input', function (e) {
        var t = e.target;
        if (t.id === 'po-week') opt.week = +t.value; else if (t.id === 'po-grow') opt.grow = +t.value; else if (t.id === 'po-fossil') opt.fossil = +t.value;
        else if (t.hasAttribute('data-pr')) pr[+t.getAttribute('data-pr')] = +t.value;
        else if (t.hasAttribute('data-fl')) fl[+t.getAttribute('data-fl')] = +t.value;
        go();
      });
      function go() {
        $('po-wv').textContent = opt.week + ' h'; $('po-gv').textContent = '+' + opt.grow + '%'; $('po-fv').textContent = opt.fossil + '%';
        var t0 = performance.now(), K = V.length, f = fl.map(function (v) { return v / 100; });
        // rows: hours, fossil, every industry's capacity, and at most 300% of any kind of use
        var rows = [], b = [], what = [];
        var hrs = V.map(function (gi, k) { var s2 = 0; for (var q = 0; q < n; q++) s2 += LH[q] * X[k][q]; return s2; });
        rows.push(hrs); b.push(L0 * opt.week / 40); what.push(['hours']);
        rows.push(V.map(function (gi, k) { return FOSSIL.reduce(function (a, q) { return a + X[k][q]; }, 0); })); b.push(fossil0 * opt.fossil / 100); what.push(['fossil']);
        for (var q = 0; q < n; q++) { if (x0[q] < 1000) continue; rows.push(V.map(function (gi, k) { return X[k][q]; })); b.push(x0[q] * (1 + opt.grow / 100)); what.push(['cap', q]); }
        for (var k = 0; k < K; k++) { var r = V.map(function () { return 0; }); r[k] = 1; rows.push(r); b.push(3); what.push(['max', k]); }
        // floors: s = f + t, t >= 0, so A t <= b - A f
        var bb = b.map(function (bi, i) { return bi - rows[i].reduce(function (a, v, k2) { return a + v * f[k2]; }, 0); });
        var c = V.map(function (gi, k2) { return pr[k2] * base[gi] / 1e6; });
        var out = ob.querySelector('.pl-o-out');
        var bad = bb.map(function (v, i) { return v < -1e-6 ? i : -1; }).filter(function (i) { return i >= 0; });
        if (bad.length) {
          out.innerHTML = '<p class="pl-big">No plan can meet those minimums.</p><p class="pl-sub">' + bad.slice(0, 4).map(function (i) { return label(what[i]); }).join('; ') + ' would be overrun even before anything extra is made. Lower some minimums, or allow more hours, growth or fuel.</p>';
          return;
        }
        var R = TIALP.maximize(c, rows, bb), ms = performance.now() - t0;
        if (R.status !== 'optimal') { out.innerHTML = '<p class="pl-sub">The solver stopped: ' + R.status + '.</p>'; return; }
        var sv = R.x.map(function (t, k2) { return t + f[k2]; });
        var xs = new Float64Array(n); for (k = 0; k < K; k++) for (q = 0; q < n; q++) xs[q] += X[k][q] * sv[k];
        var Lh = 0; for (q = 0; q < n; q++) Lh += LH[q] * xs[q];
        var value = c.reduce(function (a, v, k2) { return a + v * sv[k2]; }, 0), value0 = c.reduce(function (a, v) { return a + v; }, 0);
        // what binds, and what loosening it is worth (shadow prices)
        var binds = R.dual.map(function (y, i) { return [y, i]; }).filter(function (p) { return p[0] > 1e-9 && what[p[1]][0] !== 'max'; }).map(function (p) {
          var w = what[p[1]], unit, gain;
          if (w[0] === 'hours') { unit = 'one more hour a week'; gain = p[0] * L0 / 40; }
          else if (w[0] === 'fossil') { unit = '5 points more fuel'; gain = p[0] * fossil0 * 0.05; }
          else { unit = '5% more capacity'; gain = p[0] * x0[w[1]] * 0.05; }
          return { label: label(w), unit: unit, pct: gain / value * 100 };
        }).sort(function (a, z) { return z.pct - a.pct; });
        ob.__last = { s: sv, value: value / value0 };
        out.innerHTML = '<p class="pl-big">The best plan delivers <b>' + Math.round(value / value0 * 100) + '%</b> of what today\'s economy delivers, weighted by your priorities, on a <b>' + opt.week + '-hour</b> week.</p>' +
          '<p class="pl-sub">Solved as a linear programme: ' + K + ' choices, ' + rows.length + ' limits, ' + R.iterations + ' steps, ' + (ms < 1 ? 'under a millisecond' : ms.toFixed(1) + ' ms') + '. It uses ' + (Lh / L0 * 100).toFixed(1) + '% of today\'s working hours.</p>' +
          '<h3>What to make, against today</h3><ul class="pl-bars">' + V.map(function (gi, k2) { var g = G[gi], v = sv[k2] * 100; return '<li style="--c:' + g[2] + '"><span>' + esc(g[1]) + '</span><span class="tr"><i class="t" style="width:' + (100 / 3) + '%"></i><i class="p" style="width:' + Math.min(100, v / 3) + '%"></i></span><em>' + Math.round(v) + '%</em></li>'; }).join('') + '</ul>' +
          '<p class="pl-key"><i class="t"></i> today <i class="p"></i> the best plan (bars run to 300%)</p>' +
          '<h3>What holds it back</h3>' + (binds.length ? '<ol class="pl-o-b">' + binds.slice(0, 6).map(function (x) { return '<li><b>' + esc(x.label) + ':</b> ' + esc(x.unit) + ' would add <em>' + x.pct.toFixed(x.pct < 1 ? 2 : 1) + '%</em> to the plan</li>'; }).join('') + '</ol>' : '<p class="pl-n">Nothing: every kind of use is at its 300% cap.</p>') +
          '<p class="pl-n">These are shadow prices, what Kantorovich called objectively determined valuations: what one more unit of a scarce thing is worth to the plan. Limits that are not reached are worth nothing at the margin.</p>';
      }
      function label(w) { return w[0] === 'hours' ? 'Working hours' : w[0] === 'fossil' ? 'Oil, gas and refining' : w[0] === 'cap' ? D.names[w[1]] + ' at its growth limit' : G[V[w[1]]][1] + ' at 300%'; }
      go();
    })();
    addEventListener('hashchange', function () { G.forEach(function (g, gi) { share[gi] = 100; }); fromHash(); G.forEach(function (g, gi) { $('pl-' + g[0]).value = share[gi]; }); run(); });

    // labour embodied per $100 of each product
    function emb() {
      var order = Array.from({ length: n }, function (_, q) { return q; }).filter(function (q) { return x0[q] > 1000; }).sort(function (a, b) { return embodied[b] - embodied[a]; });
      var row = function (q) { var v = embodied[q] * 100; return '<li><span>' + esc(D.names[q]) + '</span><b>' + (unit === 'hours' ? (v * 60 >= 90 ? v.toFixed(1) + ' h' : Math.round(v * 60) + ' min') : '$' + v.toFixed(0)) + '</b></li>'; };
      $('pl-emb').innerHTML = '<div><h3>Most labour per $100</h3><ol>' + order.slice(0, 6).map(row).join('') + '</ol></div><div><h3>Least labour per $100</h3><ol>' + order.slice(-6).reverse().map(row).join('') + '</ol></div>';
      var t = $('pl-emb-note'); if (t) t.textContent = unit === 'hours' ? 'Hours of work across the whole chain of production for each $100 of a product bought for final use: the industry\'s own workers, and the workers who made everything it used up.' : 'Wages paid across the whole chain of production for each $100 of a product bought for final use: the industry\'s own workers, and the workers who made everything it used up.';
    }
    emb();
  }).catch(function () { $('pl-out').innerHTML = '<p>The data could not be loaded.</p>'; });

  /* the scale test: a synthetic economy, solved by iteration (x ← A x + y) */
  var go = $('pl-scale-go');
  if (go) go.addEventListener('click', function () {
    var N = +$('pl-scale-n').value, K = 12, out = $('pl-scale-out');
    out.textContent = 'Building an economy of ' + N.toLocaleString() + ' industries…';
    setTimeout(function () {
      var t0 = performance.now(), seed = 7, rnd = function () { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
      var cols = new Int32Array(N * K), vals = new Float64Array(N * K);
      for (var r = 0; r < N; r++) { var s = 0, w = []; for (var k2 = 0; k2 < K; k2++) { cols[r * K + k2] = Math.floor(rnd() * N); w.push(rnd()); s += w[k2]; } var tot = 0.25 + rnd() * 0.45; for (k2 = 0; k2 < K; k2++) vals[r * K + k2] = w[k2] / s * tot; }
      var y = new Float64Array(N); for (r = 0; r < N; r++) y[r] = 1 + rnd() * 99;
      var built = performance.now() - t0, t1 = performance.now();
      var x = Float64Array.from(y), nx = new Float64Array(N), it = 0, diff = 1;
      // row r of A lists the inputs industry r's output needs per unit; x_in = Σ demand on each input
      while (diff > 1e-10 && it < 500) {
        nx.set(y);
        for (r = 0; r < N; r++) { var xr = x[r], base = r * K; for (k2 = 0; k2 < K; k2++) nx[cols[base + k2]] += vals[base + k2] * xr; }
        diff = 0; var sum = 0; for (r = 0; r < N; r++) { diff += Math.abs(nx[r] - x[r]); sum += nx[r]; } diff /= sum;
        var t = x; x = nx; nx = t; it++;
      }
      var ms = performance.now() - t1;
      out.innerHTML = '<b>' + N.toLocaleString() + ' industries</b>, ' + (N * K).toLocaleString() + ' supply links: a complete, balanced plan in <b>' + (ms < 1000 ? Math.round(ms) + ' ms' : (ms / 1000).toFixed(2) + ' s') + '</b> on this device (' + it + ' rounds of iteration; building the economy took ' + Math.round(built) + ' ms).';
    }, 30);
  });
})();

/* By hand: balance a tiny economy yourself, then let the solver do it */
(function () {
  'use strict';
  var box = document.getElementById('pl-hand'); if (!box) return;
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var LEVELS = [
    { name: 'Four goods', goods: ['Grain', 'Coal', 'Steel', 'Power'], col: ['#F2C14E', '#8A93B8', '#EDE6DC', '#FF6B3D'],
      // A[i][j]: units of good i used up to make one unit of good j
      A: [[0, 0, 0, 0], [0, 0, 0.4, 0.5], [0.05, 0.1, 0, 0.05], [0.1, 0.1, 0.2, 0]], y: [100, 10, 20, 30] },
    { name: 'Seven goods', goods: ['Grain', 'Coal', 'Steel', 'Power', 'Cloth', 'Machines', 'Transport'], col: ['#F2C14E', '#8A93B8', '#EDE6DC', '#FF6B3D', '#FF4FA3', '#4DA3FF', '#B48CFF'],
      A: [[0, 0, 0, 0, 0.1, 0, 0], [0, 0, 0.4, 0.5, 0, 0, 0.05], [0.02, 0.05, 0, 0.02, 0, 0.5, 0.05], [0.08, 0.1, 0.2, 0, 0.1, 0.1, 0.05],
          [0, 0, 0, 0, 0, 0, 0], [0.05, 0.1, 0.1, 0.1, 0.05, 0, 0.1], [0.1, 0.15, 0.1, 0, 0.05, 0.05, 0]], y: [120, 15, 10, 40, 60, 20, 30] }
  ];
  var L, x, moves, t0, done, lv = 0;
  function used(i) { var s = 0; for (var j = 0; j < x.length; j++) s += L.A[i][j] * x[j]; return s; }
  function solve() { // x = Ax + y by repetition, the same method as the scale test
    var n = x.length, v = L.y.slice(), it = 0, d = 1;
    while (d > 1e-9 && it < 1000) { var nv = L.y.slice(); for (var i = 0; i < n; i++) for (var j = 0; j < n; j++) nv[i] += L.A[i][j] * v[j]; d = 0; for (i = 0; i < n; i++) d += Math.abs(nv[i] - v[i]); v = nv; it++; }
    return v;
  }
  function start(k) {
    lv = k; L = LEVELS[k]; x = L.y.map(function (v) { return v; }); moves = 0; t0 = 0; done = false;
    box.innerHTML = '<div class="pl-pre" role="group" aria-label="Level">' + LEVELS.map(function (q, i) { return '<button type="button" data-lv="' + i + '" aria-pressed="' + (i === k) + '">' + q.name + '</button>'; }).join('') + '</div>' +
      '<table class="pl-h"><thead><tr><th>Good</th><th>Make</th><th>Industry uses</th><th>For people</th><th>Left over</th></tr></thead><tbody>' +
      L.goods.map(function (g, i) { return '<tr style="--c:' + L.col[i] + '"><th>' + esc(g) + '</th><td><button type="button" data-d="-10" data-i="' + i + '" aria-label="' + esc(g) + ' minus 10">−10</button><button type="button" data-d="-1" data-i="' + i + '" aria-label="' + esc(g) + ' minus 1">−</button><input type="number" min="0" max="999" step="1" data-i="' + i + '" aria-label="Make ' + esc(g) + '"><button type="button" data-d="1" data-i="' + i + '" aria-label="' + esc(g) + ' plus 1">+</button><button type="button" data-d="10" data-i="' + i + '" aria-label="' + esc(g) + ' plus 10">+10</button></td><td class="u"></td><td>' + L.y[i] + '</td><td class="b"></td></tr>'; }).join('') +
      '</tbody></table><p class="pl-hs" aria-live="polite"></p><p><button type="button" class="pl-solve">Let the solver do it</button></p>';
    draw();
  }
  function draw() {
    var ok = true;
    L.goods.forEach(function (g, i) {
      var row = box.querySelectorAll('.pl-h tbody tr')[i], u = used(i), b = x[i] - u - L.y[i]; if (Math.abs(b) < 0.05) b = 0;
      var inp = row.querySelector('input'); if (document.activeElement !== inp) inp.value = Math.round(x[i]);
      row.querySelector('.u').textContent = u.toFixed(1);
      var bc = row.querySelector('.b'); bc.textContent = (b > 0 ? '+' : '') + b.toFixed(1);
      var good = Math.abs(b) <= 1; bc.className = 'b ' + (good ? 'ok' : b < 0 ? 'short' : 'over'); if (!good) ok = false;
    });
    var st = box.querySelector('.pl-hs');
    if (done) return;
    if (ok && moves) { done = true; var s = Math.round((performance.now() - t0) / 1000); st.innerHTML = '<b>Balanced.</b> Every good is within one unit, in ' + moves + (moves === 1 ? ' move' : ' moves') + ' and ' + s + (s === 1 ? ' second.' : ' seconds.') + ' Now see how long the solver takes.'; }
    else st.textContent = moves ? 'Shortages in red, waste in grey. Get every row within one unit of zero.' : 'Set how much of each good to make. Every good uses up others: making more steel needs more coal and power, which need more steel. Get every "left over" within one unit of zero.';
  }
  function set(i, v) { if (!t0) t0 = performance.now(); x[i] = Math.max(0, Math.min(999, v)); moves++; draw(); }
  box.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.hasAttribute('data-lv')) { start(+b.getAttribute('data-lv')); return; }
    if (b.hasAttribute('data-d')) { var i = +b.getAttribute('data-i'); set(i, Math.round(x[i]) + +b.getAttribute('data-d')); return; }
    if (b.classList.contains('pl-solve')) {
      var t = performance.now(), v = solve(), ms = performance.now() - t, from = x.slice(), k = 0, wasDone = done, m = moves;
      done = true;
      (function step() { k += 1 / 20; var f = Math.min(1, k); x = from.map(function (a, q) { return a + (v[q] - a) * f; }); draw(); if (f < 1) requestAnimationFrame(step); })();
      box.querySelector('.pl-hs').innerHTML = '<b>The solver: ' + (ms < 0.1 ? 'under a tenth of a millisecond' : ms.toFixed(2) + ' ms') + '.</b> ' + (wasDone ? 'You took ' + m + (m === 1 ? ' move.' : ' moves.') : m ? 'You had made ' + m + (m === 1 ? ' move.' : ' moves.') : '') + ' The real economy above has 71 goods, and the same method solves it just as fast.';
    }
  });
  box.addEventListener('change', function (e) { var i = e.target.getAttribute('data-i'); if (i != null && e.target.tagName === 'INPUT') set(+i, +e.target.value || 0); });
  start(0);
})();
