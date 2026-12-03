/* Cybersyn: the arithmetic shared by the server (worker/cybersyn.js) and the browser (assets/cybersyn.js).
   Pure functions on plain data, so the same rules decide alerts on the server, in the demo, and in the tests. */

export const LIMITS = { nodes: 200, goods: 200, name: 80, unit: 20, note: 280, pledges: 2000, qty: 1e9 };
export const KINDS = ['Co-op', 'Kitchen', 'Farm', 'Depot', 'Workshop', 'Clinic', 'Union branch', 'Household group', 'Other'];

/* Days until a node runs out of a good, at its current rates. Infinity if it is not running down. */
export function daysLeft(r) {
  const burn = (num(r.need) - num(r.made)) / 7;
  if (burn <= 0) return Infinity;
  return Math.max(0, num(r.stock) / burn);
}

/* The algedonic signal for one report: 0 none, 1 local (the node should act), 2 escalated (the network must act).
   It escalates when it has gone unacknowledged for `escalate` hours, or at once when the good will run out within 2 days. */
export function level(r, now, net) {
  const d = daysLeft(r);
  if (!(d < net.horizon)) return 0;
  if (d < 2) return 2;
  if (r.acked_at) return 1;
  const since = r.short_since || now;
  return now - since >= net.escalate * 3600e3 ? 2 : 1;
}

/* How a report's alert state changes when new figures come in: a shortage keeps its start time and acknowledgement;
   recovering clears both. Used by the server and by the demo. */
export function nextAlertState(old, stock, made, need, now, horizon) {
  const short = daysLeft({ stock, made, need }) < horizon;
  return short ? { short_since: (old && old.short_since) || now, acked_at: old ? old.acked_at || null : null, note: old ? old.note || null : null }
    : { short_since: null, acked_at: null, note: null };
}

export function alerts(state, now) {
  const out = [];
  const nodes = new Map(state.nodes.map((n) => [n.id, n])), goods = new Map(state.goods.map((g) => [g.id, g]));
  for (const r of state.reports) {
    const lv = level(r, now, state.network);
    if (!lv || !nodes.has(r.node) || !goods.has(r.good)) continue;
    out.push({ node: r.node, good: r.good, level: lv, days: daysLeft(r), since: r.short_since || now, acked_at: r.acked_at || null, note: r.note || '' });
  }
  return out.sort((a, b) => b.level - a.level || a.days - b.days);
}

/* The network's balance for each good over the horizon. */
export function balance(state) {
  const H = state.network.horizon / 7;
  return state.goods.map((g) => {
    let stock = 0, made = 0, need = 0, nodes = 0;
    for (const r of state.reports) if (r.good === g.id) { stock += num(r.stock); made += num(r.made); need += num(r.need); nodes++; }
    const end = stock + (made - need) * H;
    return { good: g.id, stock, made, need, nodes, end, weeks: need > made ? stock / (need - made) : Infinity };
  });
}

/* Suggested transfers for each good: a transport problem solved as a linear programme.
   Over the horizon each node ends with stock + (made - need) * weeks; it should keep one week of net drawdown in hand.
   Above that is surplus, below it is shortfall. Move as much as possible from surplus to shortfall, preferring short trips. */
export function allocate(state, lp) {
  const H = state.network.horizon / 7, out = [], gaps = [];
  const pos = new Map(state.nodes.map((n) => [n.id, n]));
  const pledged = new Map();
  // goods promised but not yet received count as on their way: in for the receiver; out for the sender until they are sent,
  // because sending already takes them out of the sender's reported stock
  for (const p of state.pledges || []) {
    if (p.status !== 'pledged' && p.status !== 'sent') continue;
    const k = p.to + '|' + p.good; pledged.set(k, (pledged.get(k) || 0) + num(p.qty));
    if (p.status === 'pledged') { const s = 'from|' + p.from + '|' + p.good; pledged.set(s, (pledged.get(s) || 0) + num(p.qty)); }
  }
  for (const g of state.goods) {
    const sup = [], dem = [];
    for (const r of state.reports) {
      if (r.good !== g.id || !pos.has(r.node)) continue;
      // keep a week of net drawdown in hand: nothing extra for goods made as fast as they are used, like hot meals
      const end = num(r.stock) + (num(r.made) - num(r.need)) * H, keep = Math.max(0, num(r.need) - num(r.made));
      const inbound = pledged.get(r.node + '|' + g.id) || 0, outbound = pledged.get('from|' + r.node + '|' + g.id) || 0;
      const v = end + inbound - outbound - keep;
      if (v > 1e-9) sup.push([r.node, v]); else if (v < -1e-9) dem.push([r.node, -v]);
    }
    const shortTotal = dem.reduce((a, d) => a + d[1], 0);
    if (!dem.length) continue;
    if (!sup.length) { gaps.push({ good: g.id, short: shortTotal }); continue; }
    const S = sup.length, D = dem.length, dist = [];
    let maxD = 0;
    for (let i = 0; i < S; i++) for (let j = 0; j < D; j++) { const d = km(pos.get(sup[i][0]), pos.get(dem[j][0])); dist.push(d); if (isFinite(d)) maxD = Math.max(maxD, d); }
    // objective: every unit delivered is worth 1, less a little for distance, so the plan moves the most and then the nearest
    const c = dist.map((d) => 1 - (isFinite(d) && maxD > 0 ? 0.5 * d / maxD : 0.25));
    const A = [], b = [];
    for (let i = 0; i < S; i++) { const row = new Array(S * D).fill(0); for (let j = 0; j < D; j++) row[i * D + j] = 1; A.push(row); b.push(sup[i][1]); }
    for (let j = 0; j < D; j++) { const row = new Array(S * D).fill(0); for (let i = 0; i < S; i++) row[i * D + j] = 1; A.push(row); b.push(dem[j][1]); }
    const R = lp.maximize(c, A, b);
    if (R.status !== 'optimal') continue;
    let moved = 0;
    for (let i = 0; i < S; i++) for (let j = 0; j < D; j++) {
      const q = R.x[i * D + j];
      if (q > 1e-6) { out.push({ good: g.id, from: sup[i][0], to: dem[j][0], qty: q, km: dist[i * D + j] }); moved += q; }
    }
    if (shortTotal - moved > 1e-6) gaps.push({ good: g.id, short: shortTotal - moved });
  }
  return { moves: out, gaps };
}

export function km(a, b) {
  if (!a || !b || a.lat == null || b.lat == null || a.lon == null || b.lon == null) return Infinity;
  const R = 6371, t = Math.PI / 180, dLat = (b.lat - a.lat) * t, dLon = (b.lon - a.lon) * t;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * t) * Math.cos(b.lat * t) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(h)));
}

export function num(v) { v = Number(v); return isFinite(v) && v >= 0 ? v : 0; }

/* Clean user input to safe values. */
export function cleanText(s, max) { return String(s == null ? '' : s).replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, max); }
export function cleanNum(v, max) { v = Number(v); return isFinite(v) ? Math.min(max == null ? LIMITS.qty : max, Math.max(0, v)) : 0; }
export function cleanCoord(v, lim) { if (v === '' || v == null) return null; v = Number(v); return isFinite(v) && Math.abs(v) <= lim ? Math.round(v * 1e4) / 1e4 : null; }
