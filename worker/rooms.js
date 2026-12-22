// The relay for Council rooms (/rooms/). It is a dumb pigeonhole: it keeps numbered sealed blobs for 30 days and hands them
// to whoever holds the lane's token. It never sees a name, a message, a vote, who is in a room, or even which room is which:
// a lane's address is random, and changes whenever somebody is removed. No IP address is stored.
// The same Lane class runs in the Cloudflare Worker (a Durable Object) and in the stand-alone relay (tools/rooms/relay.mjs).

export const LIM = { blob: 720 * 1024, lane: 60 * 1024 * 1024, rows: 40000, keepMs: 30 * 864e5, idleMs: 60 * 864e5, page: 3 * 1024 * 1024 };
const ID = /^[0-9a-f]{32}$/;
export const CORS = { 'access-control-allow-origin': '*', 'access-control-allow-methods': 'GET, POST, OPTIONS', 'access-control-allow-headers': 'authorization, content-type', 'access-control-max-age': '86400' };
export const reply = (o, status) => new Response(o == null ? null : JSON.stringify(o), { status: status || 200, headers: { ...CORS, 'content-type': 'application/json', 'cache-control': 'no-store', 'x-robots-tag': 'noindex', 'referrer-policy': 'no-referrer' } });
export async function sha(b) { const d = await crypto.subtle.digest('SHA-256', typeof b === 'string' ? new TextEncoder().encode(b) : b); return [...new Uint8Array(d)].map((x) => x.toString(16).padStart(2, '0')).join(''); }
export function parse(pathname) { const m = /^\/api\/room\/([0-9a-f]{32})\/(open|put|get|live)$/.exec(pathname); return m ? { id: m[1], op: m[2] } : null; }
export function tokenOf(request) {
  const a = /^Bearer ([A-Za-z0-9_-]{43})$/.exec(request.headers.get('authorization') || '');
  if (a) return a[1];
  // a browser cannot set headers on a WebSocket, so there the token travels as a sub-protocol (never in the address, which gets logged)
  const p = (request.headers.get('sec-websocket-protocol') || '').split(',').map((s) => s.trim());
  return p[0] === 'tia-room' && /^[A-Za-z0-9_-]{43}$/.test(p[1] || '') ? p[1] : '';
}
const b64 = (u) => { let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };

export class LaneStore {
  /* sql.exec(query, ...args).toArray(), as Durable Objects give it */
  constructor(sql) {
    this.sql = sql;
    sql.exec('CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)');
    sql.exec('CREATE TABLE IF NOT EXISTS log (seq INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER, h TEXT UNIQUE, b BLOB, n INTEGER)');
  }
  q(s, ...a) { return this.sql.exec(s, ...a).toArray(); }
  meta(k) { const r = this.q('SELECT v FROM meta WHERE k = ?', k); return r.length ? r[0].v : null; }
  set(k, v) { this.q('INSERT INTO meta VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v', k, String(v)); }
  async allowed(token) { const t = this.meta('t'); return !!t && !!token && t === await sha('lane|' + token); }
  async open(token) {
    if (!token) return reply({ error: 'token' }, 401);
    if (this.meta('t')) return (await this.allowed(token)) ? reply({ ok: true }) : reply({ error: 'denied' }, 403);
    this.set('t', await sha('lane|' + token)); this.set('g', (await sha(crypto.getRandomValues(new Uint8Array(16)))).slice(0, 12)); this.set('used', Date.now());
    return reply({ ok: true, made: true }, 201);
  }
  async put(buf) {
    const u = new Uint8Array(buf);
    if (!u.length || u.length > LIM.blob) return reply({ error: 'size' }, 413);
    const h = await sha(u), old = this.q('SELECT seq, ts FROM log WHERE h = ?', h)[0];
    if (old) return reply({ seq: old.seq, ts: old.ts });                 // a retry after a lost answer
    const c = this.q('SELECT COUNT(*) AS c, COALESCE(SUM(n), 0) AS n FROM log')[0];
    if (c.c >= LIM.rows || c.n + u.length > LIM.lane) return reply({ error: 'full' }, 507);
    const ts = Math.max(Date.now(), (+this.meta('last') || 0) + 1);      // the clock of the log never runs backwards
    this.set('last', ts); this.set('used', ts);
    this.q('INSERT INTO log (ts, h, b, n) VALUES (?, ?, ?, ?)', ts, h, u, u.length);
    return reply({ seq: this.q('SELECT seq FROM log WHERE h = ?', h)[0].seq, ts });
  }
  get(after) {
    const r = this.q('SELECT MIN(seq) AS a FROM log')[0], s = this.q("SELECT seq FROM sqlite_sequence WHERE name = 'log'")[0], last = s ? s.seq : 0;
    const items = []; let size = 0, more = false;
    for (const x of this.q('SELECT seq, ts, n FROM log WHERE seq > ? ORDER BY seq LIMIT 200', after)) {
      if (size && size + x.n > LIM.page) { more = true; break; }
      size += x.n; const b = this.q('SELECT b FROM log WHERE seq = ?', x.seq)[0].b;
      items.push([x.seq, x.ts, b64(b instanceof Uint8Array ? b : new Uint8Array(b))]);
    }
    if (items.length === 200) more = true;
    return reply({ gen: this.meta('g'), min: r.a || last + 1, last, items, more });
  }
  sweep(now) {   // true when the lane is dead and may be deleted whole
    this.q('DELETE FROM log WHERE ts < ?', now - LIM.keepMs);
    return now - (+this.meta('used') || 0) > LIM.idleMs;
  }
}

/* ---------- Cloudflare ---------- */
export async function roomRoute(request, env, url) {
  if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
  if (!env.ROOMS) return reply({ error: 'unavailable' }, 503);
  const p = parse(url.pathname); if (!p || !ID.test(p.id)) return reply({ error: 'not_found' }, 404);
  if (p.op === 'open') {   // a limit on new lanes per address per day; the address is kept only as a salted hash, and only until the next day
    const day = new Date().toISOString().slice(0, 10), who = await sha((env.STATS_KEY || 'room') + '|' + day + '|' + (request.headers.get('cf-connecting-ip') || ''));
    const g = await env.ROOMS.get(env.ROOMS.idFromName('gate:' + day)).fetch('https://room/gate', { method: 'POST', headers: { 'x-gate': who } });
    if (!g.ok) return reply({ error: 'too_many' }, 429);
  }
  const h = new Headers(); for (const k of ['authorization', 'upgrade', 'sec-websocket-protocol', 'sec-websocket-key', 'sec-websocket-version', 'connection']) { const v = request.headers.get(k); if (v) h.set(k, v); }
  if (+request.headers.get('content-length') > LIM.blob) return reply({ error: 'size' }, 413);
  return env.ROOMS.get(env.ROOMS.idFromName('lane:' + p.id)).fetch('https://room/' + p.op + url.search, { method: request.method, headers: h, body: request.method === 'POST' ? await request.arrayBuffer() : undefined });
}

export class RoomLane {
  constructor(state) { this.state = state; this.lane = null; }
  async fetch(request) {
    const url = new URL(request.url), op = url.pathname.slice(1), st = this.state;
    if (op === 'gate') {
      st.storage.sql.exec('CREATE TABLE IF NOT EXISTS gate (h TEXT PRIMARY KEY, n INTEGER)');
      const w = request.headers.get('x-gate'), r = st.storage.sql.exec('SELECT n FROM gate WHERE h = ?', w).toArray()[0];
      if (!r) await st.storage.setAlarm(Date.now() + 26 * 36e5);
      if (r && r.n >= 200) return reply({ error: 'too_many' }, 429);
      st.storage.sql.exec('INSERT INTO gate VALUES (?, 1) ON CONFLICT(h) DO UPDATE SET n = n + 1', w); return reply({ ok: true });
    }
    // an address nobody opened must not leave an empty database behind
    if (!this.lane) { if (op !== 'open' && !st.storage.sql.exec("SELECT name FROM sqlite_master WHERE name = 'log'").toArray().length) return reply({ error: 'no_lane' }, 404); this.lane = new LaneStore(st.storage.sql); }
    const L = this.lane, tok = tokenOf(request);
    if (op === 'open' && request.method === 'POST') { const r = await L.open(tok); if (r.status === 201) await st.storage.setAlarm(Date.now() + 864e5); return r; }
    if (!(await L.allowed(tok))) return reply({ error: 'denied' }, 403);
    if (op === 'put' && request.method === 'POST') { const r = await L.put(await request.arrayBuffer()); if (r.ok) { const s = JSON.stringify({ s: (await r.clone().json()).seq }); for (const w of st.getWebSockets()) try { w.send(s); } catch (e) {} } return r; }
    if (op === 'get') return L.get(Math.max(0, +url.searchParams.get('after') || 0));
    if (op === 'live' && request.headers.get('upgrade') === 'websocket') {
      if (st.getWebSockets().length >= 200) return reply({ error: 'full' }, 503);
      const pair = new WebSocketPair(); st.acceptWebSocket(pair[1]);   // hibernates: an idle room costs nothing
      return new Response(null, { status: 101, webSocket: pair[0], headers: { 'sec-websocket-protocol': 'tia-room' } });
    }
    return reply({ error: 'method' }, 405);
  }
  webSocketMessage() {}
  webSocketClose(ws) { try { ws.close(); } catch (e) {} }
  async alarm() {
    const st = this.state;
    if (!st.storage.sql.exec("SELECT name FROM sqlite_master WHERE name = 'log'").toArray().length || new LaneStore(st.storage.sql).sweep(Date.now())) { await st.storage.deleteAll(); this.lane = null; return; }
    await st.storage.setAlarm(Date.now() + 864e5);
  }
}
