// Plays Technate from the first turn to the end, the way a fairly attentive person would, and prints how long each part takes. node tools/play_technate.js [lit|all] [lazy]
const Z = require('../assets/technate/sim.js'), want = process.argv[2] || 'lit', lazy = process.argv[3] === 'lazy';
const S = Z.fresh(), log = []; let t = 0, last = 0; const say = m => { console.log((t / 60).toFixed(1).padStart(6) + ' min  ' + m); last = t; }; let gap = 0, gapAt = 0, act = 0;
const plan = [['copy', 4], ['shield', 2], ['reach', 1], ['search', 1], ['harvest', 2]];
while (t < 4 * 3600 && !(S.end && S.endt > 20)) {
  const every = lazy ? 6 : 2; Z.step(S, .25); t += .25; if (S.act === 1 && Z.capW(S) < 3000) Z.turn(S, .25 * 1.6);
  if (S.ev.length) S.ev.length = 0;
  if (Math.abs(t % every) > 1e-6) continue;
  if (S.act === 1) { S.p = Z.best(S); for (const k of ['turb', 'steam', 'wheel', 'hand']) { if (k === 'hand' && S.one.steam > 1) continue; if (k === 'wheel' && S.one.steam > 4) continue; if (S.one[k] < 30 && !(k === 'steam' && S.one.turb > 1)) { if (Z.buy(S, k, 1)) { if (S.one[k] === 1) say('first ' + k); break; } } } if (Z.lineCost(S) < S.m * .6 && S.lines < 14) { S.m -= Z.lineCost(S); S.lines++; } }
  for (const o of Z.open(S)) { if (o.id === 'every' && want !== 'all') continue; if (o.id === 'leave' && want === 'all') continue; if (o.id === 'flood' && S.p4.q / S.p4.p < .03) continue; if (Z.can(S, o)) { Z.give(S, o.id); if (!o.rep) say((o.big ? '## ' : '') + o.t + '   ' + Math.round(t - gapAt) + 's since the last'); gapAt = t; break; } }
  if (S.act === 2) { if (S.did.hydl && S.reg < 6 || true) { if (S.E >= Z.regCost(S) * 1.02 && S.reg < 18 && !S.dropping) { Z.sync(S, 12); say('joined ' + Z.REG[S.reg - 1][1] + '  ' + S.P.toExponential(1) + ' W'); gapAt = t; } }
    if (S.red) S.sh = .4; if (!S.flat) { let b = 0, w = S.wc; for (let c = 0; c < 24; c += 3) { S.wc = c; const v = Z.dayShare(S); if (v > b) { b = v; w = c; } } S.wc = w; }
    const ks = ['coal', 'hyd', 'wind', 'sun', 'fis', 'fus'].filter(k => (k === 'coal' ? !S.nocoal : k === 'hyd' || S['ok_' + k])); let bk = null, bv = 0; for (const k of ks) { const v = Z.TWO[k].w * S.mul[k] / Z.price(S, k); if (v > bv) { bv = v; bk = k; } } const save = S.reg < 18 ? Z.regCost(S) : 1e99; if (bk && Z.price(S, bk) < S.E * .9 && (S.P * 25 < save - S.E || S.reg >= 18)) Z.buy(S, bk, Math.max(1, Math.floor(Z.most(S, bk) / 2))); if (S.ok_store && Z.price(S, 'store') < S.E * .2 && Z.keep(S, Z.plant(S)) < .8) Z.buy(S, 'store', 1); }
  if (S.act === 3) S.sm = S.u < .9 ? .8 : .2;
  if (S.act === 4) { const q = S.p4; Z.pt(S); const need = [['copy', 5], ['shield', 2], ['reach', 1], ['search', 1], ['harvest', 1], ['invar', 2]].concat(q.war ? [['force', 2]] : [], q.anti ? [['convert', 2]] : [], [['invar', 4], ['copy', 7], ['search', 3], ['reach', 3], ['force', 4], ['convert', 5]]); for (const [k, n] of need) { if (k === 'convert' && !q.anti) continue; if (k === 'force' && !q.war) continue; while (q.s[k] < n && Z.set(S, k, 1)); } if (q.anti && !q.s.convert) { Z.set(S, 'copy', -1); Z.set(S, 'copy', -1); } if (q.war && !q.s.force) Z.set(S, 'copy', -1);
    if (t % 60 === 0) say('tins ' + q.p.toExponential(1) + ' traders ' + q.q.toExponential(1) + ' found ' + q.found.toExponential(1) + ' lit ' + q.lit.toExponential(1) + ' conv ' + q.conv.toExponential(1) + ' pts ' + q.pts + ' F ' + S.F.toFixed(0)); }
  if (S.act !== act) { act = S.act; say('=== act ' + act); }
  if (S.act !== 4 && t % 120 === 0) say('   . ' + (S.act === 1 ? '$' + S.m.toFixed(0) + ' +' + S.inc.toFixed(2) + '/s lines ' + S.lines + ' ' + JSON.stringify(S.one) : 'P ' + S.P.toExponential(1) + ' E ' + S.E.toExponential(1) + ' F ' + S.F.toFixed(0) + ' +' + Z.found(S).toFixed(2) + ' u ' + S.u.toExponential(1) + ' ' + JSON.stringify(S.two)));
}
say('END ' + S.end + ' J=' + S.J.toExponential(3) + ' documents ' + S.docs.length);
