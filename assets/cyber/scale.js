/* The scale test, in a worker. Builds an invented economy with a real economy's shape, then times the four things a plan needs:
   every labour value, the gross output for a set of targets, a full balanced plan under labour and capacity limits, and a ledger of
   voucher accounts. Reports operations per second so the result can be carried up to the size of the world. */
self.onmessage = function (e) {
  importScripts(e.data.core);
  var C = self.CYB, N = e.data.n, m = e.data.m, t, out = { n: N, m: m };
  function post(stage, frac) { self.postMessage({ progress: frac, stage: stage }); }
  post('Building the economy', 0.02);
  t = performance.now(); var E = C.synthetic(N, m, 11); out.build = performance.now() - t; out.nnz = E.nnz;
  post('Every labour value', 0.2);
  t = performance.now(); var V = C.labourValues(E.AT, E.l, 1e-9); out.values = performance.now() - t; out.vIters = V.iters;
  post('Gross output for the targets', 0.4);
  var g = new Float64Array(N), R = C.rng(5); for (var i = 0; i < N; i++) g[i] = 0.2 + R();
  t = performance.now(); var X = C.grossOutput(E.A, g, 1e-9); out.gross = performance.now() - t; out.xIters = X.iters;
  post('A balanced plan: labour short by 8%, one product in twenty at capacity', 0.55);
  var L = 0; for (i = 0; i < N; i++) L += V.z[i] * g[i]; L *= 0.92;
  var K = new Float64Array(N).fill(Infinity); for (i = 0; i < N; i++) if (R() < 0.05) K[i] = X.z[i] * 0.93;
  var p = new Float64Array(N).fill(1); for (i = 0; i < N; i += 7) p[i] = 3;
  t = performance.now(); var P = C.plan({ A: E.A, AT: E.AT, l: E.l, g: g, p: p, L: L, K: K, v: V.z, floor: 0.1, iters: 12 }); out.plan = performance.now() - t;
  var worst = 0; for (i = 0; i < N; i++) if (isFinite(K[i])) worst = Math.max(worst, P.x[i] / K[i] - 1);
  out.planOuter = P.outer; out.planOver = worst; out.planUsed = P.hoursUsed / L;
  post('A ledger of voucher accounts', 0.85);
  // ledger: 2 million accounts, random credits and debits, each checked against the balance
  var NACC = 2000000, bal = new Float64Array(NACC), ops = 6000000, refused = 0, s = 12345;
  for (i = 0; i < NACC; i++) bal[i] = 40;
  t = performance.now();
  for (i = 0; i < ops; i++) {
    s = (s * 1103515245 + 12345) >>> 0; var a = s % NACC, amt = (s >>> 8 & 1023) / 64;
    if (i & 1) bal[a] += amt; else if (bal[a] >= amt) bal[a] -= amt; else refused++;
  }
  out.ledger = performance.now() - t; out.ledgerOps = ops;
  // sustained rate on sparse sweeps: links touched per second
  out.linkRate = (E.nnz * (V.iters + X.iters)) / ((out.values + out.gross) / 1000);
  out.txRate = ops / (out.ledger / 1000);
  self.postMessage({ done: true, out: out });
};
