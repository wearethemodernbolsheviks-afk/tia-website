// Cybersyn: a planning network for co-ops, kitchens, depots and mutual-aid groups.
// One Durable Object per network, with its own SQLite database. There are no accounts and no email addresses:
// each network has an admin key, a read-only viewer key, and one key per node. Keys are random, shown once,
// and stored only as SHA-256 hashes. Every write bumps a version number so screens can poll cheaply.

import { LIMITS, KINDS, nextAlertState, cleanText, cleanNum, cleanCoord } from '../assets/cybersyn-core.js';

const NET_RE = /^[A-Za-z0-9]{12}$/;
const ID_RE = /^[A-Za-z0-9]{8}$/;

export function newId(len) {
  const abc = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789', b = crypto.getRandomValues(new Uint8Array(len));
  let s = ''; for (let i = 0; i < len; i++) s += abc[b[i] % abc.length]; return s;
}
function newKey() { const b = crypto.getRandomValues(new Uint8Array(24)); return btoa(String.fromCharCode(...b)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
async function hash(s) { const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('cybersyn|' + s)); return [...new Uint8Array(d)].map((x) => x.toString(16).padStart(2, '0')).join(''); }
function json(o, status) { return new Response(JSON.stringify(o), { status: status || 200, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } }); }
function err(code, status) { return json({ error: code }, status || 400); }

/* Worker side: /api/cyb/new and /api/cyb/<network>/<action> */
export async function cybRoute(request, env, url) {
  if (!env.CYB) return err('unavailable', 503);
  const parts = url.pathname.replace(/^\/api\/cyb\/?/, '').split('/').filter(Boolean);
  if (request.method !== 'GET' && request.method !== 'POST') return err('method', 405);
  if (request.method === 'POST' && (request.headers.get('content-type') || '').indexOf('application/json') !== 0) return err('content_type', 415);
  const len = +request.headers.get('content-length') || 0;
  if (len > 65536) return err('too_large', 413);
  if (parts[0] === 'new' && parts.length === 1) {
    if (request.method !== 'POST') return err('method', 405);
    // at most five new networks per address per day; the address is only ever kept as a salted hash of it and the day
    const day = new Date().toISOString().slice(0, 10);
    const who = await hash((env.STATS_KEY || 'cyb') + '|' + day + '|' + (request.headers.get('cf-connecting-ip') || ''));
    const gate = await env.CYB.get(env.CYB.idFromName('gate:' + day)).fetch('https://cyb/gate', { method: 'POST', headers: { 'content-type': 'application/json', 'x-gate': '1' }, body: JSON.stringify({ h: who }) });
    if (!gate.ok) return gate;
    const net = newId(12), stub = env.CYB.get(env.CYB.idFromName('net:' + net));
    const r = await stub.fetch('https://cyb/init', { method: 'POST', headers: { 'content-type': 'application/json' }, body: await request.text() });
    if (!r.ok) return r;
    const o = await r.json(); o.network = net; return json(o, 201);
  }
  if (!NET_RE.test(parts[0] || '')) return err('not_found', 404);
  const stub = env.CYB.get(env.CYB.idFromName('net:' + parts[0]));
  const inner = new URL('https://cyb/' + parts.slice(1).join('/')); inner.search = url.search;
  return stub.fetch(inner.toString(), { method: request.method, headers: { 'x-key': request.headers.get('x-key') || '', 'content-type': 'application/json' }, body: request.method === 'POST' ? await request.text() : undefined });
}

export class Cybersyn {
  constructor(state) {
    this.sql = state.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
      CREATE TABLE IF NOT EXISTS nodes (id TEXT PRIMARY KEY, name TEXT, kind TEXT, lat REAL, lon REAL, key_h TEXT, created INTEGER);
      CREATE TABLE IF NOT EXISTS goods (id TEXT PRIMARY KEY, name TEXT, unit TEXT, created INTEGER);
      CREATE TABLE IF NOT EXISTS reports (node TEXT, good TEXT, stock REAL, made REAL, need REAL, updated INTEGER, short_since INTEGER, acked_at INTEGER, note TEXT, PRIMARY KEY (node, good));
      CREATE TABLE IF NOT EXISTS history (node TEXT, good TEXT, day TEXT, stock REAL, made REAL, need REAL, PRIMARY KEY (node, good, day));
      CREATE TABLE IF NOT EXISTS pledges (id TEXT PRIMARY KEY, frm TEXT, dst TEXT, good TEXT, qty REAL, status TEXT, created INTEGER, updated INTEGER);`);
  }
  meta(k) { const r = this.sql.exec('SELECT v FROM meta WHERE k = ?', k).toArray(); return r.length ? r[0].v : null; }
  setMeta(k, v) { this.sql.exec('INSERT INTO meta (k, v) VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v', k, String(v)); }
  bump() { const v = (+this.meta('version') || 0) + 1; this.setMeta('version', v); return v; }
  net() { return { name: this.meta('name'), created: +this.meta('created'), horizon: +this.meta('horizon'), escalate: +this.meta('escalate'), version: +this.meta('version') || 0 }; }

  async role(request) {
    const key = request.headers.get('x-key') || '';
    if (!key || key.length > 64) return null;
    const h = await hash(key);
    if (h === this.meta('admin_h')) return { role: 'admin' };
    if (h === this.meta('view_h')) return { role: 'view' };
    const n = this.sql.exec('SELECT id FROM nodes WHERE key_h = ?', h).toArray();
    return n.length ? { role: 'node', node: n[0].id } : null;
  }

  async fetch(request) {
    const url = new URL(request.url), path = url.pathname.slice(1).split('/');
    let body = {};
    if (request.method === 'POST') { try { const t = await request.text(); if (t.length > 65536) return err('too_large', 413); body = t ? JSON.parse(t) : {}; } catch (e) { return err('bad_json'); } if (!body || typeof body !== 'object') return err('bad_json'); }
    if (path[0] === 'gate' && request.headers.get('x-gate') === '1') {   // only the worker can send this header (cybRoute rebuilds them)
      this.sql.exec('CREATE TABLE IF NOT EXISTS gate (h TEXT PRIMARY KEY, n INTEGER)');
      const r = this.sql.exec('SELECT n FROM gate WHERE h = ?', String(body.h || '')).toArray()[0];
      if (r && r.n >= 5) return err('too_many', 429);
      this.sql.exec('INSERT INTO gate VALUES (?, 1) ON CONFLICT(h) DO UPDATE SET n = n + 1', String(body.h || ''));
      return json({ ok: true });
    }
    if (path[0] === 'init') return this.init(body);
    if (!this.meta('name')) return err('not_found', 404);
    const who = await this.role(request);
    if (!who) return err('denied', 401);
    const now = Date.now();
    try {
      switch (path[0]) {
        case 'state': return this.state(who, url, now);
        case 'node': return this.nodeAction(who, path, body, now);
        case 'good': return this.goodAction(who, path, body, now);
        case 'report': return this.report(who, body, now);
        case 'ack': return this.ack(who, body, now);
        case 'pledge': return this.pledge(who, path, body, now);
        case 'settings': return this.settings(who, body);
        default: return err('not_found', 404);
      }
    } catch (e) { return err('server', 500); }
  }

  async init(b) {
    if (this.meta('name')) return err('exists', 409);
    const name = cleanText(b.name, LIMITS.name);
    if (!name) return err('name_required');
    const admin = newKey(), view = newKey(), now = Date.now();
    this.setMeta('name', name); this.setMeta('created', now); this.setMeta('horizon', 14); this.setMeta('escalate', 24); this.setMeta('version', 1);
    this.setMeta('admin_h', await hash(admin)); this.setMeta('view_h', await hash(view));
    const goods = Array.isArray(b.goods) ? b.goods.slice(0, 20) : [];
    for (const g of goods) { const gn = cleanText(g && g.name, LIMITS.name); if (gn) this.sql.exec('INSERT INTO goods VALUES (?, ?, ?, ?)', newId(8), gn, cleanText(g.unit, LIMITS.unit), now); }
    return json({ adminKey: admin, viewKey: view, name });
  }

  state(who, url, now) {
    const net = this.net(), since = +url.searchParams.get('since') || 0;
    if (since && since === net.version) return json({ same: true, version: net.version, now });
    const nodes = this.sql.exec('SELECT id, name, kind, lat, lon, created FROM nodes ORDER BY created').toArray();
    const goods = this.sql.exec('SELECT id, name, unit FROM goods ORDER BY created').toArray();
    const reports = this.sql.exec('SELECT node, good, stock, made, need, updated, short_since, acked_at, note FROM reports').toArray();
    const pledges = this.sql.exec('SELECT id, frm AS "from", dst AS "to", good, qty, status, created, updated FROM pledges WHERE status IN (\'pledged\', \'sent\') OR updated > ? ORDER BY created DESC LIMIT 400', now - 14 * 864e5).toArray();
    const cut = new Date(now - 60 * 864e5).toISOString().slice(0, 10);
    const history = this.sql.exec('SELECT good, day, SUM(stock) AS stock, SUM(made) AS made, SUM(need) AS need FROM history WHERE day >= ? GROUP BY good, day ORDER BY day', cut).toArray();
    return json({ network: net, role: who.role, me: who.node || null, nodes, goods, reports, pledges, history, now, kinds: KINDS });
  }

  async nodeAction(who, path, b, now) {
    if (who.role !== 'admin') return err('denied', 403);
    if (!path[1]) { // add a node
      if (this.sql.exec('SELECT COUNT(*) AS n FROM nodes').one().n >= LIMITS.nodes) return err('limit');
      const name = cleanText(b.name, LIMITS.name); if (!name) return err('name_required');
      const kind = KINDS.includes(b.kind) ? b.kind : 'Other', id = newId(8), key = newKey();
      this.sql.exec('INSERT INTO nodes VALUES (?, ?, ?, ?, ?, ?, ?)', id, name, kind, cleanCoord(b.lat, 90), cleanCoord(b.lon, 180), await hash(key), now);
      return json({ id, key, version: this.bump() });
    }
    const id = path[1]; if (!ID_RE.test(id) || !this.sql.exec('SELECT id FROM nodes WHERE id = ?', id).toArray().length) return err('not_found', 404);
    if (path[2] === 'key') { const key = newKey(); this.sql.exec('UPDATE nodes SET key_h = ? WHERE id = ?', await hash(key), id); return json({ id, key, version: this.bump() }); }
    if (path[2] === 'delete') {
      this.sql.exec('DELETE FROM nodes WHERE id = ?', id); this.sql.exec('DELETE FROM reports WHERE node = ?', id); this.sql.exec('DELETE FROM history WHERE node = ?', id);
      this.sql.exec("UPDATE pledges SET status = 'cancelled', updated = ? WHERE (frm = ? OR dst = ?) AND status IN ('pledged', 'sent')", now, id, id);
      return json({ ok: true, version: this.bump() });
    }
    if (path[2] === 'edit') {
      const name = cleanText(b.name, LIMITS.name); if (!name) return err('name_required');
      this.sql.exec('UPDATE nodes SET name = ?, kind = ?, lat = ?, lon = ? WHERE id = ?', name, KINDS.includes(b.kind) ? b.kind : 'Other', cleanCoord(b.lat, 90), cleanCoord(b.lon, 180), id);
      return json({ ok: true, version: this.bump() });
    }
    return err('not_found', 404);
  }

  goodAction(who, path, b, now) {
    if (who.role !== 'admin') return err('denied', 403);
    if (!path[1]) {
      if (this.sql.exec('SELECT COUNT(*) AS n FROM goods').one().n >= LIMITS.goods) return err('limit');
      const name = cleanText(b.name, LIMITS.name); if (!name) return err('name_required');
      const id = newId(8); this.sql.exec('INSERT INTO goods VALUES (?, ?, ?, ?)', id, name, cleanText(b.unit, LIMITS.unit), now);
      return json({ id, version: this.bump() });
    }
    const id = path[1]; if (!ID_RE.test(id) || !this.sql.exec('SELECT id FROM goods WHERE id = ?', id).toArray().length) return err('not_found', 404);
    if (path[2] === 'delete') {
      this.sql.exec('DELETE FROM goods WHERE id = ?', id); this.sql.exec('DELETE FROM reports WHERE good = ?', id); this.sql.exec('DELETE FROM history WHERE good = ?', id);
      this.sql.exec("UPDATE pledges SET status = 'cancelled', updated = ? WHERE good = ? AND status IN ('pledged', 'sent')", now, id);
      return json({ ok: true, version: this.bump() });
    }
    return err('not_found', 404);
  }

  /* write one node's figures for one good, and keep its alert state right */
  put(node, good, stock, made, need, now) {
    const horizon = +this.meta('horizon');
    const old = this.sql.exec('SELECT short_since, acked_at, note FROM reports WHERE node = ? AND good = ?', node, good).toArray()[0];
    const { short_since: since, acked_at: acked, note } = nextAlertState(old, stock, made, need, now, horizon);
    this.sql.exec(`INSERT INTO reports VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(node, good) DO UPDATE SET stock = excluded.stock, made = excluded.made, need = excluded.need,
      updated = excluded.updated, short_since = excluded.short_since, acked_at = excluded.acked_at, note = excluded.note`, node, good, stock, made, need, now, since, acked, note);
    this.sql.exec('INSERT INTO history VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(node, good, day) DO UPDATE SET stock = excluded.stock, made = excluded.made, need = excluded.need',
      node, good, new Date(now).toISOString().slice(0, 10), stock, made, need);
  }

  report(who, b, now) {
    if (who.role === 'view') return err('denied', 403);
    const node = who.role === 'node' ? who.node : String(b.node || '');
    if (!this.sql.exec('SELECT id FROM nodes WHERE id = ?', node).toArray().length) return err('not_found', 404);
    const rows = Array.isArray(b.rows) ? b.rows.slice(0, LIMITS.goods) : [];
    const goods = new Set(this.sql.exec('SELECT id FROM goods').toArray().map((g) => g.id));
    let n = 0;
    for (const r of rows) {
      if (!r || !goods.has(r.good)) continue;
      this.put(node, r.good, cleanNum(r.stock), cleanNum(r.made), cleanNum(r.need), now); n++;
    }
    this.sql.exec('DELETE FROM history WHERE day < ?', new Date(now - 120 * 864e5).toISOString().slice(0, 10));
    return json({ ok: true, rows: n, version: this.bump() });
  }

  ack(who, b, now) {
    if (who.role === 'view') return err('denied', 403);
    const node = who.role === 'node' ? who.node : String(b.node || '');
    const r = this.sql.exec('SELECT short_since FROM reports WHERE node = ? AND good = ?', node, String(b.good || '')).toArray()[0];
    if (!r || !r.short_since) return err('no_alert', 404);
    this.sql.exec('UPDATE reports SET acked_at = ?, note = ? WHERE node = ? AND good = ?', now, cleanText(b.note, LIMITS.note), node, String(b.good));
    return json({ ok: true, version: this.bump() });
  }

  pledge(who, path, b, now) {
    if (who.role === 'view') return err('denied', 403);
    if (!path[1]) { // a node promises to send some of a good to another node
      const from = who.role === 'node' ? who.node : String(b.from || ''), to = String(b.to || ''), good = String(b.good || ''), qty = cleanNum(b.qty);
      if (from === to || !(qty > 0)) return err('bad_pledge');
      const ok = this.sql.exec('SELECT COUNT(*) AS n FROM nodes WHERE id IN (?, ?)', from, to).one().n === 2 && this.sql.exec('SELECT id FROM goods WHERE id = ?', good).toArray().length;
      if (!ok) return err('not_found', 404);
      if (this.sql.exec("SELECT COUNT(*) AS n FROM pledges WHERE status IN ('pledged', 'sent')").one().n >= LIMITS.pledges) return err('limit');
      const id = newId(8); this.sql.exec("INSERT INTO pledges VALUES (?, ?, ?, ?, ?, 'pledged', ?, ?)", id, from, to, good, qty, now, now);
      this.sql.exec("DELETE FROM pledges WHERE status IN ('received', 'cancelled') AND updated < ?", now - 90 * 864e5);
      return json({ id, version: this.bump() });
    }
    const p = this.sql.exec('SELECT * FROM pledges WHERE id = ?', String(path[1])).toArray()[0];
    if (!p) return err('not_found', 404);
    const st = String(b.status || ''), me = who.node, admin = who.role === 'admin';
    const allowed = (st === 'sent' && p.status === 'pledged' && (admin || me === p.frm)) ||
      (st === 'received' && p.status === 'sent' && (admin || me === p.dst)) ||
      (st === 'cancelled' && (p.status === 'pledged' || p.status === 'sent') && (admin || me === p.frm || me === p.dst));
    if (!allowed) return err('not_allowed', 403);
    // stocks follow the goods: out of the sender's store when sent, into the receiver's when received, back if a sent pledge is cancelled
    const move = (node, delta) => {
      const r = this.sql.exec('SELECT stock, made, need FROM reports WHERE node = ? AND good = ?', node, p.good).toArray()[0];
      if (r) this.put(node, p.good, Math.max(0, r.stock + delta), r.made, r.need, now);
    };
    if (st === 'sent') move(p.frm, -p.qty);
    if (st === 'received') move(p.dst, p.qty);
    if (st === 'cancelled' && p.status === 'sent') move(p.frm, p.qty);
    this.sql.exec('UPDATE pledges SET status = ?, updated = ? WHERE id = ?', st, now, p.id);
    return json({ ok: true, version: this.bump() });
  }

  settings(who, b) {
    if (who.role !== 'admin') return err('denied', 403);
    if (b.name != null) { const n = cleanText(b.name, LIMITS.name); if (n) this.setMeta('name', n); }
    if (b.horizon != null) {
      this.setMeta('horizon', Math.round(cleanNum(b.horizon, 90)) || 14);
      const now = Date.now();   // re-check every report against the new horizon
      for (const r of this.sql.exec('SELECT node, good, stock, made, need FROM reports').toArray()) this.put(r.node, r.good, r.stock, r.made, r.need, now);
    }
    if (b.escalate != null) this.setMeta('escalate', Math.round(cleanNum(b.escalate, 720)) || 24);
    if (b.newViewKey) { const view = newKey(); return hash(view).then((h) => { this.setMeta('view_h', h); return json({ viewKey: view, version: this.bump() }); }); }
    if (b.newAdminKey) { const admin = newKey(); return hash(admin).then((h) => { this.setMeta('admin_h', h); return json({ adminKey: admin, version: this.bump() }); }); }
    return json({ ok: true, version: this.bump() });
  }
}
