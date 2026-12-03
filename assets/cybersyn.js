/* Cybersyn app: start or open a planning network, report as a node, run the operations room.
   Talks to /api/cyb/ (worker/cybersyn.js). Keys travel in the address fragment, which browsers never send to the server,
   and are kept in this browser so the address bar can be cleared. The demo runs entirely here, with the same rules. */
import { alerts, balance, allocate, daysLeft, nextAlertState, km, KINDS, LIMITS, cleanText, cleanNum, cleanCoord } from './cybersyn-core.js';

const $ = (id) => document.getElementById(id);
const root = $('cy-app');
const LP = window.TIALP;
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fmt = (v) => { v = Number(v) || 0; return v >= 1e6 ? (v / 1e6).toFixed(1) + 'm' : v >= 1e4 ? Math.round(v / 1e3) + 'k' : v >= 100 ? Math.round(v).toLocaleString() : (Math.round(v * 10) / 10).toLocaleString(); };
const days = (d) => (!isFinite(d) ? '—' : d < 1 ? 'under a day' : Math.round(d) + (Math.round(d) === 1 ? ' day' : ' days'));
const ago = (t, now) => { const m = Math.max(0, (now - t) / 60000); return m < 1 ? 'just now' : m < 60 ? Math.round(m) + ' min ago' : m < 2880 ? Math.round(m / 60) + ' h ago' : Math.round(m / 1440) + ' days ago'; };
const store = { get(k, d) { try { return JSON.parse(localStorage.getItem(k)) || d; } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };

/* ------------------------------------------------------------ the two back ends: the server, and a demo in this browser */
function remote(net, key) {
  async function call(path, body) {
    const r = await fetch('/api/cyb/' + net + '/' + path, { method: body ? 'POST' : 'GET', headers: { 'x-key': key, ...(body ? { 'content-type': 'application/json' } : {}) }, body: body ? JSON.stringify(body) : undefined, cache: 'no-store' });
    const j = await r.json().catch(() => ({ error: 'network' }));
    if (!r.ok) throw Object.assign(new Error(j.error || 'error'), { code: j.error, status: r.status });
    return j;
  }
  return { demo: false, net, key, call, state: (since) => call('state' + (since ? '?since=' + since : '')) };
}

function demo() {
  const now = Date.now(), H = 3600e3, D = 24 * H;
  const nodes = [['Northside Kitchen', 'Kitchen', 51.553, -0.104], ['Lea Valley Farm Co-op', 'Farm', 51.69, -0.03], ['Bethnal Green Depot', 'Depot', 51.527, -0.055], ['Mile End Tenants\' Pantry', 'Household group', 51.523, -0.034], ['Poplar Community Kitchen', 'Kitchen', 51.509, -0.017], ['Riverside Bakery Co-op', 'Co-op', 51.502, -0.068]]
    .map((n, i) => ({ id: 'node' + i, name: n[0], kind: n[1], lat: n[2], lon: n[3], created: now - (30 - i) * D }));
  const goods = [['Rice', 'kg'], ['Flour', 'kg'], ['Vegetables', 'kg'], ['Cooking oil', 'litres'], ['Nappies', 'packs'], ['Hot meals', 'meals']].map((g, i) => ({ id: 'good' + i, name: g[0], unit: g[1] }));
  // stock, made per week, needed per week, hours since the shortage began
  const fig = {
    node0: [[30, 0, 60, 30], [40, 0, 25], [120, 0, 150, 6], [20, 0, 8], [0, 0, 0], [0, 900, 900]],
    node1: [[600, 120, 10], [0, 0, 0], [900, 700, 40], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
    node2: [[350, 0, 20], [500, 0, 10], [80, 0, 20], [90, 0, 5], [12, 0, 30, 50], [0, 0, 0]],
    node3: [[25, 0, 30], [10, 0, 12, 2], [30, 0, 45, 30], [6, 0, 4], [3, 0, 20, 4], [0, 0, 0]],
    node4: [[60, 0, 70], [30, 0, 30], [100, 0, 160, 10], [15, 0, 10], [0, 0, 0], [0, 1200, 1200]],
    node5: [[0, 0, 0], [300, 0, 220], [0, 0, 0], [12, 0, 6], [0, 0, 0], [0, 0, 0]],
  };
  const reports = [];
  for (const [nid, rows] of Object.entries(fig)) rows.forEach((r, gi) => {
    if (!r[0] && !r[1] && !r[2]) return;
    const s = nextAlertState(null, r[0], r[1], r[2], now - (r[3] || 0) * H, 10);
    reports.push({ node: nid, good: 'good' + gi, stock: r[0], made: r[1], need: r[2], updated: now - (gi + 1) * H, ...s });
  });
  const S = { network: { name: 'Demo: East End food network', horizon: 10, escalate: 24, version: 1, created: now - 30 * D }, role: 'admin', me: null, nodes, goods, reports, pledges: [], history: [], kinds: KINDS, now };
  // a fortnight of history so the charts have something to show
  for (const g of goods) for (let d = 14; d >= 0; d--) {
    let st = 0, mk = 0, nd = 0; for (const r of reports) if (r.good === g.id) { st += Math.max(0, r.stock + (r.need - r.made) / 7 * d); mk += r.made; nd += r.need; }
    S.history.push({ good: g.id, day: new Date(now - d * D).toISOString().slice(0, 10), stock: st, made: mk, need: nd });
  }
  let clock = 0, seq = 0;
  const T = () => Date.now() + clock;
  const bump = () => (S.network.version += 1);
  const rep = (node, good) => S.reports.find((r) => r.node === node && r.good === good);
  function put(node, good, stock, made, need) {
    let r = rep(node, good); const s = nextAlertState(r, stock, made, need, T(), S.network.horizon);
    if (!r) { r = { node, good }; S.reports.push(r); }
    Object.assign(r, { stock, made, need, updated: T() }, s);
  }
  async function call(path, b) {
    const p = path.split('/'), now2 = T();
    if (p[0] === 'report') { for (const r of b.rows || []) put(b.node || S.me, r.good, cleanNum(r.stock), cleanNum(r.made), cleanNum(r.need)); return { ok: true, version: bump() }; }
    if (p[0] === 'ack') { const r = rep(b.node || S.me, b.good); if (r && r.short_since) { r.acked_at = now2; r.note = cleanText(b.note, LIMITS.note); } return { ok: true, version: bump() }; }
    if (p[0] === 'pledge' && !p[1]) { const id = 'p' + (++seq); S.pledges.unshift({ id, from: b.from, to: b.to, good: b.good, qty: cleanNum(b.qty), status: 'pledged', created: now2, updated: now2 }); return { id, version: bump() }; }
    if (p[0] === 'pledge') {
      const pl = S.pledges.find((x) => x.id === p[1]); const move = (n, dlt) => { const r = rep(n, pl.good); if (r) put(n, pl.good, Math.max(0, r.stock + dlt), r.made, r.need); };
      if (b.status === 'sent') move(pl.from, -pl.qty); if (b.status === 'received') move(pl.to, pl.qty); if (b.status === 'cancelled' && pl.status === 'sent') move(pl.from, pl.qty);
      pl.status = b.status; pl.updated = now2; return { ok: true, version: bump() };
    }
    if (p[0] === 'node' && !p[1]) { const id = 'node' + (S.nodes.length + seq++); S.nodes.push({ id, name: cleanText(b.name, LIMITS.name), kind: b.kind, lat: cleanCoord(b.lat, 90), lon: cleanCoord(b.lon, 180), created: now2 }); return { id, key: 'demo-key-' + id, version: bump() }; }
    if (p[0] === 'node' && p[2] === 'delete') { S.nodes = S.nodes.filter((n) => n.id !== p[1]); S.reports = S.reports.filter((r) => r.node !== p[1]); return { ok: true, version: bump() }; }
    if (p[0] === 'node' && p[2] === 'key') return { id: p[1], key: 'demo-key-' + p[1], version: bump() };
    if (p[0] === 'good' && !p[1]) { const id = 'good' + (S.goods.length + seq++); S.goods.push({ id, name: cleanText(b.name, LIMITS.name), unit: cleanText(b.unit, LIMITS.unit) }); return { id, version: bump() }; }
    if (p[0] === 'good' && p[2] === 'delete') { S.goods = S.goods.filter((g) => g.id !== p[1]); S.reports = S.reports.filter((r) => r.good !== p[1]); return { ok: true, version: bump() }; }
    if (p[0] === 'settings') { if (b.horizon) S.network.horizon = cleanNum(b.horizon, 90); if (b.escalate) S.network.escalate = cleanNum(b.escalate, 720); if (b.name) S.network.name = cleanText(b.name, LIMITS.name); for (const r of S.reports) put(r.node, r.good, r.stock, r.made, r.need); return { ok: true, version: bump(), viewKey: b.newViewKey ? 'demo-view-key' : undefined }; }
    return { ok: true };
  }
  // a day passes: every stock moves by a day of making and using
  function tick() {
    clock += D;
    for (const r of S.reports) put(r.node, r.good, Math.max(0, r.stock + (r.made - r.need) / 7), r.made, r.need);
    for (const g of S.goods) { let st = 0, mk = 0, nd = 0; for (const r of S.reports) if (r.good === g.id) { st += r.stock; mk += r.made; nd += r.need; } S.history.push({ good: g.id, day: new Date(T()).toISOString().slice(0, 10), stock: st, made: mk, need: nd }); }
    bump();
  }
  return { demo: true, net: 'demo', call, tick, state: async () => JSON.parse(JSON.stringify(Object.assign(S, { now: T() }))), asNode: (id) => { S.me = id; S.role = id ? 'node' : 'admin'; } };
}

/* ------------------------------------------------------------ app state */
let api = null, S = null, tab = 'ops', poll = 0, flash = '', nextTab = null;
function link(net, key) { return location.origin + '/experiments/cybersyn/#n=' + net + '&k=' + encodeURIComponent(key); }
function saved() { return store.get('cyb-nets', []); }
function remember(net, key, name, role) { const L = saved().filter((x) => !(x.n === net && x.role === role)); L.unshift({ n: net, k: key, name, role, t: Date.now() }); store.set('cyb-nets', L.slice(0, 20)); }

async function boot() {
  clearInterval(poll); api = null; S = null;
  const h = new URLSearchParams(location.hash.slice(1));
  if (h.get('demo') != null) { api = demo(); tab = 'ops'; await refresh(); return; }
  const net = h.get('n');
  if (!net) return landing();
  let key = h.get('k'); const known = saved().find((x) => x.n === net);
  if (!key && known) key = known.k;
  if (!key) return landing('That link is missing its key. Ask whoever runs the network for your link.');
  api = remote(net, key);
  try { await refresh(true); } catch (e) { return landing(e.status === 401 ? 'That key no longer works: it may have been replaced. Ask for a new link.' : e.status === 404 ? 'No network at that address.' : 'Could not reach the network. Check your connection and try again.'); }
  remember(net, key, S.network.name, S.role);
  if (h.get('k')) history.replaceState(null, '', '#n=' + net);   // keep the key out of the address bar and screenshots
  tab = nextTab || (S.role === 'node' ? 'mine' : 'ops'); nextTab = null;
  draw();
  poll = setInterval(() => { if (!document.hidden) refresh().catch(() => {}); }, 8000);
}
async function refresh(first) {
  const j = await api.state(S && !first ? S.network.version : 0);
  if (j.same) { S.now = j.now; return; }
  S = j; draw();
}
async function act(path, body, msg) {
  try { const r = await api.call(path, body); flash = msg || ''; await refresh(true); return r; }
  catch (e) { flash = 'That did not work: ' + (e.code || e.message); draw(); return null; }
}

/* ------------------------------------------------------------ landing */
function landing(problem) {
  const L = saved();
  root.innerHTML = (problem ? '<p class="cy-err">' + esc(problem) + '</p>' : '') +
    '<div class="cy-two"><section class="cy-card"><h2>Try the demo</h2><p>A food network in East London: six groups, six goods, a fortnight of figures. Nothing is saved and nothing leaves your browser. Make a day pass and watch the signals change.</p><a class="dk-btn" href="#demo">Open the demo</a></section>' +
    '<section class="cy-card"><h2>Start a network</h2><form id="cy-new"><label for="cy-nn">Name</label><input id="cy-nn" maxlength="80" required placeholder="Riverside food network">' +
    '<label for="cy-ng">Goods to track <small>one per line: name, unit</small></label><textarea id="cy-ng" rows="4">Rice, kg\nVegetables, kg\nHot meals, meals</textarea>' +
    '<button class="dk-btn" type="submit">Start it</button><p class="cy-n">You will get an admin link. Keep it safe: it is the only way back in, and anyone with it can run the network.</p></form></section></div>' +
    (L.length ? '<section class="cy-card"><h2>Networks in this browser</h2><ul class="cy-list">' + L.map((x) => '<li><a href="#n=' + esc(x.n) + '">' + esc(x.name) + '</a> <small>' + esc(x.role === 'node' ? 'as a node' : x.role) + '</small> <button type="button" class="cy-x" data-forget="' + esc(x.n) + '|' + esc(x.role) + '">Forget</button></li>').join('') + '</ul></section>' : '');
  const f = $('cy-new');
  f.addEventListener('submit', async (e) => {
    e.preventDefault(); const b = f.querySelector('button'); b.disabled = true;
    const goods = $('cy-ng').value.split('\n').map((l) => l.split(',')).filter((p) => p[0].trim()).slice(0, 20).map((p) => ({ name: p[0].trim(), unit: (p[1] || '').trim() }));
    try {
      const r = await fetch('/api/cyb/new', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ name: $('cy-nn').value, goods }) });
      const j = await r.json(); if (!r.ok) throw new Error(j.error === 'too_many' ? 'five networks a day is the limit from one connection; try again tomorrow' : j.error);
      remember(j.network, j.adminKey, j.name, 'admin'); store.set('cyb-view-' + j.network, j.viewKey);
      flash = 'Network started. Save your admin link now (Set up, below): it is the only way back in.';
      nextTab = 'setup'; location.hash = 'n=' + j.network + '&k=' + encodeURIComponent(j.adminKey);
    } catch (err) { b.disabled = false; alertBox('Could not start the network: ' + err.message); }
  });
  root.querySelectorAll('[data-forget]').forEach((b) => b.addEventListener('click', () => { const [n, r] = b.getAttribute('data-forget').split('|'); store.set('cyb-nets', saved().filter((x) => !(x.n === n && x.role === r))); landing(); }));
}
function alertBox(t) { const p = document.createElement('p'); p.className = 'cy-err'; p.textContent = t; root.prepend(p); }

/* ------------------------------------------------------------ the app */
function draw() {
  if (!S) return;
  const nodes = new Map(S.nodes.map((n) => [n.id, n])), goods = new Map(S.goods.map((g) => [g.id, g]));
  const tabs = [['ops', 'Operations room']].concat(S.role === 'node' || api.demo ? [['mine', 'Our node']] : []).concat(S.role === 'admin' ? [['setup', 'Set up']] : []);
  if (!tabs.some((t) => t[0] === tab)) tab = tabs[0][0];
  root.innerHTML = '<header class="cy-head"><div><p class="cy-k">' + (api.demo ? 'Demo · nothing is saved' : esc(S.role === 'node' ? 'You are: ' + (nodes.get(S.me) || {}).name : S.role === 'admin' ? 'Admin' : 'Viewer')) + '</p><h2>' + esc(S.network.name) + '</h2></div>' +
    '<div class="cy-live"><i></i> ' + (api.demo ? 'Demo clock: ' + new Date(S.now).toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' }) + ' <button type="button" class="dk-btn alt" id="cy-tick">A day passes →</button>' : 'Live · updated ' + ago(S.now, Date.now())) + '</div></header>' +
    (flash ? '<p class="cy-flash" role="status">' + esc(flash) + '</p>' : '') +
    '<nav class="cy-tabs" role="tablist">' + tabs.map((t) => '<button type="button" role="tab" aria-selected="' + (t[0] === tab) + '" data-tab="' + t[0] + '">' + t[1] + '</button>').join('') + (api.demo ? '<label class="cy-as">Act as <select id="cy-as"><option value="">Admin</option>' + S.nodes.map((n) => '<option value="' + n.id + '"' + (S.me === n.id ? ' selected' : '') + '>' + esc(n.name) + '</option>').join('') + '</select></label>' : '') + '</nav>' +
    '<div id="cy-body"></div>';
  flash = '';
  root.querySelectorAll('[data-tab]').forEach((b) => b.addEventListener('click', () => { tab = b.getAttribute('data-tab'); draw(); refresh().catch(() => {}); }));
  if ($('cy-tick')) $('cy-tick').addEventListener('click', () => { api.tick(); refresh(true); });
  if ($('cy-as')) $('cy-as').addEventListener('change', (e) => { api.asNode(e.target.value || null); tab = e.target.value ? 'mine' : 'ops'; refresh(true); });
  const body = $('cy-body');
  if (tab === 'ops') ops(body, nodes, goods); else if (tab === 'mine') mine(body, nodes, goods); else setup(body, nodes, goods);
}

function ops(body, nodes, goods) {
  const A = alerts(S, S.now), bal = balance(S), plan = allocate(S, LP), mine = S.me;
  const canPledge = (from) => S.role === 'admin' || from === mine;
  const worst = new Map(); for (const a of A) worst.set(a.node, Math.max(worst.get(a.node) || 0, a.level));
  const hist = new Map(); for (const h of S.history) { if (!hist.has(h.good)) hist.set(h.good, []); hist.get(h.good).push(h.stock); }
  const open = S.pledges.filter((p) => p.status === 'pledged' || p.status === 'sent');
  body.innerHTML =
    '<div class="cy-ops">' +
    '<section class="cy-panel cy-alg"><h3>Signals <small>' + A.length + '</small></h3>' + (A.length ? '<ul>' + A.map((a) => '<li class="lv' + a.level + '"><b>' + esc((goods.get(a.good) || {}).name) + '</b> at ' + esc((nodes.get(a.node) || {}).name) + '<span>' + (a.level === 2 ? 'ESCALATED · ' : '') + 'runs out in ' + days(a.days) + ' · since ' + ago(a.since, S.now) + '</span>' + (a.note ? '<em>“' + esc(a.note) + '”</em>' : '') + ((S.role === 'admin' || a.node === mine) && !a.acked_at ? '<button type="button" class="cy-ack" data-ack="' + a.node + '|' + a.good + '">Acknowledge</button>' : a.acked_at ? '<small class="ok">Acknowledged ' + ago(a.acked_at, S.now) + '</small>' : '') + '</li>').join('') + '</ul>' : '<p class="cy-n">All clear. No group runs out of anything within ' + S.network.horizon + ' days.</p>') +
    '<p class="cy-n">Amber: a group will run short within ' + S.network.horizon + ' days. Red: nobody has acknowledged it in ' + S.network.escalate + ' hours, or it runs out within two days, so the whole network must act.</p></section>' +
    '<section class="cy-panel cy-nodes"><h3>Groups <small>' + S.nodes.length + '</small></h3><div class="cy-grid">' + S.nodes.map((n) => {
      const rs = S.reports.filter((r) => r.node === n.id), lv = worst.get(n.id) || 0, last = rs.reduce((a, r) => Math.max(a, r.updated || 0), 0);
      return '<article class="cy-node lv' + lv + (n.id === mine ? ' me' : '') + '"><h4>' + esc(n.name) + '</h4><p>' + esc(n.kind) + (last ? ' · reported ' + ago(last, S.now) : ' · no report yet') + '</p><ul>' + rs.slice(0, 8).map((r) => { const d = daysLeft(r); return '<li><span>' + esc((goods.get(r.good) || {}).name) + '</span><b class="' + (d < 2 ? 'r' : d < S.network.horizon ? 'a' : '') + '">' + (isFinite(d) ? days(d) : 'steady') + '</b></li>'; }).join('') + '</ul></article>';
    }).join('') + (S.nodes.length ? '' : '<p class="cy-n">No groups yet. The admin adds them under Set up.</p>') + '</div></section>' +
    '<section class="cy-panel cy-bal"><h3>The network, good by good</h3><table><thead><tr><th>Good</th><th>In stock</th><th>Made a week</th><th>Used a week</th><th>Lasts</th><th></th></tr></thead><tbody>' + bal.map((b) => { const g = goods.get(b.good); return '<tr><td>' + esc(g.name) + ' <small>' + esc(g.unit) + '</small></td><td>' + fmt(b.stock) + '</td><td>' + fmt(b.made) + '</td><td>' + fmt(b.need) + '</td><td class="' + (b.weeks < 1 ? 'r' : b.weeks * 7 < S.network.horizon ? 'a' : '') + '">' + (isFinite(b.weeks) ? days(b.weeks * 7) : 'growing') + '</td><td>' + spark(hist.get(b.good)) + '</td></tr>'; }).join('') + '</tbody></table>' +
    (plan.gaps.length ? '<div class="cy-gaps"><h4>Short across the whole network</h4><ul>' + plan.gaps.map((g) => '<li><b>' + fmt(g.short) + ' ' + esc(goods.get(g.good).unit) + ' of ' + esc(goods.get(g.good).name) + '</b> more is needed in the next ' + S.network.horizon + ' days than any group can spare. Make more, or find it outside the network.</li>').join('') + '</ul></div>' : '') + '</section>' +
    '<section class="cy-panel cy-moves"><h3>Suggested transfers</h3>' + (plan.moves.length ? '<ul>' + plan.moves.map((m) => { const g = goods.get(m.good); return '<li><b>' + fmt(m.qty) + ' ' + esc(g.unit) + ' ' + esc(g.name) + '</b><span>' + esc(nodes.get(m.from).name) + ' → ' + esc(nodes.get(m.to).name) + (isFinite(m.km) ? ' · ' + (m.km < 10 ? m.km.toFixed(1) : Math.round(m.km)) + ' km' : '') + '</span>' + (canPledge(m.from) ? '<button type="button" class="dk-btn alt" data-pledge="' + m.from + '|' + m.to + '|' + m.good + '|' + Math.ceil(m.qty) + '">We\'ll send it</button>' : '') + '</li>'; }).join('') + '</ul>' : '<p class="cy-n">Nothing needs moving: every group has enough, or nobody has any to spare.</p>') +
    '<p class="cy-n">Worked out in your browser as a linear programme for each good: move as much as possible from groups with more than they need to groups that will run short, keeping a week\'s margin and preferring short trips. Goods already promised count as on their way.</p>' +
    '<h3>On the way</h3>' + (open.length ? '<ul>' + open.map((p) => pledgeRow(p, nodes, goods)).join('') + '</ul>' : '<p class="cy-n">Nothing promised yet.</p>') + '</section></div>';
  wire(body);
}
function spark(v) {
  if (!v || v.length < 2) return '';
  const mx = Math.max(...v, 1), w = 90, h = 22, pts = v.map((x, i) => (i / (v.length - 1) * w).toFixed(1) + ',' + (h - x / mx * (h - 2) - 1).toFixed(1)).join(' ');
  return '<svg class="cy-sp" width="' + w + '" height="' + h + '" viewBox="0 0 ' + w + ' ' + h + '" aria-hidden="true"><polyline points="' + pts + '" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>';
}
function pledgeRow(p, nodes, goods) {
  const g = goods.get(p.good) || { name: '?', unit: '' }, from = nodes.get(p.from), to = nodes.get(p.to), me = S.me, admin = S.role === 'admin';
  const btn = (st, label) => '<button type="button" class="cy-x" data-pst="' + p.id + '|' + st + '">' + label + '</button>';
  let b = '';
  if (p.status === 'pledged' && (admin || me === p.from)) b += btn('sent', 'Mark sent');
  if (p.status === 'sent' && (admin || me === p.to)) b += btn('received', 'Mark received');
  if ((p.status === 'pledged' || p.status === 'sent') && (admin || me === p.from || me === p.to)) b += btn('cancelled', 'Cancel');
  return '<li class="st-' + p.status + '"><b>' + fmt(p.qty) + ' ' + esc(g.unit) + ' ' + esc(g.name) + '</b><span>' + esc(from ? from.name : '?') + ' → ' + esc(to ? to.name : '?') + ' · ' + p.status + ' ' + ago(p.updated, S.now) + '</span>' + b + '</li>';
}
function wire(body) {
  body.querySelectorAll('[data-ack]').forEach((b) => b.addEventListener('click', () => { const [node, good] = b.getAttribute('data-ack').split('|'); const note = prompt('What is being done about it? (optional)') || ''; act('ack', { node, good, note }, 'Acknowledged.'); }));
  body.querySelectorAll('[data-pledge]').forEach((b) => b.addEventListener('click', () => { const [from, to, good, qty] = b.getAttribute('data-pledge').split('|'); act('pledge', { from, to, good, qty: +qty }, 'Promised. Mark it sent when it leaves.'); }));
  body.querySelectorAll('[data-pst]').forEach((b) => b.addEventListener('click', () => { const [id, status] = b.getAttribute('data-pst').split('|'); act('pledge/' + id, { status }, status === 'received' ? 'Received: added to your stock.' : status === 'sent' ? 'Sent: taken out of your stock.' : 'Cancelled.'); }));
}

function mine(body, nodes, goods) {
  const me = S.me;
  if (!me) { body.innerHTML = '<p class="cy-n">Choose a group under "Act as" to report as it.</p>'; return; }
  const rs = new Map(S.reports.filter((r) => r.node === me).map((r) => [r.good, r]));
  const A = alerts(S, S.now).filter((a) => a.node === me);
  const mp = S.pledges.filter((p) => (p.from === me || p.to === me) && (p.status === 'pledged' || p.status === 'sent'));
  body.innerHTML = '<section class="cy-panel"><h3>' + esc(nodes.get(me).name) + ': this week\'s figures</h3><form id="cy-rep"><div class="cy-tw"><table class="cy-rep"><thead><tr><th>Good</th><th>In stock now</th><th>We make a week</th><th>We use or give out a week</th><th>Lasts</th></tr></thead><tbody>' +
    S.goods.map((g) => { const r = rs.get(g.id) || {}; return '<tr data-g="' + g.id + '"><td>' + esc(g.name) + ' <small>' + esc(g.unit) + '</small></td>' + ['stock', 'made', 'need'].map((k) => '<td><input type="number" min="0" step="any" inputmode="decimal" name="' + k + '" value="' + (r[k] != null ? +r[k] : '') + '" aria-label="' + esc(g.name) + ' ' + k + '"></td>').join('') + '<td class="d">' + (r.node ? days(daysLeft(r)) : '—') + '</td></tr>'; }).join('') +
    '</tbody></table></div><button class="dk-btn" type="submit">Save our figures</button> <span class="cy-n">Leave a row empty if you don\'t handle that good.</span></form></section>' +
    '<section class="cy-panel"><h3>Our signals</h3>' + (A.length ? '<ul class="cy-mine">' + A.map((a) => '<li class="lv' + a.level + '"><b>' + esc(goods.get(a.good).name) + '</b> runs out in ' + days(a.days) + (a.acked_at ? ' <small class="ok">acknowledged</small>' : ' <button type="button" class="cy-ack" data-ack="' + a.node + '|' + a.good + '">Acknowledge</button>') + '</li>').join('') + '</ul>' : '<p class="cy-n">None. Nothing runs out within ' + S.network.horizon + ' days.</p>') + '</section>' +
    '<section class="cy-panel"><h3>Coming and going</h3>' + (mp.length ? '<ul class="cy-mine">' + mp.map((p) => pledgeRow(p, nodes, goods)).join('') + '</ul>' : '<p class="cy-n">Nothing promised to or from you. Suggested transfers are in the operations room.</p>') + '</section>';
  $('cy-rep').addEventListener('input', (e) => { const tr = e.target.closest('tr'); if (!tr) return; const v = (k) => tr.querySelector('[name=' + k + ']').value; tr.querySelector('.d').textContent = v('stock') === '' ? '—' : days(daysLeft({ stock: v('stock'), made: v('made'), need: v('need') })); });
  $('cy-rep').addEventListener('submit', (e) => {
    e.preventDefault();
    const rows = [...body.querySelectorAll('tr[data-g]')].map((tr) => { const v = (k) => tr.querySelector('[name=' + k + ']').value; return v('stock') === '' && v('made') === '' && v('need') === '' ? null : { good: tr.getAttribute('data-g'), stock: +v('stock') || 0, made: +v('made') || 0, need: +v('need') || 0 }; }).filter(Boolean);
    act('report', { node: me, rows }, 'Saved. The operations room has your figures.');
  });
  wire(body);
}

function setup(body, nodes, goods) {
  const vk = store.get('cyb-view-' + api.net, null), ak = api.key;
  body.innerHTML = '<div class="cy-two">' +
    '<section class="cy-panel"><h3>Your admin link</h3><p class="cy-n">Anyone with this link can run the network. Keep it somewhere safe, like a password manager.</p>' + (api.demo ? '<p class="cy-n">(The demo has no links.)</p>' : copyBox(link(api.net, ak), 'admin')) +
    '<h3>Link for a screen</h3><p class="cy-n">Read-only: for the operations room on a wall, or for members who just want to see.</p>' + (vk && !api.demo ? copyBox(link(api.net, vk), 'view') : '') + '<button type="button" class="dk-btn alt" id="cy-nvk">' + (vk ? 'Make a new viewer link (the old one stops working)' : 'Make a viewer link') + '</button>' +
    '<h3>Settings</h3><form id="cy-set" class="cy-f"><label>Name <input name="name" maxlength="80" value="' + esc(S.network.name) + '"></label><label>Warn when anything runs out within <input name="horizon" type="number" min="1" max="90" value="' + S.network.horizon + '"> days</label><label>Escalate to everyone if nobody acknowledges within <input name="escalate" type="number" min="1" max="720" value="' + S.network.escalate + '"> hours</label><button class="dk-btn alt" type="submit">Save settings</button></form></section>' +
    '<section class="cy-panel"><h3>Groups</h3><form id="cy-addn" class="cy-f"><label>Name <input name="name" maxlength="80" required placeholder="Northside Kitchen"></label><label>Kind <select name="kind">' + KINDS.map((k) => '<option>' + k + '</option>').join('') + '</select></label>' +
    '<label>Where <small>optional, for shorter trips: latitude, longitude</small><span class="cy-ll"><input name="lat" inputmode="decimal" placeholder="51.55"><input name="lon" inputmode="decimal" placeholder="-0.10"></span></label><button class="dk-btn" type="submit">Add the group</button></form><div id="cy-newkey"></div>' +
    '<ul class="cy-list">' + S.nodes.map((n) => '<li><b>' + esc(n.name) + '</b> <small>' + esc(n.kind) + '</small> <button type="button" class="cy-x" data-nk="' + n.id + '">New link</button><button type="button" class="cy-x" data-nd="' + n.id + '">Remove</button></li>').join('') + '</ul>' +
    '<h3>Goods</h3><form id="cy-addg" class="cy-f cy-row"><input name="name" maxlength="80" required placeholder="Flour" aria-label="Good"><input name="unit" maxlength="20" placeholder="kg" aria-label="Unit"><button class="dk-btn alt" type="submit">Add</button></form>' +
    '<ul class="cy-list">' + S.goods.map((g) => '<li><b>' + esc(g.name) + '</b> <small>' + esc(g.unit) + '</small> <button type="button" class="cy-x" data-gd="' + g.id + '">Remove</button></li>').join('') + '</ul></section></div>';
  const show = (n, key) => { $('cy-newkey').innerHTML = '<div class="cy-key"><b>Link for ' + esc(n) + '</b><p class="cy-n">Send this to them privately. It is shown once: if it is lost, make a new one.</p>' + (api.demo ? '<p class="cy-n">(The demo has no links: use "Act as" above.)</p>' : copyBox(link(api.net, key), 'node')) + '</div>'; };
  $('cy-addn').addEventListener('submit', async (e) => { e.preventDefault(); const f = new FormData(e.target), n = f.get('name'); const r = await act('node', { name: n, kind: f.get('kind'), lat: f.get('lat'), lon: f.get('lon') }, 'Group added.'); if (r && r.key) { tab = 'setup'; draw(); show(n, r.key); } });
  body.querySelectorAll('[data-nk]').forEach((b) => b.addEventListener('click', async () => { if (!confirm('Make a new link for this group? Their old link will stop working.')) return; const id = b.getAttribute('data-nk'), r = await act('node/' + id + '/key', {}, 'New link made.'); if (r && r.key) show(nodes.get(id).name, r.key); }));
  body.querySelectorAll('[data-nd]').forEach((b) => b.addEventListener('click', () => { if (confirm('Remove this group and all its figures? This cannot be undone.')) act('node/' + b.getAttribute('data-nd') + '/delete', {}, 'Group removed.'); }));
  body.querySelectorAll('[data-gd]').forEach((b) => b.addEventListener('click', () => { if (confirm('Remove this good and every group\'s figures for it? This cannot be undone.')) act('good/' + b.getAttribute('data-gd') + '/delete', {}, 'Good removed.'); }));
  $('cy-addg').addEventListener('submit', (e) => { e.preventDefault(); const f = new FormData(e.target); act('good', { name: f.get('name'), unit: f.get('unit') }, 'Good added.'); });
  $('cy-set').addEventListener('submit', (e) => { e.preventDefault(); const f = new FormData(e.target); act('settings', { name: f.get('name'), horizon: +f.get('horizon'), escalate: +f.get('escalate') }, 'Settings saved.'); });
  $('cy-nvk').addEventListener('click', async () => { const r = await act('settings', { newViewKey: true }, 'New viewer link made.'); if (r && r.viewKey && !api.demo) { store.set('cyb-view-' + api.net, r.viewKey); draw(); } });
  body.querySelectorAll('.cy-copy').forEach((b) => b.addEventListener('click', () => { const i = b.previousElementSibling; i.select(); (navigator.clipboard ? navigator.clipboard.writeText(i.value) : Promise.reject()).then(() => { b.textContent = 'Copied'; }, () => { document.execCommand('copy'); b.textContent = 'Copied'; }); }));
}
function copyBox(v, kind) { return '<div class="cy-cp"><input readonly value="' + esc(v) + '" aria-label="' + kind + ' link"><button type="button" class="dk-btn alt cy-copy">Copy</button></div>'; }

addEventListener('hashchange', boot);
document.addEventListener('visibilitychange', () => { if (!document.hidden && api && !api.demo) refresh().catch(() => {}); });
boot();
