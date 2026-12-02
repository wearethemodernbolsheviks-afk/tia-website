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
    var n = D.codes.length, G = D.groups, A = D.A, l = D.l, fd = D.fd.map(function (v) { return Math.max(0, v); });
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
    var embodied = new Float64Array(n);
    (function () { for (var c = 0; c < n; c++) { var e = new Float64Array(n); e[c] = 1; var col = solve(e), s = 0; for (var r = 0; r < n; r++) s += l[r] * col[r]; embodied[c] = s; } })();
    var x0 = solve(fd), L0 = 0; for (i = 0; i < n; i++) L0 += l[i] * x0[i];

    // the controls
    var share = G.map(function () { return 100; });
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
        return '<div class="pl-s" style="--c:' + g[2] + '"><label for="pl-' + g[0] + '"><span>' + esc(g[1]) + '</span><b id="pl-v-' + g[0] + '">100%</b></label><input type="range" id="pl-' + g[0] + '" min="0" max="200" step="5" value="100" data-g="' + gi + '"><small>' + bn(base) + ' of final use today</small></div>';
      }).join('');
    ctl.addEventListener('input', function (e) { var gi = e.target.getAttribute('data-g'); if (gi == null) return; share[+gi] = +e.target.value; run(); });
    ctl.addEventListener('click', function (e) {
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
      // labour by group, today and in the plan
      var lg = G.map(function () { return 0; }), lg0 = G.map(function () { return 0; });
      for (i = 0; i < n; i++) { lg[D.group[i]] += l[i] * x[i]; lg0[D.group[i]] += l[i] * x0[i]; }
      var mx = Math.max.apply(null, lg.concat(lg0)) || 1;
      var ch = []; for (i = 0; i < n; i++) if (x0[i] > 1000) ch.push([i, x[i] / x0[i]]);
      ch.sort(function (a, b) { return b[1] - a[1]; });
      var up = ch.filter(function (c) { return c[1] > 1.005; }).slice(0, 6), down = ch.filter(function (c) { return c[1] < 0.995; }).slice(-6).reverse();
      var pct = L / L0 * 100, free = 100 - pct;
      $('pl-out').innerHTML =
        '<p class="pl-big">This plan needs <b>' + pct.toFixed(1) + '%</b> of the labour the economy uses today.</p>' +
        '<p class="pl-sub">' + (free > 0.5 ? 'The rest, ' + free.toFixed(1) + '%, could go to shorter hours or to raising other targets.' : free < -0.5 ? 'It needs ' + (-free).toFixed(1) + '% more labour than today: longer hours, more workers or more productive methods.' : 'About the same labour as today.') +
        ' Solved for all 71 industries in ' + (ms < 1 ? 'under a millisecond' : ms.toFixed(1) + ' ms') + '.</p>' +
        '<h3>Labour by sector of final use, today and in the plan</h3><ul class="pl-bars">' + G.map(function (g, gi) {
          return '<li style="--c:' + g[2] + '"><span>' + esc(g[1]) + '</span><span class="tr"><i class="t" style="width:' + (lg0[gi] / mx * 100).toFixed(1) + '%"></i><i class="p" style="width:' + (lg[gi] / mx * 100).toFixed(1) + '%"></i></span><em>' + (lg0[gi] ? Math.round(lg[gi] / lg0[gi] * 100) : 0) + '%</em></li>';
        }).join('') + '</ul><p class="pl-key"><i class="t"></i> today <i class="p"></i> the plan</p>' +
        '<div class="pl-two"><div><h3>Industries that must grow</h3>' + (up.length ? '<ol>' + up.map(function (c) { return '<li>' + esc(D.names[c[0]]) + ' <b>+' + Math.round((c[1] - 1) * 100) + '%</b></li>'; }).join('') + '</ol>' : '<p class="pl-n">None.</p>') + '</div>' +
        '<div><h3>Industries freed</h3>' + (down.length ? '<ol>' + down.map(function (c) { return '<li>' + esc(D.names[c[0]]) + ' <b>−' + Math.round((1 - c[1]) * 100) + '%</b></li>'; }).join('') + '</ol>' : '<p class="pl-n">None.</p>') + '</div></div>' +
        '<p class="pl-n">Each industry\'s output includes everything the others need from it: cutting arms also cuts the steel, chips and fuel that went into them.</p>';
    }
    run();

    // labour embodied per $100 of each product
    var order = Array.from({ length: n }, function (_, q) { return q; }).sort(function (a, b) { return embodied[b] - embodied[a]; });
    var row = function (q) { return '<li><span>' + esc(D.names[q]) + '</span><b>$' + (embodied[q] * 100).toFixed(0) + '</b></li>'; };
    $('pl-emb').innerHTML = '<div><h3>Most labour per $100</h3><ol>' + order.slice(0, 6).map(row).join('') + '</ol></div><div><h3>Least labour per $100</h3><ol>' + order.slice(-6).reverse().map(row).join('') + '</ol></div>';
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
