/* The cybernetic plan: the arithmetic. Shared by the operations room (ops.js), the scale test (scale.js, a worker) and Node tests.
   Notation, used everywhere below:
     A[i][j]  input of product i used up per unit of product j          (sparse, stored by rows: CSR)
     l[j]     hours of direct labour per unit of product j
     x        gross output       x = A x + q            (Leontief)
     v        labour values      v = l + v A            (hours embodied per unit, Marx and Engels' "hours of labour contained")
     q        final output: what is left for people after production has fed itself
   Everything is solved by iteration over the non-zero entries only, never by inverting a matrix: cost grows with the number of
   input links, not with the square of the number of products. That is the whole reason a plan of billions of entries is computable. */
(function (root) {
  'use strict';

  // ---- sparse matrices -------------------------------------------------------------------------------------------
  // csr = { n, ptr: Uint32Array(n+1), col: Uint32Array(nnz), val: Float32Array|Float64Array(nnz) }; row i holds A[i][*]
  function csrFromDense(M) {
    var n = M.length, ptr = new Uint32Array(n + 1), cols = [], vals = [];
    for (var i = 0; i < n; i++) { for (var j = 0; j < n; j++) { var a = M[i][j]; if (a > 1e-12) { cols.push(j); vals.push(a); } } ptr[i + 1] = cols.length; }
    return { n: n, ptr: ptr, col: Uint32Array.from(cols), val: Float64Array.from(vals) };
  }
  function transpose(C) {
    var n = C.n, nnz = C.ptr[n], cnt = new Uint32Array(n + 1), i, k;
    for (k = 0; k < nnz; k++) cnt[C.col[k] + 1]++;
    for (i = 0; i < n; i++) cnt[i + 1] += cnt[i];
    var ptr = cnt.slice(), col = new Uint32Array(nnz), val = new (C.val.constructor)(nnz), fill = cnt.slice(0, n);
    for (i = 0; i < n; i++) for (k = C.ptr[i]; k < C.ptr[i + 1]; k++) { var j = C.col[k], p = fill[j]++; col[p] = i; val[p] = C.val[k]; }
    return { n: n, ptr: ptr, col: col, val: val };
  }

  // z = b + C z, solved by Jacobi sweeps. Converges whenever the economy is productive (spectral radius of A below 1).
  // Each sweep costs one pass over the non-zeros. Returns { z, iters, residual }.
  function fixpoint(C, b, tol, maxIt, z0) {
    var n = C.n, ptr = C.ptr, col = C.col, val = C.val, z = new Float64Array(n), nz = new Float64Array(n), it, i, k;
    if (z0) z.set(z0); else z.set(b);
    tol = tol || 1e-9; maxIt = maxIt || 500;
    var res = Infinity;
    for (it = 0; it < maxIt; it++) {
      var diff = 0, norm = 0;
      for (i = 0; i < n; i++) { var s = b[i]; for (k = ptr[i]; k < ptr[i + 1]; k++) s += val[k] * z[col[k]]; nz[i] = s; diff += Math.abs(s - z[i]); norm += Math.abs(s); }
      var t = z; z = nz; nz = t; res = diff / Math.max(norm, 1e-30);
      if (res <= tol) { it++; break; }
    }
    return { z: z, iters: it, residual: res };
  }
  // gross output for final output q:  x = q + A x
  function grossOutput(A, q, tol, x0) { return fixpoint(A, q, tol, 800, x0); }
  // labour values:  v = l + Aᵀ v   (needs the transpose, AT)
  function labourValues(AT, l, tol) { return fixpoint(AT, l, tol, 800); }

  // ---- the harmony objective ---------------------------------------------------------------------------------------
  // After Cockshott (1990): a shortfall below target hurts far more than a surplus pleases.
  //   H(s) = s/2 above target, −s² below, where s = (q − g) / g.
  // With weights proportional to priority × target × labour value, maximising ΣH under a labour budget gives a closed form:
  // every good is cut by  s = −(λ + μ̂)/(2p), where λ is the shadow price of an hour of labour, μ̂ the capacity cost of the good
  // per hour of its labour value, and p its priority. These shadow prices are Kantorovich's "objectively determined valuations".
  function harmony(s) { return s >= 0 ? s / 2 : -s * s; }

  // plan({ A, AT, l, g, p, L, K, floor, iters })  →  the best feasible final output.
  //   g  targets (final output wanted)          p  priorities (1 = ordinary; 3 = necessity)
  //   L  hours of labour available              K  capacities (max gross output per product; Infinity if none)
  //   floor  smallest share of target any good may fall to (0..1)
  // Dual ascent: λ found exactly by bisection on the labour budget; μ (one per capacity) raised where output exceeds capacity.
  function plan(o) {
    var A = o.A, AT = o.AT, n = A.n, l = o.l, g = o.g, p = o.p, L = o.L, K = o.K, floor = o.floor == null ? 0 : o.floor;
    var maxOuter = o.iters || 40, i;
    var vl = o.v || labourValues(AT, l, 1e-10).z;                  // hours per unit, embodied
    var mu = o.mu0 ? Float64Array.from(o.mu0) : new Float64Array(n);   // capacity shadow prices (hours per unit of gross output)
    var vmu = new Float64Array(n), q = new Float64Array(n), x = null, lam = 0, outer, hasCap = false;
    if (K) for (i = 0; i < n; i++) if (isFinite(K[i])) { hasCap = true; break; }
    var needAt0 = 0; for (i = 0; i < n; i++) needAt0 += vl[i] * g[i];

    function cutAt(lamb) {   // q for a given λ (and the current μ); returns hours used
      var used = 0;
      for (var k = 0; k < n; k++) {
        if (g[k] <= 0) { q[k] = 0; continue; }
        var mh = vl[k] > 0 ? vmu[k] / vl[k] : 0, s = -(lamb + mh) / (2 * (p ? p[k] : 1));
        if (s < floor - 1) s = floor - 1; if (s > 0) s = 0;
        q[k] = g[k] * (1 + s); used += vl[k] * q[k];
      }
      return used;
    }
    var hist = [];
    for (outer = 0; outer < (hasCap ? maxOuter : 1); outer++) {
      if (hasCap && outer > 0) vmu = labourValues(AT, mu, 1e-9).z;          // capacity cost carried through the input chain
      // λ: zero if the budget is not binding, else bisect
      if (cutAt(0) <= L) lam = 0;
      else { var lo = 0, hi = 1; while (cutAt(hi) > L && hi < 1e6) hi *= 2; for (var b = 0; b < 60; b++) { var mid = (lo + hi) / 2; if (cutAt(mid) > L) lo = mid; else hi = mid; } lam = hi; cutAt(lam); }
      x = grossOutput(A, q, 1e-9, x).z;
      if (!hasCap) break;
      var worst = 0;
      for (i = 0; i < n; i++) {
        if (!isFinite(K[i]) || K[i] <= 0) continue;
        var over = x[i] / K[i] - 1; if (over > worst) worst = over;
        // subgradient step, in hours per unit, scaled by the good's own labour value so steps are comparable across products
        mu[i] = Math.max(0, mu[i] + 0.9 * over * Math.max(vl[i], 1e-6));
      }
      hist.push(worst);
      if (worst < 0.002 && outer > 2) break;
    }
    var used = 0, H = 0; for (i = 0; i < n; i++) { used += vl[i] * q[i]; if (g[i] > 0) H += harmony(q[i] / g[i] - 1); }
    return { q: q, x: x, v: vl, lambda: lam, mu: mu, vmu: vmu, hoursUsed: used, hoursWanted: needAt0, harmony: H, outer: outer + 1, capHistory: hist };
  }

  // ---- Cyberstride: short-term forecasting and alarms ----------------------------------------------------------------
  // A local-level Kalman filter per series (the simplest member of the Harrison and Stevens (1971) family Cybersyn used),
  // with a running estimate of the noise. It reports the standardised surprise z of each new observation, and flags
  // a change of level when surprises stay one-sided. State: { m, P, q, r, cusumUp, cusumDn, n }.
  function kfNew(x0) { return { m: x0, P: Math.max(1e-6, Math.abs(x0) * 0.05) ** 2, r: Math.max(1e-6, Math.abs(x0) * 0.03) ** 2, q: Math.max(1e-6, Math.abs(x0) * 0.01) ** 2, up: 0, dn: 0, n: 0 }; }
  function kfStep(s, y) {
    var Pp = s.P + s.q, S = Pp + s.r, e = y - s.m, z = e / Math.sqrt(S), Kg = Pp / S;
    s.m += Kg * e; s.P = (1 - Kg) * Pp; s.n++;
    s.r = 0.97 * s.r + 0.03 * Math.max(e * e - Pp, s.r * 0.2);        // learn the noise level slowly
    s.up = Math.max(0, s.up + z - 0.5); s.dn = Math.max(0, s.dn - z - 0.5);   // two-sided CUSUM on the surprises
    var shift = s.up > 5 || s.dn > 5; if (shift) { s.up = 0; s.dn = 0; s.P += Math.abs(e) * Math.abs(e); }
    return { z: z, forecast: s.m, shift: shift };
  }

  // ---- variety (Ashby) ------------------------------------------------------------------------------------------
  // log2 of the number of distinguishable states: n variables, each told apart at `levels` levels.
  function varietyBits(n, levels) { return n * Math.log2(levels); }

  // ---- a synthetic economy for the scale test -----------------------------------------------------------------------
  // n products, each made from `m` inputs on average (heavy-tailed: a few products, like electricity, feed almost everything).
  // Columns are scaled so every product uses up between 30% and 70% of its own value in inputs: a productive economy.
  function rng(seed) { var s = seed >>> 0 || 1; return function () { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
  function synthetic(n, m, seed) {
    var R = rng(seed || 7), hubs = Math.max(8, Math.round(Math.sqrt(n) / 4)), nnzEst = Math.ceil(n * m * 1.1) + n;
    // build by columns (inputs of product j), then transpose to rows
    var cptr = new Uint32Array(n + 1), crow = new Uint32Array(nnzEst), cval = new Float32Array(nnzEst), k = 0, j, t;
    var l = new Float64Array(n);
    for (j = 0; j < n; j++) {
      var deg = Math.max(1, Math.round(m * (0.4 + 1.2 * R()))), share = 0.3 + 0.4 * R(), sum = 0, start = k;
      for (t = 0; t < deg && k < nnzEst; t++) {
        var i = R() < 0.35 ? Math.floor(R() * hubs) : Math.floor(R() * n);   // 35% of links go to hub products
        if (i === j) continue;
        var w = -Math.log(R() + 1e-12); crow[k] = i; cval[k] = w; sum += w; k++;
      }
      for (t = start; t < k; t++) cval[t] = cval[t] / sum * share;
      l[j] = (1 - share) * (0.6 + 0.8 * R());   // direct hours per unit
      cptr[j + 1] = k;
    }
    var colForm = { n: n, ptr: cptr, col: crow.subarray(0, k), val: cval.subarray(0, k) };  // this is Aᵀ in row form
    return { AT: colForm, A: transpose(colForm), l: l, nnz: k };
  }

  var api = { csrFromDense: csrFromDense, transpose: transpose, fixpoint: fixpoint, grossOutput: grossOutput, labourValues: labourValues,
    harmony: harmony, plan: plan, kfNew: kfNew, kfStep: kfStep, varietyBits: varietyBits, synthetic: synthetic, rng: rng };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.CYB = api;
})(typeof self !== 'undefined' ? self : this);
