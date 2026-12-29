/* The operations room. A planned economy on the real US table (2019, 71 industries), run week by week.
   The parts are Beer's viable system model, each doing real work:
     System 1  the 71 production units: produce what the plan asks, limited by capacity, their own efficiency and their inputs
     System 2  anti-oscillation: damps the swing of targets from one plan to the next
     System 3  the plan itself: CYB.plan, harmony under a labour budget and capacity limits, redrawn every four weeks
     System 3* audit: spot checks that catch units reporting more than they made
     System 4  intelligence: forecasts (Kalman filters) and investment, put where the capacity shadow prices are highest
     System 5  policy: the sliders. The working week, Marx's deductions for common funds, priorities, a cap on energy
   Distribution: labour vouchers, credited per hour worked after the deductions, cancelled when spent (Marx, Critique of the Gotha
   Programme). Consumer goods are priced at their labour value; a clearing ratio lifts the voucher price of goods that run short and
   lowers it for goods that pile up, and the plan reads those ratios (Cockshott and Cottrell, Towards a New Socialism, ch. 8). */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var room = $('cy-room'); if (!room || !window.CYB) return;
  var C = window.CYB;
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function fmt(v, d) { return v.toLocaleString(undefined, { maximumFractionDigits: d == null ? 0 : d, minimumFractionDigits: d == null ? 0 : d }); }
  function bn(h) { return (h / 1e9).toFixed(2) + ' bn'; }
  var RED = '#FF2A2A', AMB = '#F2C14E', ORA = '#FF9F43', DIM = '#6E6660', TXT = '#EDE6DC';

  fetch('/assets/cyber/us2019.json').then(function (r) { return r.json(); }).then(start).catch(function () { $('cy-clock').textContent = 'Could not load the table.'; });

  function start(D) {
    var n = D.names.length, A = C.csrFromDense(D.A), AT = C.transpose(A), h = Float64Array.from(D.h, function (x) { return x * 1e6; });   // hours per $ million (the table counts in millions)
    var v = C.labourValues(AT, h, 1e-12).z;                       // hours per $ million of output, embodied
    var W = 52, NA = 3000, WEIGHT = D.people / NA;
    var NEC = {}; [0, 18, 28, 47, 64, 5].forEach(function (i) { NEC[i] = 1; });   // necessities: farms, food, food shops, housing, restaurants, utilities
    var ENERGY = []; for (var i = 0; i < n; i++) if (D.group[i] === 5) ENERGY.push(i);
    var CAT = ['Investment', 'Common needs', 'Administration'];
    // weekly base final output, split into households and the three common funds
    var base = { hh: new Float64Array(n), c: [new Float64Array(n), new Float64Array(n), new Float64Array(n)] };
    for (i = 0; i < n; i++) { var f = D.fd[i] / W, s = D.split[i]; base.hh[i] = f * s[0]; base.c[0][i] = f * s[1]; base.c[1][i] = f * s[2]; base.c[2][i] = f * s[3]; }
    function hoursOf(q) { var s = 0; for (var k = 0; k < n; k++) s += q[k] * v[k]; return s; }
    var H0 = D.hours / W;                                         // hours worked per week in 2019
    var hoursHH0 = hoursOf(base.hh), hoursC0 = base.c.map(hoursOf), embodied0 = hoursHH0 + hoursC0[0] + hoursC0[1] + hoursC0[2];
    // policy defaults, read off the data: the share of social labour each fund took in 2019
    var DEF = { week: 100, inv: 100 * hoursC0[0] / embodied0, soc: 100 * hoursC0[1] / embodied0, adm: 100 * hoursC0[2] / embodied0,
      allow: 45, reserve: 3, nec: 3, energy: 130, audit: 10, s2: true, model: true, surplus: 'leisure' };
    var P = {}; function resetPolicy() { for (var k in DEF) P[k] = DEF[k]; } resetPolicy();

    // ---- state ----
    var S;
    function reset() {
      var R = C.rng(2019);
      function gauss() { var u = 1 - R(), w = R(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * w); }
      S = { week: 0, R: R, gauss: gauss, units: [], goods: [], agents: [], hist: [], log: [], plan: null, sinceplan: 99, hoursScale: 1, lies: 0,
        shocks: [], taste: new Float64Array(n).fill(1), sel: 18, hhSel: 7, labourShock: 1, healthShock: 1, auditsCaught: 0, replans: 0 };
      var xs = C.grossOutput(A, addAll(base.hh, base.c), 1e-10).z;
      for (var k = 0; k < n; k++) {
        S.units.push({ K: xs[k] * 1.08, eff: 1, effShock: 1, bias: 0, kf: C.kfNew(1), alarm: 0, age: 0, xplan: xs[k], x: xs[k], rep: xs[k], z: 0, mu: 0, hist: [] });
        var gh = base.hh[k];
        S.goods.push({ stock: gh * 0.5, res: gh * P.reserve, r: 1, gh: gh, D: gh, sold: gh, kf: C.kfNew(gh), hist: [] });   // shelf stock, and the reserve fund
      }
      // people: 48% work (157.5 of 328.2 million); hours so the total matches 2019
      var nw = 0, hsum = 0;
      for (k = 0; k < NA; k++) {
        var work = R() < D.workers / D.people, hrs = 0;
        if (work) { hrs = R() < 0.72 ? 40 + 4 * gauss() : 22 + 6 * gauss(); hrs = Math.max(6, Math.min(60, hrs)); nw++; hsum += hrs; }
        var pref = new Float64Array(n), ps = 0;
        for (var j = 0; j < n; j++) { var b = base.hh[j] * v[j]; pref[j] = b > 0 ? b * Math.exp(0.55 * gauss()) : 0; ps += pref[j]; }
        for (j = 0; j < n; j++) pref[j] /= ps;
        S.agents.push({ work: work, hrs: hrs, pref: pref, bal: 0, inc: 0, spent: 0, basket: null });
      }
      var scaleH = (H0 / WEIGHT) / hsum; S.agents.forEach(function (a) { a.hrs *= scaleH; });
      S.nw = nw; S.log = []; S.Ksum0 = S.units.reduce(function (s2, U) { return s2 + U.K; }, 0) / 1.08; S.invH0 = hoursC0[0]; logp('ok', 'Week 0. The plan is drawn from the 2019 table. Nothing is wrong yet.');
      replan('start');
      drawAll();
    }
    function addAll(a, cs) { var o = Float64Array.from(a); cs.forEach(function (c) { for (var k = 0; k < n; k++) o[k] += c[k]; }); return o; }
    function logp(cls, t) { S.log.unshift([cls, 'W' + S.week + '  ' + t]); if (S.log.length > 80) S.log.length = 80; }

    // ---- System 3: the plan ----
    function labourAvailable() {
      var hs = 0; S.agents.forEach(function (a) { hs += a.hrs; });
      return hs * WEIGHT * (P.week / 100) * S.hoursScale * S.labourShock;
    }
    function replan(why) {
      var L = labourAvailable(), cShare = (P.inv + P.soc + P.adm) / 100;
      // each common fund gets the share of social labour policy gives it (Marx's deductions, decided in System 5)
      var gc = [0, 1, 2].map(function (c) {
        var key = ['inv', 'soc', 'adm'][c], sc = (P[key] / 100) * L / Math.max(hoursC0[c], 1), o = new Float64Array(n);
        for (var k = 0; k < n; k++) o[k] = base.c[c][k] * sc * (c === 1 && D.group[k] === 2 ? S.healthShock : 1);
        return o;
      });
      var g = new Float64Array(n), gh = new Float64Array(n), p = new Float64Array(n), K = new Float64Array(n);
      // people's goods: what is left after the deductions, less what rebuilding the reserve takes, shared out as the regulator says
      var refillH = 0, wantH = 0;
      for (var k = 0; k < n; k++) { var G0 = S.goods[k]; refillH += Math.max(0, (G0.gh * P.reserve - G0.res) / 8) * v[k]; wantH += G0.gh * v[k]; }
      var budget = Math.max(0.2 * (1 - cShare) * L, (1 - cShare) * L - refillH), scaleH = budget / Math.max(wantH, 1);
      for (k = 0; k < n; k++) S.goods[k].gh *= scaleH;
      for (k = 0; k < n; k++) {
        var G = S.goods[k], U = S.units[k];
        var refill = Math.max(0, (G.gh * P.reserve - G.res) / 8);            // rebuild the reserve fund over eight weeks
        gh[k] = G.gh + refill;
        g[k] = gh[k] + gc[0][k] + gc[1][k] + gc[2][k];
        p[k] = NEC[k] ? P.nec : (D.group[k] === 2 || D.group[k] === 3 ? 2 : 1);
        // the planners' view of capacity: what the unit can do, as far as they know (lying units look bigger than they are)
        var known = U.K * (U.known || 1) * (U.audited ? 1 : (1 + U.bias));   // the planners learn of a breakdown only when its alarm reaches them
        K[k] = known * Math.min(1, U.eff) * 0.99;
      }
      ENERGY.forEach(function (k) { K[k] = Math.min(K[k], S.units[k].xplan0 ? S.units[k].xplan0 * P.energy / 100 : K[k]); });
      var pl = C.plan({ A: A, AT: AT, l: h, g: g, p: p, L: L, K: K, v: v, mu0: S.plan ? S.plan.mu : null, floor: 0.2, iters: 30 });
      for (k = 0; k < n; k++) { var U2 = S.units[k]; U2.xplan = pl.x[k]; U2.mu = pl.mu[k]; if (!U2.xplan0) U2.xplan0 = pl.x[k]; }
      S.plan = pl; S.plan.g = g; S.plan.gh = gh; S.plan.L = L; S.plan.share = new Float64Array(n);
      S.plan.flow = new Float64Array(n);
      for (k = 0; k < n; k++) { S.plan.share[k] = g[k] > 0 ? gh[k] / g[k] : 0; S.plan.flow[k] = gh[k] > 0 ? S.goods[k].gh / gh[k] : 0; }
      // the surplus: if labour is left over, take it as leisure (shorter weeks) or as more goods
      var spare = L > 0 ? pl.hoursUsed / L : 1;
      if (pl.lambda === 0 && spare < 0.98) {
        if (P.surplus === 'leisure') { if (spare < 0.97) S.hoursScale = Math.max(0.5, S.hoursScale * (spare + 0.01)); }
        else for (k = 0; k < n; k++) if (base.hh[k] > 0) S.goods[k].gh *= 1 + 0.6 * (1 - spare) * L / Math.max(hoursOf(base.hh), 1);
      } else if (S.hoursScale < 1 && spare > 0.99) S.hoursScale = Math.min(1, S.hoursScale * 1.03);   // capacity has caught up: back towards the week policy set
      S.sinceplan = 0; S.replans++;
      if (why && why !== 'cycle' && why !== 'start') logp('l2', 'System 3 redraws the plan out of cycle: ' + why + '.');
    }

    // ---- one week ----
    function week() {
      S.week++;
      var k, a, t;
      // shocks wear off
      S.shocks = S.shocks.filter(function (sh) { sh.left--; if (sh.left <= 0) { sh.end(); logp('ok', sh.name + ' is over.'); return false; } return true; });
      // System 1: production. Efficiency wanders and recovers; capacity and inputs bind.
      var x = new Float64Array(n), plan = S.plan, lab = labourAvailable(), labRatio = Math.min(1, lab / Math.max(plan.hoursUsed, 1));
      for (k = 0; k < n; k++) {
        var U = S.units[k];
        U.eff += 0.12 * (1 - U.eff) + 0.008 * S.gauss();
        if (S.R() < 0.0015) { U.eff *= 0.75; }                                   // a small breakdown somewhere, now and then
        var eff = Math.max(0.2, Math.min(1.06, U.eff));
        x[k] = Math.min(U.xplan * (0.97 + 0.03 * eff), U.K * U.effShock * eff) * labRatio;   // on plan, unless capacity or efficiency fall short
      }
      // inputs go to production first and to final use with what is left; a unit is held back only when its suppliers cannot
      // even cover what production needs from them, and then in proportion
      for (t = 0; t < 3; t++) {
        var need = new Float64Array(n), rho = new Float64Array(n);
        for (var j = 0; j < n; j++) for (var q = AT.ptr[j]; q < AT.ptr[j + 1]; q++) need[AT.col[q]] += AT.val[q] * x[j];
        for (k = 0; k < n; k++) rho[k] = need[k] > 0 ? Math.min(1, (x[k] + 0.08 * need[k]) / need[k]) : 1;   // units hold a few days of inputs in stock
        for (j = 0; j < n; j++) {
          var lim = 1;
          for (q = AT.ptr[j]; q < AT.ptr[j + 1]; q++) { if (AT.val[q] < 0.02) continue; var r0 = rho[AT.col[q]]; if (r0 < lim) lim = r0; }
          if (lim < 1) x[j] *= lim;
        }
      }
      var used = new Float64Array(n);
      for (k = 0; k < n; k++) { var Uk = S.units[k]; Uk.x = x[k]; Uk.rep = x[k] * (1 + Uk.bias); }
      for (j = 0; j < n; j++) for (q = AT.ptr[j]; q < AT.ptr[j + 1]; q++) used[AT.col[q]] += AT.val[q] * x[j];
      var qa = new Float64Array(n); for (k = 0; k < n; k++) qa[k] = Math.max(0, x[k] - used[k]);
      var hoursWorked = 0; for (k = 0; k < n; k++) hoursWorked += h[k] * x[k];
      // System 3*: audit. Each unit has a chance of a spot check; a liar is caught and its figures corrected.
      for (k = 0; k < n; k++) {
        var U3 = S.units[k];
        if (U3.bias > 0 && S.R() < P.audit / 100) { U3.audited = true; S.auditsCaught++; logp('l2', 'System 3*: an audit finds ' + D.names[k] + ' reporting ' + Math.round(U3.bias * 100) + '% more than it made.'); U3.bias = 0; }
      }
      // Cyberstride: each unit's observed performance against plan, filtered; alarms climb if the unit cannot fix things itself
      for (k = 0; k < n; k++) {
        var U4 = S.units[k], obs = (U4.audited || U4.bias === 0 ? U4.x : U4.rep) / Math.max(U4.xplan, 1e-9), st = C.kfStep(U4.kf, obs);
        U4.z = st.z; U4.perf = obs;
        var bad = st.z < -2.6 || (st.shift && obs < st.forecast) || obs < 0.9;
        if (bad) { U4.age++; } else if (U4.age > 0) { U4.age = Math.max(0, U4.age - 2); }
        var lvl = U4.age >= 9 ? 3 : U4.age >= 4 ? 2 : U4.age >= 1 ? 1 : 0;
        if (lvl > U4.alarm) {
          if (lvl === 1) logp('l1', D.names[k] + ' is under plan (' + Math.round(obs * 100) + '%). The unit is dealing with it.');
          if (lvl === 2) { logp('l2', D.names[k] + ' could not recover alone. The alarm goes up to the planners.'); U4.known = Math.min(1, U4.effShock * Math.min(1, U4.eff)); S.forceReplan = D.names[k] + ' is short'; }
          if (lvl === 3) logp('l3', 'ALGEDONIC: ' + D.names[k] + ' has been failing for nine weeks. This is now a policy question.');
        }
        if (lvl === 0 && U4.alarm >= 2) logp('ok', D.names[k] + ' is back on plan.');
        U4.alarm = lvl; U4.hist.push(obs); if (U4.hist.length > 156) U4.hist.shift();
      }
      // vouchers: a person's credit per hour is what is left after the common funds (Marx's deductions)
      var hhHours = 0; for (k = 0; k < n; k++) hhHours += qa[k] * plan.share[k] * v[k];
      var Hw = 0; S.agents.forEach(function (ag) { if (ag.work) Hw += ag.hrs; }); Hw *= WEIGHT * (P.week / 100) * S.hoursScale;
      // vouchers are issued for the goods planned for people's use this week, not for rebuilding the reserve
      var flowH = 0; for (k = 0; k < n; k++) flowH += qa[k] * plan.share[k] * plan.flow[k] * v[k];   // goods made for use this week, not for the reserve
      var nn = NA - S.nw, rhoV = flowH / Math.max(1, Hw * (1 + (P.allow / 100) * nn / S.nw));
      var meanInc = 0;
      S.agents.forEach(function (ag) { ag.inc = ag.work ? ag.hrs * (P.week / 100) * S.hoursScale * S.labourShock * rhoV : 0; meanInc += ag.inc; });
      meanInc /= S.nw;
      S.agents.forEach(function (ag) { if (!ag.work) ag.inc = meanInc * P.allow / 100; ag.bal += ag.inc; });
      S.rhoV = rhoV; S.meanInc = meanInc;
      // consumer goods: arrivals, demand at voucher prices, sales, clearing ratios
      var Dd = new Float64Array(n), avail = new Float64Array(n);
      for (k = 0; k < n; k++) { var G = S.goods[k]; G.arr = qa[k] * plan.share[k]; G.stock += G.arr * plan.flow[k]; G.res += G.arr * (1 - plan.flow[k]); avail[k] = G.stock; S.taste[k] *= Math.exp(0.006 * S.gauss()); }
      var rw = new Float64Array(n); for (k = 0; k < n; k++) rw[k] = S.taste[k] * Math.pow(S.goods[k].r, -1.2);
      S.agents.forEach(function (ag) {
        var spend = ag.inc + 0.04 * Math.max(0, ag.bal - ag.inc), norm = 0;
        for (var k2 = 0; k2 < n; k2++) norm += ag.pref[k2] * rw[k2];
        ag.want = spend; ag.norm = norm;
        for (k2 = 0; k2 < n; k2++) { var hrsK = spend * ag.pref[k2] * rw[k2] / norm; Dd[k2] += hrsK * WEIGHT / (v[k2] * S.goods[k2].r); }
      });
      var wantH = 0, gotH = 0, fill = new Float64Array(n), price = [];
      for (k = 0; k < n; k++) {
        var G2 = S.goods[k];
        if (Dd[k] > avail[k] && G2.res > 0) { var rel = Math.min(G2.res, Dd[k] - avail[k]); G2.res -= rel; G2.stock += rel; avail[k] += rel; G2.released = rel; } else G2.released = 0;   // the reserve fund covers a shortfall
        var sold = Math.min(Dd[k], avail[k]);
        fill[k] = Dd[k] > 0 ? sold / Dd[k] : 1; G2.stock -= sold; G2.D = Dd[k]; G2.sold = sold;
        wantH += Dd[k] * v[k]; gotH += sold * v[k];
        var ratio = Dd[k] / Math.max(avail[k] - G2.released, G2.gh * 0.05, 1e-9), over = G2.stock / Math.max(G2.gh * 1.5, 1e-9);
        G2.r *= Math.pow(Math.max(0.3, ratio), 0.22); if (over > 1) G2.r *= Math.pow(over, -0.08);
        G2.r = Math.max(0.4, Math.min(3, G2.r));
        if (base.hh[k] > 0) price.push(G2.r);
        // demand at labour-value prices, as System 4 estimates it (what people would take if goods were priced at their value)
        C.kfStep(G2.kf, Dd[k] * Math.pow(G2.r, 1.2) / S.taste[k] * S.taste[k]);
        G2.hist.push([(G2.stock + G2.res) / Math.max(G2.gh, 1e-9), Dd[k] / Math.max(base.hh[k], 1e-9), G2.r]); if (G2.hist.length > 156) G2.hist.shift();
        if (G2.res < 0.25 * G2.gh * P.reserve && base.hh[k] > 0 && !G2.short) { G2.short = 1; logp('l1', 'The reserve of ' + D.names[k].toLowerCase() + ' is nearly used up.'); }
        if (G2.res > 0.6 * G2.gh * P.reserve) G2.short = 0;
      }
      // spending: each person pays for what they actually got; unspent vouchers stay with them and earn nothing
      S.agents.forEach(function (ag) {
        var paid = 0, bk = [];
        for (var k3 = 0; k3 < n; k3++) { var hrsK = ag.want * ag.pref[k3] * rw[k3] / ag.norm * fill[k3]; paid += hrsK; if (hrsK > 0) bk.push([k3, hrsK]); }
        ag.bal -= paid; ag.spent = paid; ag.basket = bk;
      });
      price.sort(function (p1, p2) { return p1 - p2; });
      var sat = wantH > 0 ? gotH / wantH : 1;
      // System 4: investment. New capacity goes where the shadow prices say capacity is short; old capacity wears out.
      var invH = 0; for (k = 0; k < n; k++) invH += qa[k] * (S.plan.g[k] > 0 ? (base.c[0][k] * P.inv / DEF.inv) / S.plan.g[k] : 0) * v[k];
      var ksum = 0, wsum = 0; S.units.forEach(function (U5) { ksum += U5.K; wsum += U5.K * (1 + 40 * U5.mu / Math.max(v[0], 1e-9)); });
      var kappa = (0.075 / W) * S.Ksum0 / Math.max(S.invH0, 1);
      S.units.forEach(function (U6, k4) { U6.K *= 1 - 0.05 / W; U6.K += kappa * invH * (U6.K * (1 + 40 * U6.mu / Math.max(v[0], 1e-9))) / wsum; });
      // the record
      var consH = 0; for (k = 0; k < n; k++) consH += S.goods[k].sold * v[k];
      S.hist.push({ sat: sat, cons: consH / Math.max(hoursHH0, 1), H: S.plan.harmony / n, L: lab, used: hoursWorked, p10: price[Math.floor(price.length * 0.1)], p50: price[Math.floor(price.length * 0.5)], p90: price[Math.floor(price.length * 0.9)], wk: P.week * S.hoursScale * S.labourShock });
      if (S.hist.length > 156) S.hist.shift();
      // System 2 and 3: targets for people's goods, then the plan, every four weeks (or at once if an alarm demands it)
      S.sinceplan++;
      if (S.sinceplan >= 4 || S.forceReplan) {
        for (k = 0; k < n; k++) {
          var G3 = S.goods[k], old = G3.gh, nu;
          if (base.hh[k] <= 0) continue;
          if (P.model) nu = Math.max(0, G3.kf.m) * 0.7 + old * 0.3 * Math.pow(G3.r, 0.3);             // a model of demand (good regulator)
          else nu = old * Math.pow(G3.r, P.s2 ? 0.45 : 1.6);                                      // feedback alone (Towards a New Socialism)
          if (P.s2) nu = Math.max(old * 0.9, Math.min(old * 1.1, 0.6 * nu + 0.4 * old));      // System 2: no lurches
          G3.gh = nu;
        }
        var why = S.forceReplan; S.forceReplan = null;
        replan(why || 'cycle');
      }
    }
    function mul(a, b) { var o = new Float64Array(n); for (var k = 0; k < n; k++) o[k] = a[k] * b[k]; return o; }

    // ---- shocks ----
    var SHOCKS = {
      drought: function () { var U = S.units[0]; U.effShock = 0.5; return { name: 'The drought', left: 16, end: function () { U.effShock = 1; U.known = 1; S.forceReplan = 'farms have recovered'; } }; },
      fire: function () { var U = S.units[12]; U.effShock = 0.45; return { name: 'The fire at the chip plant', left: 10, end: function () { U.effShock = 1; U.known = 1; S.forceReplan = 'the chip plant is rebuilt'; } }; },
      pandemic: function () { S.labourShock = 0.9; S.healthShock = 1.4; S.forceReplan = 'an epidemic: 10% of hours lost, health care up 40%'; return { name: 'The epidemic', left: 18, end: function () { S.labourShock = 1; S.healthShock = 1; S.forceReplan = 'the epidemic is over'; } }; },
      taste: function () { var ks = [20, 40, 62, 16, 64, 41], k = ks[Math.floor(S.R() * ks.length)]; S.taste[k] *= 1.6; logp('l1', 'People suddenly want far more ' + D.names[k].toLowerCase() + '. Nobody told the planners.'); return null; },
      lies: function () { var c = 0; S.units.forEach(function (U) { if (S.R() < 0.2) { U.bias = 0.12 + 0.1 * S.R(); U.audited = false; c++; } }); logp('l2', c + ' units start reporting more than they make.'); return null; }
    };
    function shock(name) {
      var sh = SHOCKS[name](); if (sh) { S.shocks.push(sh); logp('l2', sh.name + ' begins.'); }
      drawAll();
    }

    // ---- the policy pane (System 5) ----
    var CTL = [
      ['h', 'The working week'],
      ['week', 'Hours of the 2019 working week', 60, 120, 1, function (x) { return Math.round(x) + '%'; }, 'Fewer hours, fewer goods: the plan tells you what gives first.'],
      ['surplus', 'If labour is left over', 'sel', [['leisure', 'take it as free time'], ['goods', 'make more goods']]],
      ['h', 'Deductions for common funds (Marx, 1875)'],
      ['inv', 'Expansion and replacement of production', 2, 40, 0.5, function (x) { return x.toFixed(1) + '% of labour'; }, 'New capacity goes where the shadow prices are highest.'],
      ['soc', 'Common needs: schools, health, care', 2, 50, 0.5, function (x) { return x.toFixed(1) + '% of labour'; }, 'Free at the point of use.'],
      ['adm', 'Administration and defence', 1, 30, 0.5, function (x) { return x.toFixed(1) + '% of labour'; }, '"Very considerably restricted", Marx wrote, "from the very outset".'],
      ['reserve', 'Reserve stocks', 0.5, 8, 0.5, function (x) { return x + ' weeks of goods'; }, 'Insurance against accidents and disruptions.'],
      ['allow', 'For those unable to work', 0, 100, 5, function (x) { return x + '% of an average worker\'s vouchers'; }, 'Children, retired people, the sick.'],
      ['h', 'Priorities and limits'],
      ['nec', 'Priority of necessities', 1, 6, 0.5, function (x) { return x + '×'; }, 'Food, housing, utilities. A shortage of these hurts this much more.'],
      ['energy', 'Cap on oil, gas, mining and power', 50, 150, 5, function (x) { return x + '% of 2019'; }, 'An ecological limit the plan must live within.'],
      ['h', 'How the control works'],
      ['model', 'Planners\' regulator', 'sel', [['1', 'a model of demand (Conant and Ashby)'], ['0', 'feedback on prices alone']]],
      ['s2', 'System 2, anti-oscillation', 'sel', [['1', 'on'], ['0', 'off: watch the targets swing']]],
      ['audit', 'System 3*, audit rate', 0, 50, 1, function (x) { return x + '% of units a week'; }, 'Without audits, lying units go unnoticed.']
    ];
    function buildPolicy() {
      var o = '';
      CTL.forEach(function (c) {
        if (c[0] === 'h') { o += '<h3>' + esc(c[1]) + '</h3>'; return; }
        if (c[2] === 'sel') { o += '<div class="cy-ctl"><label>' + esc(c[1]) + '</label><select aria-label="' + esc(c[1]) + '" data-k="' + c[0] + '">' + c[3].map(function (op) { return '<option value="' + op[0] + '">' + esc(op[1]) + '</option>'; }).join('') + '</select></div>'; return; }
        o += '<div class="cy-ctl"><label>' + esc(c[1]) + ' <b data-o="' + c[0] + '"></b></label><input type="range" aria-label="' + esc(c[1]) + '" data-k="' + c[0] + '" min="' + c[2] + '" max="' + c[3] + '" step="' + c[4] + '"><small>' + esc(c[6]) + '</small></div>';
      });
      o += '<button type="button" class="cy-btn" id="cy-def">Back to 2019</button>';
      $('cy-pol').innerHTML = o;
      $('cy-pol').querySelectorAll('[data-k]').forEach(function (el) {
        var k = el.getAttribute('data-k');
        el.addEventListener('input', function () {
          if (k === 'surplus') P[k] = el.value; else if (k === 'model' || k === 's2') P[k] = el.value === '1'; else P[k] = +el.value;
          syncPolicy(); S.forceReplan = S.forceReplan || null; S.sinceplan = 99;
          if (!running) { replan('policy changed'); drawAll(); }
        });
      });
      $('cy-def').addEventListener('click', function () { resetPolicy(); syncPolicy(); replan('policy reset'); drawAll(); });
      syncPolicy();
    }
    function syncPolicy() {
      $('cy-pol').querySelectorAll('[data-k]').forEach(function (el) { var k = el.getAttribute('data-k'), val = P[k]; el.value = typeof val === 'boolean' ? (val ? '1' : '0') : val; });
      CTL.forEach(function (c) { var o = $('cy-pol').querySelector('[data-o="' + c[0] + '"]'); if (o) o.textContent = c[5](P[c[0]]); });
    }

    // ---- drawing ----
    var ctx = room.getContext('2d'), hexes = [], dpr = 1;
    function layout() {
      dpr = Math.min(2, window.devicePixelRatio || 1);
      var Wd = room.clientWidth, Ht = room.clientHeight; room.width = Wd * dpr; room.height = Ht * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var narrow = Wd < 600, left = narrow ? 0 : Math.min(250, Wd * 0.24), top = narrow ? 150 : 0;
      var gw = Wd - left - 20, gh = Ht - top - 20;
      // honeycomb, grouped: units sorted by group so neighbours belong together
      var order = []; for (var k = 0; k < n; k++) order.push(k); order.sort(function (a, b) { return D.group[a] - D.group[b] || a - b; });
      var cols = Math.max(6, Math.round(Math.sqrt(n * gw / gh * 1.15))), rows = Math.ceil(n / cols);
      var r = Math.min(gw / (cols + 0.5) / 1.732, gh / (rows * 1.5 + 0.5)); r = Math.max(10, r);
      var w = r * 1.732, ox = left + 10 + (gw - (cols + 0.5) * w) / 2 + w / 2, oy = top + 10 + (narrow ? 0 : (gh - (rows * 1.5 + 0.5) * r) / 2) + r;
      hexes = order.map(function (k2, idx) { var row = Math.floor(idx / cols), col = idx % cols; return { k: k2, x: ox + col * w + (row % 2 ? w / 2 : 0), y: oy + row * r * 1.5, r: r * 0.94 }; });
      layout.narrow = narrow; layout.left = left; layout.W = Wd; layout.H = Ht;
    }
    function hexPath(x, y, r) { ctx.beginPath(); for (var i = 0; i < 6; i++) { var a = Math.PI / 6 + i * Math.PI / 3; ctx[i ? 'lineTo' : 'moveTo'](x + r * Math.cos(a), y + r * Math.sin(a)); } ctx.closePath(); }
    var t0 = performance.now();
    function drawRoom() {
      var Wd = layout.W, Ht = layout.H, now = (performance.now() - t0) / 1000;
      ctx.clearRect(0, 0, Wd, Ht);
      // VSM column
      var boxes = [['5', 'POLICY', 'Week ' + Math.round(P.week * S.hoursScale * S.labourShock) + '% · energy cap ' + P.energy + '%'], ['4', 'INTELLIGENCE', 'forecasts · investment'], ['3', 'CONTROL', 'plan: λ ' + S.plan.lambda.toFixed(3) + ' h/h'], ['3*', 'AUDIT', P.audit + '% a week · caught ' + S.auditsCaught], ['2', 'ANTI-OSCILLATION', P.s2 ? 'on' : 'OFF']];
      var algo = S.units.reduce(function (m, U) { return Math.max(m, U.alarm); }, 0);
      if (!layout.narrow) {
        var bx = 14, bw = layout.left - 24, bh = Math.min(64, (Ht - 40) / 6.2), gap = (Ht - 20 - bh * 5) / 5;
        boxes.forEach(function (b, i) {
          var y = 10 + i * (bh + gap);
          var hot = (i === 0 && algo === 3) || (i === 2 && S.sinceplan === 0) || (i === 3 && S.units.some(function (U) { return U.bias > 0; }));
          ctx.strokeStyle = hot ? (i === 0 ? RED : ORA) : '#3A3A3A'; ctx.lineWidth = hot ? 2 : 1; ctx.strokeRect(bx, y, bw, bh);
          if (i === 0 && algo === 3) { ctx.fillStyle = 'rgba(255,42,42,' + (0.12 + 0.1 * Math.sin(now * 6)) + ')'; ctx.fillRect(bx, y, bw, bh); }
          ctx.fillStyle = '#FF6B5E'; ctx.font = '600 11px ui-monospace, monospace'; ctx.fillText('SYSTEM ' + b[0], bx + 10, y + 18);
          ctx.fillStyle = '#FFFFFF'; ctx.font = '700 14px ui-monospace, monospace'; ctx.fillText(b[1], bx + 10, y + 36);
          ctx.fillStyle = '#9A9089'; ctx.font = '11px ui-monospace, monospace'; ctx.fillText(b[2], bx + 10, y + 52, bw - 16);
          if (i < 4) { ctx.strokeStyle = '#2A2A2A'; ctx.beginPath(); ctx.moveTo(bx + bw / 2, y + bh); ctx.lineTo(bx + bw / 2, y + bh + gap); ctx.stroke(); }
        });
        // the line from System 2/3 out to the units, and the algedonic channel straight to System 5
        ctx.strokeStyle = '#2A2A2A'; ctx.beginPath(); ctx.moveTo(bx + bw, 10 + 2 * (bh + gap) + bh / 2); ctx.lineTo(layout.left + 6, 10 + 2 * (bh + gap) + bh / 2); ctx.stroke();
        ctx.strokeStyle = algo === 3 ? RED : '#3A1A1A'; ctx.setLineDash([4, 5]); ctx.beginPath(); ctx.moveTo(bx + bw + 4, Ht - 14); ctx.lineTo(bx + bw + 4, 10 + bh / 2); ctx.lineTo(bx + bw, 10 + bh / 2); ctx.stroke(); ctx.setLineDash([]);
        ctx.save(); ctx.translate(bx + bw + 12, Ht / 2 + 60); ctx.rotate(-Math.PI / 2); ctx.fillStyle = algo === 3 ? RED : '#5A3A3A'; ctx.font = '10px ui-monospace, monospace'; ctx.fillText('ALGEDONIC CHANNEL', 0, 0); ctx.restore();
      } else {
        var bw2 = (Wd - 20) / 5;
        boxes.forEach(function (b, i) {
          var x0 = 10 + i * bw2, hot = (i === 0 && algo === 3);
          ctx.strokeStyle = hot ? RED : '#3A3A3A'; ctx.strokeRect(x0 + 2, 10, bw2 - 4, 120);
          ctx.fillStyle = '#FF6B5E'; ctx.font = '600 10px ui-monospace, monospace'; ctx.fillText('S' + b[0], x0 + 8, 26);
          var shortName = ['POLICY', 'FUTURE', 'CONTROL', 'AUDIT', 'DAMPING'][i];
          ctx.fillStyle = '#FFFFFF'; ctx.font = '700 9px ui-monospace, monospace'; ctx.fillText(shortName, x0 + 8, 44, bw2 - 14);
          ctx.fillStyle = '#9A9089'; ctx.font = '8.5px ui-monospace, monospace'; wrapText(b[2].replace(' · ', ' '), x0 + 8, 64, bw2 - 14, 11);
        });
      }
      // the units
      hexes.forEach(function (hx) {
        var U = S.units[hx.k], grp = D.groups[D.group[hx.k]], col = grp ? grp[2] : '#888';
        var fillA = U.alarm === 3 ? RED : U.alarm === 2 ? ORA : U.alarm === 1 ? AMB : null;
        hexPath(hx.x, hx.y, hx.r);
        if (fillA) { ctx.fillStyle = fillA; ctx.globalAlpha = U.alarm === 3 ? 0.55 + 0.35 * Math.sin(now * 6) : 0.75; ctx.fill(); ctx.globalAlpha = 1; }
        else { ctx.fillStyle = '#0D0D0D'; ctx.fill(); }
        ctx.strokeStyle = hx.k === S.sel ? '#FFFFFF' : col; ctx.lineWidth = hx.k === S.sel ? 2.5 : 1; ctx.stroke();
        // performance bar: actual over plan
        var perf = Math.max(0, Math.min(1.1, U.x / Math.max(U.xplan, 1e-9)));
        ctx.fillStyle = fillA ? '#000' : col; ctx.globalAlpha = 0.85; ctx.fillRect(hx.x - hx.r * 0.55, hx.y + hx.r * 0.42, hx.r * 1.1 * perf / 1.1, Math.max(2, hx.r * 0.08)); ctx.globalAlpha = 1;
        // capacity shadow price: a dot that grows when this unit is a bottleneck
        if (U.mu > 1e-7) { var mr = Math.min(hx.r * 0.25, 2 + Math.sqrt(U.mu / v[hx.k]) * hx.r * 0.5); ctx.beginPath(); ctx.arc(hx.x + hx.r * 0.45, hx.y - hx.r * 0.45, mr, 0, 7); ctx.fillStyle = '#B48CFF'; ctx.fill(); }
        if (hx.r > 22) {
          var fs = hx.r > 40 ? 11 : hx.r > 30 ? 9.5 : 8.5; ctx.font = '600 ' + fs + 'px ui-monospace, monospace';
          while (fs > 7 && longestWord(D.names[hx.k]) > hx.r * 1.55) { fs -= 0.5; ctx.font = '600 ' + fs + 'px ui-monospace, monospace'; }
          ctx.fillStyle = fillA ? '#000' : TXT; ctx.textAlign = 'center';
          wrapText(D.names[hx.k], hx.x, hx.y - hx.r * 0.12, hx.r * 1.55, fs + 1.5, true);
          ctx.textAlign = 'left';
        }
      });
      ctx.fillStyle = '#6E6660'; ctx.font = '10px ui-monospace, monospace';
      ctx.fillText('bar: output ÷ plan   ● bottleneck (shadow price)   amber · orange · red: unit · planners · policy', (layout.narrow ? 10 : layout.left + 10), Ht - 6);
    }
    function longestWord(t) { return t.split(' ').reduce(function (m, w) { return Math.max(m, ctx.measureText(w).width); }, 0); }
    function wrapText(t, x, y, maxW, lh, centre) {
      var words = t.split(' '), line = '', lines = [];
      words.forEach(function (w) { var test = line ? line + ' ' + w : w; if (ctx.measureText(test).width > maxW && line) { lines.push(line); line = w; } else line = test; });
      lines.push(line); if (centre) y -= (lines.length - 1) * lh / 2;
      lines.slice(0, 3).forEach(function (l, i) { ctx.fillText(l, x, y + i * lh); });
    }
    function chart(id, series, opts) {
      var cv = $(id), c = cv.getContext('2d'), w = cv.clientWidth, hgt = cv.clientHeight;
      cv.width = w * dpr; cv.height = hgt * dpr; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, hgt);
      var lo = opts.lo, hi = opts.hi;
      if (lo == null || hi == null) { var mn = Infinity, mx = -Infinity; series.forEach(function (s) { s.d.forEach(function (y) { if (y < mn) mn = y; if (y > mx) mx = y; }); }); if (mn > mx) { mn = 0; mx = 1; } if (lo == null) lo = mn - (mx - mn) * 0.1; if (hi == null) hi = mx + (mx - mn) * 0.1 + 1e-9; }
      c.strokeStyle = '#1E1E1E'; c.lineWidth = 1; for (var g = 0; g <= 2; g++) { var yy = hgt * g / 2; c.beginPath(); c.moveTo(0, yy); c.lineTo(w, yy); c.stroke(); }
      if (opts.ref != null) { var yr = hgt - (opts.ref - lo) / (hi - lo) * hgt; c.strokeStyle = '#3A3A3A'; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(0, yr); c.lineTo(w, yr); c.stroke(); c.setLineDash([]); }
      series.forEach(function (s) {
        if (!s.d.length) return; c.strokeStyle = s.c; c.lineWidth = s.w || 1.6; c.beginPath();
        s.d.forEach(function (y, i) { var px = s.d.length === 1 ? w : i / 155 * w + (156 - s.d.length) / 155 * w * 0, py = hgt - (y - lo) / (hi - lo) * hgt; px = (i + 156 - s.d.length) / 155 * w; c[i ? 'lineTo' : 'moveTo'](px, Math.max(1, Math.min(hgt - 1, py))); });
        c.stroke();
      });
      c.fillStyle = '#6E6660'; c.font = '10px ui-monospace, monospace'; c.fillText(opts.fmt(hi), 2, 10); c.fillText(opts.fmt(lo), 2, hgt - 3);
    }
    function drawCharts() {
      var Hh = S.hist;
      chart('cy-c1', [{ d: Hh.map(function (q) { return q.sat * 100; }), c: '#7FD88A' }, { d: Hh.map(function (q) { return q.cons * 100; }), c: '#FFFFFF', w: 1.2 }, { d: Hh.map(function (q) { return q.wk; }), c: '#4DA3FF', w: 1 }], { lo: 50, hi: 120, ref: 100, fmt: function (y) { return y.toFixed(0) + '%'; } });
      var last = Hh[Hh.length - 1] || { sat: 1, cons: 1, wk: 100, L: 0, used: 0, p10: 1, p50: 1, p90: 1 };
      $('cy-c1t').innerHTML = '<span style="color:#7FD88A">wants met ' + (last.sat * 100).toFixed(1) + '%</span> · <span style="color:#FFF">goods ' + (last.cons * 100).toFixed(0) + '% of 2019</span> · <span style="color:#4DA3FF">week ' + last.wk.toFixed(0) + '%</span>';
      chart('cy-c2', [{ d: Hh.map(function (q) { return q.L / 1e9; }), c: '#6E6660' }, { d: Hh.map(function (q) { return q.used / 1e9; }), c: RED }], { fmt: function (y) { return y.toFixed(1) + 'bn'; } });
      $('cy-c2t').textContent = !Hh.length ? 'Press Run and the weeks start to go by' : 'Worked ' + bn(last.used) + ' of ' + bn(last.L) + ' available';
      chart('cy-c3', [{ d: Hh.map(function (q) { return q.p90; }), c: '#5A3A3A', w: 1 }, { d: Hh.map(function (q) { return q.p10; }), c: '#5A3A3A', w: 1 }, { d: Hh.map(function (q) { return q.p50; }), c: '#FF9F43' }], { lo: 0.4, hi: 2.2, ref: 1, fmt: function (y) { return y.toFixed(1) + '×'; } });
      $('cy-c3t').textContent = 'Middle good ' + last.p50.toFixed(2) + '×; 80% between ' + last.p10.toFixed(2) + ' and ' + last.p90.toFixed(2);
      var G = S.goods[S.sel], gh = G.hist;
      $('cy-c4h').textContent = D.names[S.sel];
      chart('cy-c4', [{ d: gh.map(function (q) { return q[0]; }), c: '#4DA3FF' }, { d: gh.map(function (q) { return q[1]; }), c: '#FF4FA3' }, { d: gh.map(function (q) { return q[2]; }), c: '#FF9F43', w: 1 }], { lo: 0, hi: Math.max(4, P.reserve * 1.6), fmt: function (y) { return y.toFixed(1); } });
      $('cy-c4t').innerHTML = base.hh[S.sel] > 0 ? '<span style="color:#4DA3FF">stock, weeks</span> · <span style="color:#FF4FA3">demand ÷ 2019</span> · <span style="color:#FF9F43">price ÷ value</span>' : 'Not sold for vouchers: provided in common or used in production.';
    }
    function drawSide() {
      var k = S.sel, U = S.units[k], G = S.goods[k], pl = S.plan;
      var u = '<h3>' + esc(D.names[k]) + '</h3><div class="cy-kv">' +
        '<span>Industry (BEA)</span><b style="font-weight:400;max-width:180px">' + esc(D.long[k]) + '</b>' +
        '<span>Output ÷ plan this week</span><b>' + (U.x / Math.max(U.xplan, 1e-9) * 100).toFixed(1) + '%</b>' +
        '<span>Plan ÷ capacity</span><b>' + (U.xplan / Math.max(U.K * U.effShock, 1e-9) * 100).toFixed(1) + '%</b>' +
        '<span>Efficiency</span><b>' + (U.eff * U.effShock * 100).toFixed(0) + '%</b>' +
        '<span>Labour value</span><b>' + fmt(v[k] / 1000, 1) + ' h per $1,000</b>' +
        '<span>Direct labour</span><b>' + fmt(h[k] / 1000, 1) + ' h per $1,000</b>' +
        '<span>Shadow price of capacity</span><b>' + (U.mu > 1e-9 ? fmt(U.mu / 1000, 2) + ' h per $1,000' : 'none: not a bottleneck') + '</b>' +
        '<span>Forecast surprise (z)</span><b>' + (U.z || 0).toFixed(2) + '</b>' +
        '<span>Alarm</span><b style="color:' + [TXT, AMB, ORA, RED][U.alarm] + '">' + ['none', 'unit is handling it', 'with the planners', 'algedonic: policy'][U.alarm] + '</b>' +
        (U.bias > 0 ? '<span>Reporting</span><b style="color:' + ORA + '">+' + Math.round(U.bias * 100) + '% (not yet audited)</b>' : '') +
        '</div>';
      if (base.hh[k] > 0) u += '<h3>As a consumer good</h3><div class="cy-kv"><span>Price in vouchers ÷ labour value</span><b>' + G.r.toFixed(2) + '×</b><span>In stock and reserve</span><b>' + ((G.stock + G.res) / Math.max(G.gh, 1e-9)).toFixed(1) + ' weeks</b><span>Demand ÷ 2019</span><b>' + (G.D / base.hh[k] * 100).toFixed(0) + '%</b><span>Share going to people</span><b>' + (D.split[k][0] * 100).toFixed(0) + '%</b></div>';
      u += '<p style="font-size:13px;color:#9A9089">The labour value counts every hour, direct and in all inputs, back through the whole economy. The shadow price is what one more unit of capacity here would be worth in hours: the plan puts new investment where it is highest.</p>';
      $('cy-unit').innerHTML = u;
      // a person
      var ag = S.agents[S.hhSel];
      var top = (ag.basket || []).slice().sort(function (a, b) { return b[1] - a[1]; }).slice(0, 6);
      var ded = ag.work ? ag.hrs * (P.week / 100) * S.hoursScale * S.labourShock * (1 - S.rhoV) : 0;
      $('cy-hh').innerHTML = '<h3>Person ' + (S.hhSel + 1) + ' of 3,000 · ' + (ag.work ? 'works' : 'does not work for pay') + '</h3><div class="cy-kv">' +
        (ag.work ? '<span>Hours worked this week</span><b>' + (ag.hrs * (P.week / 100) * S.hoursScale * S.labourShock).toFixed(1) + '</b><span>Kept back for common funds</span><b>' + (ded || 0).toFixed(1) + ' h</b><span>Credited in vouchers</span><b>' + ag.inc.toFixed(1) + ' h</b>'
          : '<span>Allowance from the common fund</span><b>' + ag.inc.toFixed(1) + ' h</b>') +
        '<span>Spent this week</span><b>' + ag.spent.toFixed(1) + ' h</b><span>Unspent, kept (earns nothing)</span><b>' + Math.max(0, ag.bal).toFixed(1) + ' h</b></div>' +
        '<h3>What they got</h3><div class="cy-kv">' + top.map(function (b) { return '<span>' + esc(D.names[b[0]]) + '</span><b>' + b[1].toFixed(1) + ' h</b>'; }).join('') + '</div>' +
        (!(S.rhoV >= 0) ? '<p style="font-size:13px;color:#9A9089">Nobody has worked yet. Press Run.</p>' : '<p style="font-size:13px;color:#9A9089">Every hour worked is credited at ' + (S.rhoV * 100).toFixed(0) + ' minutes of goods per hour, the same for everyone. The rest builds and runs what everyone shares: what Marx called the deductions.</p>') +
        '<button type="button" class="cy-btn" id="cy-hhn">Another person</button>';
      var nb = $('cy-hhn'); if (nb) nb.onclick = function () { S.hhSel = Math.floor(Math.random() * NA); drawSide(); };
      // systems
      var nAl = [0, 0, 0, 0]; S.units.forEach(function (U2) { nAl[U2.alarm]++; });
      var bottl = S.units.map(function (U3, i2) { return [U3.mu / Math.max(v[i2], 1e-9), i2]; }).filter(function (q) { return q[0] > 1e-6; }).sort(function (a, b) { return b[0] - a[0]; }).slice(0, 4);
      var vBits = C.varietyBits(n * 2 + n, 10), cBits = C.varietyBits(n, 4) ;
      $('cy-eye').innerHTML = '<h3>System 3: the plan</h3><div class="cy-kv">' +
        '<span>Labour available</span><b>' + bn(pl.L) + ' h/wk</b><span>Labour the targets want</span><b>' + bn(pl.hoursWanted) + '</b><span>Labour the plan uses</span><b>' + bn(pl.hoursUsed) + '</b>' +
        '<span>Shadow price of an hour (λ)</span><b>' + pl.lambda.toFixed(3) + '</b><span>Harmony, per good</span><b>' + (pl.harmony / n).toFixed(4) + '</b><span>Solver rounds</span><b>' + pl.outer + '</b><span>Plans drawn so far</span><b>' + S.replans + '</b></div>' +
        '<h3>Bottlenecks (shadow prices)</h3><div class="cy-kv">' + (bottl.length ? bottl.map(function (b) { return '<span>' + esc(D.names[b[1]]) + '</span><b>' + b[0].toFixed(3) + '</b>'; }).join('') : '<span>None binding</span><b></b>') + '</div>' +
        '<h3>Requisite variety</h3><p style="font-size:13px">The environment the planners face has about <b>' + Math.round(vBits) + ' bits</b> of variety a week (output, stocks and demand of 71 goods, each told apart at ten levels). The operations room shows only <b>' + Math.round(cBits) + ' bits</b>: four alarm states per unit. The gap is absorbed below, by units fixing their own trouble. That is Ashby\'s law at work: only variety can destroy variety, so the centre must not try to hold it all.</p>' +
        '<h3>Alarms now</h3><div class="cy-kv"><span>Units handling their own</span><b>' + nAl[1] + '</b><span>With the planners</span><b>' + nAl[2] + '</b><span>Algedonic, at policy</span><b>' + nAl[3] + '</b></div>';
      $('cy-log').innerHTML = S.log.slice(0, 40).map(function (l) { return '<p class="' + l[0] + '">' + esc(l[1]) + '</p>'; }).join('') || '<p class="ok">Quiet.</p>';
      var yr = 2019 + Math.floor(S.week / 52), wk = S.week % 52 + 1;
      $('cy-clock').textContent = 'YEAR ' + (yr - 2018) + ' · WEEK ' + wk;
    }
    function drawAll() { drawRoom(); drawCharts(); drawSide(); }

    // ---- controls ----
    var running = false, speed = 4, acc = 0, lastT = 0;
    function loop(ts) {
      if (!running) return;
      var dt = Math.min(0.25, (ts - (lastT || ts)) / 1000); lastT = ts; acc += dt * speed;
      var steps = 0; while (acc >= 1 && steps < 8) { week(); acc -= 1; steps++; }
      if (steps) { drawCharts(); drawSide(); }
      drawRoom(); requestAnimationFrame(loop);
    }
    $('cy-run').addEventListener('click', function () { running = !running; this.textContent = running ? 'Pause' : 'Run'; this.classList.toggle('on', running); if (running) { lastT = 0; requestAnimationFrame(loop); } });
    $('cy-step').addEventListener('click', function () { week(); drawAll(); });
    $('cy-reset').addEventListener('click', function () { reset(); });
    document.querySelectorAll('[data-speed]').forEach(function (b) { b.addEventListener('click', function () { speed = +b.getAttribute('data-speed'); document.querySelectorAll('[data-speed]').forEach(function (q) { q.classList.toggle('on', q === b); }); }); });
    document.querySelectorAll('[data-shock]').forEach(function (b) { b.addEventListener('click', function () { shock(b.getAttribute('data-shock')); }); });
    document.querySelectorAll('.cy-tabs button').forEach(function (b) { b.addEventListener('click', function () { var t = b.getAttribute('data-tab'); document.querySelectorAll('.cy-tabs button').forEach(function (q) { q.classList.toggle('on', q === b); }); document.querySelectorAll('.cy-pane').forEach(function (p) { p.hidden = p.getAttribute('data-pane') !== t; }); }); });
    room.addEventListener('click', function (e) {
      var rc = room.getBoundingClientRect(), mx = e.clientX - rc.left, my = e.clientY - rc.top, best = null, bd = 1e9;
      hexes.forEach(function (hx) { var d = Math.hypot(hx.x - mx, hx.y - my); if (d < bd) { bd = d; best = hx; } });
      if (best && bd < best.r * 1.1) { S.sel = best.k; document.querySelector('.cy-tabs [data-tab="unit"]').click(); drawAll(); }
    });
    window.addEventListener('resize', function () { layout(); drawAll(); });
    // window.CY_OPS lets tests step the model without the clock
    window.CY_OPS = { step: function (k) { for (var i = 0; i < (k || 1); i++) week(); drawAll(); return S; }, shock: shock, P: P, state: function () { return S; } };

    // calibration constants for investment, measured at the start
    layout(); buildPolicy();
    reset();
  }
})();
