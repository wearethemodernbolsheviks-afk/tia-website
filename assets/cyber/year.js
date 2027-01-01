/* A year of the plan, without any screen: the same arithmetic as the operations room (core.js, ops.js) on the real US table for 2019, with the levers a year of decisions needs.
   Runs in the browser and in Node, so every path through the year can be tested. */
(function (root) {
  'use strict';
  function make(C, D, seed) {
    var n = D.names.length, W = 52, NA = 3000, WEIGHT = D.people / NA, k, j, i, NEC = {}; [0, 18, 28, 47, 64, 5].forEach(function (x) { NEC[x] = 1; });
    var h, M, A, AT, v, base, R = C.rng(seed || 2019), P = { week: 100, allow: 45, nec: 3, energy: 1000, reserve: 3, care: 1, build: 1, med: 1 }, S = { week: 0, taste: new Float64Array(n).fill(1), labour: 1, health: 1, scale: 1, units: [], goods: [], people: [], plan: null, since: 99, soc: 1 };
    var gauss = function () { var u = 1 - R(), w = R(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * w); };
    function table() { A = C.csrFromDense(M); AT = C.transpose(A); v = C.labourValues(AT, h, 1e-12).z; }
    var hoursOf = function (q) { var s = 0; for (var k = 0; k < n; k++) s += q[k] * v[k]; return s; }, add = function (L) { var o = new Float64Array(n); L.forEach(function (q) { for (var k = 0; k < n; k++) o[k] += q[k]; }); return o; };
    M = D.A.map(function (r) { return r.slice(); }); h = Float64Array.from(D.h, function (x) { return x * 1e6; }); table();
    base = { hh: new Float64Array(n), c: [0, 1, 2].map(function () { return new Float64Array(n); }) }; for (k = 0; k < n; k++) { var f = D.fd[k] / W, s = D.split[k]; base.hh[k] = f * s[0]; for (j = 0; j < 3; j++) base.c[j][k] = f * s[j + 1]; }
    var H0 = D.hours / W, x0 = C.grossOutput(A, add([base.hh].concat(base.c)), 1e-10).z, hh19 = Float64Array.from(base.hh), care19 = base.c[1].slice();
    var fund = base.c.map(hoursOf), tot = hoursOf(base.hh) + fund[0] + fund[1] + fund[2]; P.inv = fund[0] / tot; P.soc = fund[1] / tot; P.adm = fund[2] / tot;
    for (k = 0; k < n; k++) { S.units.push({ K: x0[k] * 1.08, shock: 1, known: 1, eff: 1, x: x0[k], xplan: x0[k], x0: x0[k], mu: 0 }); S.goods.push({ stock: base.hh[k] * .5, res: base.hh[k] * P.reserve, r: 1, gh: base.hh[k], kf: C.kfNew(base.hh[k]) }); }
    var nw = 0, hs = 0; for (i = 0; i < NA; i++) { var w = R() < D.workers / D.people, hr = 0; if (w) { hr = R() < .72 ? 40 + 4 * gauss() : 22 + 6 * gauss(); hr = Math.max(6, Math.min(60, hr)); nw++; hs += hr; } S.people.push({ work: w, hrs: hr }); } var adj = H0 / WEIGHT / hs; S.people.forEach(function (p) { p.hrs *= adj; }); S.nw = nw;
    var K0 = S.units.reduce(function (a, u) { return a + u.K; }, 0) / 1.08, inv0 = fund[0];
    function labour() { return H0 * P.week / 100 * S.scale * S.labour; }
    function replan() {
      var L = labour(), sc = [P.inv * P.build, P.soc * P.care, P.adm], F = base.c.map(hoursOf), g = new Float64Array(n), gh = new Float64Array(n), p = new Float64Array(n), K = new Float64Array(n), gc = base.c.map(function (q, c) { var m = sc[c] * L / Math.max(1, F[c]); return q.map(function (z, k) { return z * m * (c === 1 && D.group[k] === 2 ? S.health * P.med : 1); }); }), share = gc.reduce(function (a, q) { return a + hoursOf(q); }, 0) / L;
      var refill = 0, want = 0; for (k = 0; k < n; k++) { var G = S.goods[k]; refill += Math.max(0, (G.gh * P.reserve - G.res) / 8) * v[k]; want += G.gh * v[k]; } var bud = Math.max(.2 * (1 - share) * L, (1 - share) * L - refill); for (k = 0; k < n; k++) S.goods[k].gh *= bud / Math.max(1, want);
      for (k = 0; k < n; k++) { G = S.goods[k]; gh[k] = G.gh + Math.max(0, (G.gh * P.reserve - G.res) / 8); g[k] = gh[k] + gc[0][k] + gc[1][k] + gc[2][k]; p[k] = NEC[k] ? P.nec : D.group[k] === 2 || D.group[k] === 3 ? 2 : 1; K[k] = S.units[k].K * S.units[k].known * .99; if (D.group[k] === 5 && k !== 5 || k === 23) K[k] = Math.min(K[k], S.units[k].x0 * P.energy / 100); }
      var pl = C.plan({ A: A, AT: AT, l: h, g: g, p: p, L: L, K: K, v: v, mu0: S.plan ? S.plan.mu : null, floor: .2, iters: 30 }); pl.share = new Float64Array(n); pl.flow = new Float64Array(n); pl.g = g; pl.gc = gc; pl.L = L;
      for (k = 0; k < n; k++) { S.units[k].xplan = pl.x[k]; S.units[k].mu = pl.mu[k]; pl.share[k] = g[k] > 0 ? gh[k] / g[k] : 0; pl.flow[k] = gh[k] > 0 ? S.goods[k].gh / gh[k] : 0; } S.plan = pl; S.since = 0;
    }
    function week() {
      S.week++; var x = new Float64Array(n), pl = S.plan, lr = Math.min(1, labour() / Math.max(1, pl.hoursUsed)), t, q; if (!pl) replan(), pl = S.plan;
      for (k = 0; k < n; k++) { var U = S.units[k]; U.eff += .12 * (1 - U.eff) + .006 * gauss(); var e = Math.max(.2, Math.min(1.05, U.eff)); x[k] = Math.min(U.xplan * (.97 + .03 * e), U.K * U.shock * e) * lr; }
      for (t = 0; t < 3; t++) { var need = new Float64Array(n), rho = new Float64Array(n); for (j = 0; j < n; j++) for (q = AT.ptr[j]; q < AT.ptr[j + 1]; q++) need[AT.col[q]] += AT.val[q] * x[j]; for (k = 0; k < n; k++) rho[k] = need[k] > 0 ? Math.min(1, (x[k] + .08 * need[k]) / need[k]) : 1; for (j = 0; j < n; j++) { var lim = 1; for (q = AT.ptr[j]; q < AT.ptr[j + 1]; q++) if (AT.val[q] >= .02 && rho[AT.col[q]] < lim) lim = rho[AT.col[q]]; if (lim < 1) x[j] *= lim; } }
      var used = new Float64Array(n), qa = new Float64Array(n), worked = 0; for (j = 0; j < n; j++) for (q = AT.ptr[j]; q < AT.ptr[j + 1]; q++) used[AT.col[q]] += AT.val[q] * x[j]; for (k = 0; k < n; k++) { qa[k] = Math.max(0, x[k] - used[k]); worked += h[k] * x[k]; S.units[k].x = x[k]; }
      /* what people ask for, at prices that move to clear the shelves; the reserve covers a shortfall while it lasts */
      var income = 0; for (k = 0; k < n; k++) income += qa[k] * pl.share[k] * pl.flow[k] * v[k]; var pref = new Float64Array(n), norm = 0; for (k = 0; k < n; k++) { S.taste[k] *= Math.exp(.004 * gauss()); pref[k] = base.hh[k] * v[k] * S.taste[k] * Math.pow(S.goods[k].r, -1.2); norm += pref[k]; }
      S.fill = new Float64Array(n); S.got = new Float64Array(n); for (k = 0; k < n; k++) { var G = S.goods[k], a = qa[k] * pl.share[k], d = income * pref[k] / norm / (v[k] * G.r), av; G.stock += a * pl.flow[k]; G.res += a * (1 - pl.flow[k]); av = G.stock; var rel = 0; if (d > av && G.res > 0) { rel = Math.min(G.res, d - av); G.res -= rel; G.stock += rel; } var sold = Math.min(d, G.stock); S.fill[k] = d > 0 ? sold / d : 1; S.got[k] = sold; G.stock -= sold; G.r *= Math.pow(Math.max(.3, d / Math.max(av, G.gh * .05, 1e-9)), .22); var ov = G.stock / Math.max(G.gh * 1.5, 1e-9); if (ov > 1) G.r *= Math.pow(ov, -.08); G.r = Math.max(.4, Math.min(3, G.r)); C.kfStep(G.kf, d * Math.pow(G.r, 1.2)); }
      S.qa = qa; var inv = 0, ws = 0; for (k = 0; k < n; k++) { inv += qa[k] * (pl.g[k] > 0 ? pl.gc[0][k] / pl.g[k] : 0) * v[k]; ws += S.units[k].K * (1 + 40 * S.units[k].mu / Math.max(v[0], 1e-9)); } var kap = .05 / W * K0 / Math.max(1, inv0); S.units.forEach(function (U) { U.K = U.K * (1 - .05 / W) + kap * inv * (U.K * (1 + 40 * U.mu / Math.max(v[0], 1e-9))) / ws; });
      /* a unit that can't manage tells the planners after three weeks; the plan is redrawn every four */
      S.units.forEach(function (U) { if (U.shock !== U.known) { U.wait = (U.wait || 0) + 1; if (U.wait > 2) { U.known = U.shock; U.wait = 0; S.since = 9; } } }); S.since++;
      if (S.since >= 4) { for (k = 0; k < n; k++) { var g2 = S.goods[k], old = g2.gh; if (base.hh[k] <= 0) continue; var nu = Math.max(0, g2.kf.m) * .7 + old * .3 * Math.pow(g2.r, .3); g2.gh = Math.max(old * .9, Math.min(old * 1.1, .6 * nu + .4 * old)); } replan(); }
      return read(worked);
    }
    var GROUPS = { food: [18, 28, 0], meals: [64], homes: [47, 5], clothes: [20, 19], things: [12, 16, 17, 29, 30, 13], trips: [31, 63, 62, 35], talk: [41, 39, 40, 42] };
    function read(worked) {
      var o = { week: S.week, hours: worked / H0, full: 40 * P.week / 100 * S.scale, rate: S.labour, goods: {}, fill: {} }, a, b, c; for (var g in GROUPS) { a = b = c = 0; GROUPS[g].forEach(function (k) { a += S.got[k] * v[k]; b += hh19[k] * v[k]; c += S.got[k] * v[k] / Math.max(S.fill[k], .01); }); o.goods[g] = a / b; o.fill[g] = a / Math.max(c, 1e-9); }
      a = b = 0; for (k = 0; k < n; k++) { a += S.got[k] * v[k]; b += hh19[k] * v[k]; } o.buy = a / b; var fundOf = function (ks) { var got = 0, need = 0; ks.forEach(function (k) { got += S.qa[k] * (1 - S.plan.share[k]); need += care19[k]; }); return got / need; }; o.care = fundOf([57, 58, 59]) / S.health; o.school = fundOf([56]); var en = 0, e0 = 0; [2, 3, 23].forEach(function (k) { en += S.units[k].x; e0 += S.units[k].x0; }); o.fuel = en / e0; return o;
    }
    /* stop kinds of work: nobody buys them, and no other workplace needs them */
    function stop(list, keep) { list.forEach(function (k) { M[k] = M[k].map(function (a) { return a * keep; }); base.hh[k] *= keep; hh19[k] *= keep; for (var c = 0; c < 3; c++) base.c[c][k] *= keep; S.goods[k].gh *= keep; S.goods[k].stock *= keep; S.goods[k].res *= keep; }); table(); }
    function machines(list, f) { list.forEach(function (k) { h[k] *= f; }); table(); }
    function need() { return C.grossOutput(A, add([base.hh].concat(base.c)), 1e-9).z.reduce(function (s, x, k) { return s + x * h[k]; }, 0) / H0; }
    replan(); return { P: P, S: S, week: week, replan: replan, stop: stop, machines: machines, need: need, people: S.people };
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = make; else root.YEAR = make;
})(typeof self !== 'undefined' ? self : this);
