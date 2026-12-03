/* A small linear-programming solver: maximise c·x subject to A x ≤ b and x ≥ 0, with b ≥ 0.
   Dense tableau simplex with Bland's rule (it cannot cycle). Returns the plan, its value and the shadow price of every
   constraint: how much the objective would rise if that limit were loosened by one unit. Kantorovich called these
   "objectively determined valuations". Used by the planning engine and by Cybersyn. Works in the browser and in Node. */
(function (root) {
  'use strict';
  function maximize(c, A, b, opts) {
    opts = opts || {};
    var m = A.length, n = c.length, i, j, EPS = 1e-9, maxIt = opts.maxIterations || 50000;
    for (i = 0; i < m; i++) if (!(b[i] >= -EPS)) return { status: 'infeasible', row: i };
    // tableau: m rows of [A | I | b], objective row [-c | 0 | 0]
    var W = n + m + 1, T = new Float64Array((m + 1) * W), basis = new Int32Array(m);
    for (i = 0; i < m; i++) {
      var r = i * W, Ai = A[i];
      for (j = 0; j < n; j++) T[r + j] = Ai[j] || 0;
      T[r + n + i] = 1; T[r + W - 1] = Math.max(0, b[i]); basis[i] = n + i;
    }
    var z = m * W;
    for (j = 0; j < n; j++) T[z + j] = -(c[j] || 0);
    var it = 0;
    while (true) {
      if (++it > maxIt) return { status: 'iteration_limit' };
      // entering column: Bland's rule, the lowest index with a negative reduced cost
      var e = -1;
      for (j = 0; j < W - 1; j++) if (T[z + j] < -EPS) { e = j; break; }
      if (e < 0) break;
      // leaving row: the smallest ratio, ties broken by the lowest basis index
      var l = -1, best = Infinity;
      for (i = 0; i < m; i++) {
        var a = T[i * W + e];
        if (a > EPS) {
          var ratio = T[i * W + W - 1] / a;
          if (ratio < best - EPS || (Math.abs(ratio - best) <= EPS && basis[i] < basis[l])) { best = ratio; l = i; }
        }
      }
      if (l < 0) return { status: 'unbounded', column: e };
      // pivot
      var pr = l * W, pv = T[pr + e];
      for (j = 0; j < W; j++) T[pr + j] /= pv;
      for (i = 0; i <= m; i++) {
        if (i === l) continue;
        var rr = i * W, f = T[rr + e];
        if (f !== 0) for (j = 0; j < W; j++) T[rr + j] -= f * T[pr + j];
      }
      basis[l] = e;
    }
    var x = new Float64Array(n), slack = new Float64Array(m), dual = new Float64Array(m);
    for (i = 0; i < m; i++) { var v = T[i * W + W - 1]; if (basis[i] < n) x[basis[i]] = v; else slack[basis[i] - n] = v; }
    for (i = 0; i < m; i++) dual[i] = T[z + n + i];
    return { status: 'optimal', x: Array.from(x), value: T[z + W - 1], dual: Array.from(dual), slack: Array.from(slack), iterations: it };
  }
  var api = { maximize: maximize };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.TIALP = api;
})(this);
