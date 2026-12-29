// Mass (/mass/): a public board. Anyone can read it; people post, answer, and vote things up and down.
// The order is up minus down and nothing else, and everything a moderator does is written in a log anybody can read.
// An account is a name and a key. No e-mail and no phone number. No IP address is stored: signing up is limited by a salted hash that is gone the next day.
// Two storage classes: Mass (one object: accounts, posts, votes, the log) and MassMedia (one object per picture or video, in 1 MB pieces).
import { sha } from './rooms.js';

export const TOPICS = ['news', 'work', 'theory', 'history', 'art', 'machines', 'questions', 'anything'];
export const SINK = -5, FLAGS = 3, CHUNK = 1024 * 1024, DAY = 864e5;
export const CAP = { img: 6 * CHUNK, vid: 40 * CHUNK, all: 3e9, day: 150 * CHUNK, title: 160, body: 12000, post: 8, reply: 40, page: 25, pics: 6 };
const TYPES = { 'image/jpeg': 'img', 'image/png': 'img', 'image/webp': 'img', 'image/gif': 'img', 'video/mp4': 'vid', 'video/quicktime': 'vid', 'video/webm': 'vid' };
const TAKEN = /^(admin|administrator|mod|moderator|mass|tia|staff|system|owner|founder|invariance.*|technical.?invariance.*)$/i;
const HEAD = { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-robots-tag': 'noindex', 'x-content-type-options': 'nosniff' };
const say = (o, status) => new Response(JSON.stringify(o), { status: status || 200, headers: HEAD });
const no = (error, status, more) => say({ error, ...more }, status || 400);
const rand = (n) => btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(n)))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
/* control characters and the ones that turn text round are dropped */
const clean = (s, n) => String(s == null ? '' : s).normalize('NFC').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f-\u009f\u200b\u200e\u200f\u202a-\u202e\u2060-\u2069\ufeff]/g, '').replace(/\n{4,}/g, '\n\n\n').trim().slice(0, n);
const url = (s) => { if (!s) return ''; try { const u = new URL(String(s).trim()); return /^https?:$/.test(u.protocol) && !u.username && u.href.length <= 600 ? u.href : null; } catch (e) { return null; } };

/* ---------- the door: worker side ---------- */
export async function massRoute(request, env, u) {
  if (!env.MASS || !env.MASSM) return no('unavailable', 503);
  const path = u.pathname.slice('/api/mass/'.length), m = /^media\/([A-Za-z0-9_-]{22})(?:\/(\d{1,2}))?$/.exec(path);
  const main = env.MASS.get(env.MASS.idFromName('main'));
  if (m) {
    const box = env.MASSM.get(env.MASSM.idFromName('m:' + m[1]));
    if (m[2] != null && request.method === 'PUT') {
      if (+request.headers.get('content-length') > CHUNK) return no('size', 413);
      return box.fetch('https://m/put?n=' + m[2], { method: 'POST', headers: { 'x-ticket': request.headers.get('x-ticket') || '' }, body: await request.arrayBuffer() });
    }
    if (request.method !== 'GET' && request.method !== 'HEAD') return no('method', 405);
    const h = new Headers(); const r = request.headers.get('range'); if (r) h.set('range', r);
    if (request.headers.get('authorization')) { const c = await main.fetch('https://mass/may?id=' + m[1], { headers: { authorization: request.headers.get('authorization') } }); if (c.ok) h.set('x-may', '1'); }
    return box.fetch('https://m/get', { method: request.method, headers: h });
  }
  if (+request.headers.get('content-length') > 80000) return no('size', 413);
  const h = new Headers({ 'x-ip': (await sha((env.STATS_KEY || env.MASS_KEY || 'mass') + '|mass|' + new Date().toISOString().slice(0, 10) + '|' + (request.headers.get('cf-connecting-ip') || ''))).slice(0, 24) });
  for (const k of ['authorization', 'upgrade', 'sec-websocket-key', 'sec-websocket-version', 'connection']) { const v = request.headers.get(k); if (v) h.set(k, v); }
  return main.fetch('https://mass/' + path + u.search, { method: request.method, headers: h, body: request.method === 'POST' ? await request.text() : undefined });
}

export class Mass {
  constructor(state, env) {
    this.state = state; this.env = env; this.memo = new Map(); this.fast = new Map();
    const x = (this.sql = state.storage.sql).exec.bind(this.sql);
    x(`CREATE TABLE IF NOT EXISTS who (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE COLLATE NOCASE, t TEXT UNIQUE, made INTEGER, role INTEGER DEFAULT 0, trust INTEGER DEFAULT 0, ban INTEGER DEFAULT 0);
      CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY AUTOINCREMENT, par INTEGER, root INTEGER, who INTEGER, ts INTEGER, ed INTEGER DEFAULT 0, topic TEXT, title TEXT, body TEXT, link TEXT, media TEXT, cover INTEGER DEFAULT 0, up INTEGER DEFAULT 0, down INTEGER DEFAULT 0, n INTEGER DEFAULT 0, st TEXT DEFAULT 'ok', why TEXT, pin INTEGER DEFAULT 0, lock INTEGER DEFAULT 0, clear INTEGER DEFAULT 0);
      CREATE INDEX IF NOT EXISTS i_par ON items (par, ts); CREATE INDEX IF NOT EXISTS i_root ON items (root); CREATE INDEX IF NOT EXISTS i_who ON items (who, ts);
      CREATE TABLE IF NOT EXISTS votes (who INTEGER, item INTEGER, v INTEGER, PRIMARY KEY (who, item)) WITHOUT ROWID;
      CREATE TABLE IF NOT EXISTS old (item INTEGER, ts INTEGER, title TEXT, body TEXT); CREATE INDEX IF NOT EXISTS i_old ON old (item);
      CREATE TABLE IF NOT EXISTS media (id TEXT PRIMARY KEY, who INTEGER, item INTEGER DEFAULT 0, kind TEXT, type TEXT, size INTEGER, w INTEGER, h INTEGER, dur INTEGER, st TEXT, poster TEXT, alt TEXT, ts INTEGER);
      CREATE INDEX IF NOT EXISTS i_med ON media (st, ts);
      CREATE TABLE IF NOT EXISTS reports (item INTEGER, who INTEGER, why TEXT, ts INTEGER, PRIMARY KEY (item, who)) WITHOUT ROWID;
      CREATE TABLE IF NOT EXISTS log (id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER, by TEXT, act TEXT, name TEXT, item INTEGER, why TEXT);
      CREATE TABLE IF NOT EXISTS inbox (id INTEGER PRIMARY KEY AUTOINCREMENT, who INTEGER, item INTEGER, root INTEGER, kind TEXT, by TEXT, ts INTEGER, seen INTEGER DEFAULT 0); CREATE INDEX IF NOT EXISTS i_inb ON inbox (who, id);
      CREATE TABLE IF NOT EXISTS gate (day TEXT, h TEXT, n INTEGER, PRIMARY KEY (day, h)) WITHOUT ROWID;
      CREATE TABLE IF NOT EXISTS recall (whom INTEGER, who INTEGER, v INTEGER, PRIMARY KEY (whom, who)) WITHOUT ROWID;`);
  }
  q(s, ...a) { return this.sql.exec(s, ...a).toArray(); }
  one(s, ...a) { return this.q(s, ...a)[0]; }
  open() { return !!this.one('SELECT id FROM who WHERE role = 2'); }
  tell(o) { const s = JSON.stringify(o); for (const w of this.state.getWebSockets()) try { w.send(s); } catch (e) {} }
  note(by, act, name, item, why) { this.q('INSERT INTO log (ts, by, act, name, item, why) VALUES (?,?,?,?,?,?)', Date.now(), by, act, name || '', item || 0, why || ''); this.memo.clear(); }
  box(id, op, o) { return this.env.MASSM.get(this.env.MASSM.idFromName('m:' + id)).fetch('https://m/' + op, { method: 'POST', body: JSON.stringify(o || {}) }); }
  async gate(ip, kind, max) {
    const day = new Date().toISOString().slice(0, 10), h = kind + ip, r = this.one('SELECT n FROM gate WHERE day = ? AND h = ?', day, h);
    if (r && r.n >= max) return false;
    this.q('INSERT INTO gate VALUES (?, ?, 1) ON CONFLICT (day, h) DO UPDATE SET n = n + 1', day, h);
    if (!(await this.state.storage.getAlarm())) await this.state.storage.setAlarm(Date.now() + DAY);
    return true;
  }
  async who(request) { const m = /^Bearer ([A-Za-z0-9_-]{43})$/.exec(request.headers.get('authorization') || ''); return m ? this.one('SELECT * FROM who WHERE t = ?', await sha('mass|' + m[1])) : null; }

  /* ---------- what goes out ---------- */
  shape(rows, me) {
    const ids = rows.map((r) => r.id), mine = {}, pics = {}, mod = me && me.role;
    for (let i = 0; i < ids.length; i += 90) {
      const p = ids.slice(i, i + 90), k = p.map(() => '?').join(',');
      if (me) for (const v of this.q(`SELECT item, v FROM votes WHERE who = ? AND item IN (${k})`, me.id, ...p)) mine[v.item] = v.v;
      const has = rows.slice(i, i + 90).flatMap((r) => r.media ? JSON.parse(r.media) : []);
      for (let j = 0; j < has.length; j += 90) { const g = has.slice(j, j + 90); for (const m of this.q(`SELECT id, kind, type, w, h, dur, st, poster, alt FROM media WHERE id IN (${g.map(() => '?').join(',')})`, ...g)) pics[m.id] = m; }
    }
    return rows.map((r) => {
      const own = !!me && r.who === me.id, off = r.st !== 'ok' && !(mod && r.st !== 'gone') && !(own && r.st === 'flag'), o = { id: r.id, par: r.par, root: r.root, ts: r.ts, up: r.up, down: r.down, n: r.n, st: r.st, by: r.st === 'gone' ? '' : r.name, bid: r.st === 'gone' ? 0 : r.who, role: r.st === 'gone' ? 0 : r.role };
      if (r.why && r.st !== 'ok') o.why = r.why; if (own) o.mine = 1; if (mine[r.id]) o.v = mine[r.id];
      if (!r.par) { o.topic = r.topic; if (r.pin) o.pin = 1; if (r.lock) o.lock = 1; }
      if (off) return o;
      if (!r.par) { o.title = r.title; if (r.link) o.link = r.link; }
      o.body = r.body; if (r.ed) o.ed = r.ed; if (r.cover) o.cover = 1;
      if (r.media) o.media = JSON.parse(r.media).map((i) => pics[i]).filter(Boolean).map((m) => ({ id: m.id, kind: m.kind, w: m.w, h: m.h, st: m.st, ...(m.dur ? { dur: m.dur } : 0), ...(m.poster ? { poster: m.poster } : 0), ...(m.alt ? { alt: m.alt } : 0), ...(m.type === 'image/gif' ? { gif: 1 } : 0) }));
      return o;
    });
  }
  feed(p, me) {
    const sort = ['top', 'new', 'sunk', 'split'].includes(p.get('sort')) ? p.get('sort') : 'top', span = { day: DAY, week: 7 * DAY, month: 31 * DAY, ever: 0 }[p.get('span')] ?? 7 * DAY, topic = TOPICS.includes(p.get('topic')) ? p.get('topic') : '', page = Math.min(40, Math.max(0, p.get('page') | 0)), find = clean(p.get('q'), 40).replace(/[%_\\]/g, ' ').trim();
    const by = clean(p.get('by'), 30), key = [sort, span, topic, page, find, by].join('|'); let hit = this.memo.get(key);
    if (!hit || Date.now() - hit.at > 20000) {
      const w = ["i.st IN ('ok', 'off', 'flag')"], a = []; if (!by) w.push('i.par = 0'); else { const t = this.one('SELECT id FROM who WHERE name = ?', by); w.push('i.who = ?'); a.push(t ? t.id : -1); }
      if (topic) { w.push('i.topic = ?'); a.push(topic); }
      if (sort !== 'new' && !find && !by && span) { w.push('i.ts > ?'); a.push(Date.now() - span); }
      if (find) { w.push("i.st = 'ok' AND (i.title LIKE ? OR i.body LIKE ?)"); a.push(`%${find}%`, `%${find}%`); }
      if (!find && !by) w.push(sort === 'sunk' ? 'i.up - i.down <= ' + SINK : sort === 'top' || sort === 'split' ? "i.up - i.down > " + SINK + " AND i.st = 'ok'" + (sort === 'split' ? ' AND MIN(i.up, i.down) > 1' : '') : "i.st = 'ok'");
      const rows = this.q(`SELECT i.*, w.name, w.role FROM items i JOIN who w ON w.id = i.who WHERE ${w.join(' AND ')} ORDER BY ${sort === 'sunk' ? 'i.up - i.down ASC,' : sort === 'top' ? 'i.pin DESC, i.up - i.down DESC,' : sort === 'split' ? 'MIN(i.up, i.down) DESC, i.up + i.down DESC,' : ''} i.ts DESC LIMIT ${CAP.page + 1} OFFSET ${page * CAP.page}`, ...a);
      hit = { at: Date.now(), rows }; if (this.memo.size > 200) this.memo.clear(); this.memo.set(key, hit);
    }
    return { items: this.shape(hit.rows.slice(0, CAP.page), me), more: hit.rows.length > CAP.page };
  }
  me(w) { return w ? { id: w.id, name: w.name, role: w.role, trust: w.trust, ban: w.ban, made: w.made, unread: this.one('SELECT COUNT(*) AS n FROM inbox WHERE who = ? AND seen = 0', w.id).n, ...(w.role ? { queue: this.queueN() } : 0) } : null; }
  queueN() { return this.one("SELECT (SELECT COUNT(*) FROM media WHERE st = 'held') + (SELECT COUNT(*) FROM items WHERE st = 'flag') + (SELECT COUNT(DISTINCT r.item) FROM reports r JOIN items i ON i.id = r.item WHERE i.st = 'ok' AND i.clear = 0) AS n").n; }
  row(id) { return this.one('SELECT i.*, w.name, w.role FROM items i JOIN who w ON w.id = i.who WHERE i.id = ?', id | 0); }

  /* ---------- pictures and video ---------- */
  async media(me, d) {
    const kind = TYPES[d.type], size = d.size | 0; if (!kind) return no('type', 415);
    if (size < 32 || size > CAP[kind]) return no('size', 413, { max: CAP[kind] });
    const used = this.one("SELECT COALESCE(SUM(size), 0) AS a, COALESCE(SUM(CASE WHEN who = ? AND ts > ? THEN size ELSE 0 END), 0) AS b FROM media WHERE st != 'off'", me.id, Date.now() - DAY);
    if (used.a + size > CAP.all) return no('full', 507); if (used.b + size > CAP.day) return no('enough', 429);
    const id = rand(16).slice(0, 22), ticket = rand(24), num = (x, n) => Math.min(n, Math.max(0, x | 0));
    await this.box(id, 'make', { size, type: d.type, ticket });
    this.q("INSERT INTO media (id, who, kind, type, size, w, h, dur, st, alt, ts) VALUES (?,?,?,?,?,?,?,?,'up',?,?)", id, me.id, kind, d.type, size, num(d.w, 20000), num(d.h, 20000), num(d.dur, 36000), clean(d.alt, 300), Date.now());
    if (!(await this.state.storage.getAlarm())) await this.state.storage.setAlarm(Date.now() + DAY);
    return say({ id, ticket, chunk: CHUNK }, 201);
  }
  async take(me, list, max) {   // checks that the uploads are whole and really what they say, and returns their ids
    const ids = Array.isArray(list) ? list.slice(0, max) : [], out = [];
    for (const x of ids) {
      const id = String(x && x.id || x), m = this.one("SELECT * FROM media WHERE id = ? AND who = ? AND st = 'up' AND item = 0", id, me.id); if (!m) return null;
      let poster = ''; if (m.kind === 'vid' && x.poster) { const p = this.one("SELECT * FROM media WHERE id = ? AND who = ? AND st = 'up' AND item = 0 AND kind = 'img'", String(x.poster), me.id); if (p) poster = p.id; }
      for (const i of poster ? [id, poster] : [id]) if (!(await this.box(i, 'check')).ok) return null;
      out.push({ id, poster });
    }
    return out;
  }
  async keep(me, item, list) {
    const ok = me.role || me.trust; for (const m of list) {
      this.q('UPDATE media SET item = ?, st = ?, poster = ? WHERE id = ?', item, ok ? 'ok' : 'held', m.poster, m.id); if (m.poster) this.q('UPDATE media SET item = ?, st = ? WHERE id = ?', item, 'poster', m.poster);
      for (const i of [m.id, m.poster]) if (i) await this.box(i, 'set', { keep: 1, pub: ok ? 1 : 0 });
    }
  }
  async pics(r, to) {   // 'show', 'hide' or 'kill' everything that hangs on a post
    for (const id of r.media ? JSON.parse(r.media) : []) {
      const m = this.one('SELECT * FROM media WHERE id = ?', id); if (!m || m.st === 'off') continue;
      if (to === 'kill') { this.q("UPDATE media SET st = 'off', size = 0 WHERE id = ?", id); if (m.poster) this.q('DELETE FROM media WHERE id = ?', m.poster); } else if (to === 'show') this.q("UPDATE media SET st = 'ok' WHERE id = ?", id);
      for (const i of [id, m.poster]) if (i) await this.box(i, to === 'kill' ? 'kill' : 'set', { keep: 1, pub: to === 'show' ? 1 : 0 });
    }
  }
  async blank(r, st, why) {   // a post that is taken down keeps its place if there are answers under it, but nothing it said
    if (st === 'gone') { await this.pics(r, 'kill'); this.q('DELETE FROM old WHERE item = ?', r.id); this.q("UPDATE items SET st = 'gone', title = '', body = '', link = '', media = NULL WHERE id = ?", r.id); this.q('DELETE FROM reports WHERE item = ?', r.id); }
    else { await this.pics(r, 'hide'); this.q('UPDATE items SET st = ?, why = ? WHERE id = ?', st, why || '', r.id); }
    this.memo.clear(); this.tell({ k: 'g', id: r.id, root: r.root });
  }

  /* ---------- everything people do ---------- */
  async fetch(request) {
    const u = new URL(request.url), op = u.pathname.slice(1), P = request.method === 'POST', ip = request.headers.get('x-ip') || '';
    if (op === 'live') {
      if (request.headers.get('upgrade') !== 'websocket') return no('method', 405); if (this.state.getWebSockets().length >= 600) return no('full', 503);
      const pair = new WebSocketPair(); this.state.acceptWebSocket(pair[1]); return new Response(null, { status: 101, webSocket: pair[0] });
    }
    const me = await this.who(request);
    if (request.headers.get('authorization') && !me) return no('key', 401);
    if (!P) {
      if (op === 'may') { const m = this.one('SELECT who FROM media WHERE id = ?', u.searchParams.get('id')); return m && me && (me.role || m.who === me.id) ? say({ ok: 1 }) : no('denied', 403); }
      if (op === 'hello') return say({ open: this.open(), can: !!(this.env.MASS_KEY || this.env.STATS_KEY), me: this.me(me), topics: TOPICS, sink: SINK, cap: CAP });
      if (op === 'feed') return say(this.feed(u.searchParams, me));
      if (op === 'post') {
        const r = this.row(u.searchParams.get('id')); if (!r) return no('gone', 404);
        const all = this.q("SELECT i.*, w.name, w.role FROM items i JOIN who w ON w.id = i.who WHERE i.root = ? ORDER BY i.ts LIMIT 2000", r.root || r.id);
        const out = this.shape(all, me); return say({ post: out.find((x) => !x.par), items: out.filter((x) => x.par) });
      }
      if (op === 'was') { const r = this.row(u.searchParams.get('id')); return !r || (r.st !== 'ok' && !(me && me.role)) ? no('gone', 404) : say({ was: this.q('SELECT ts, title, body FROM old WHERE item = ? ORDER BY ts DESC LIMIT 50', r.id) }); }
      if (op === 'log') { const b = u.searchParams.get('before') | 0; return say({ log: this.q('SELECT * FROM log WHERE id < ? ORDER BY id DESC LIMIT 60', b || 2 ** 31) }); }
      if (op === 'person') {
        const w = this.one('SELECT * FROM who WHERE name = ?', clean(u.searchParams.get('name'), 30)); if (!w) return no('gone', 404);
        const s = this.one("SELECT COALESCE(SUM(up), 0) AS up, COALESCE(SUM(down), 0) AS down, SUM(CASE WHEN par = 0 THEN 1 ELSE 0 END) AS posts, SUM(CASE WHEN par != 0 THEN 1 ELSE 0 END) AS replies FROM items WHERE who = ? AND st = 'ok'", w.id);
        const rc = w.role === 1 ? this.tally(w.id, me) : null;
        return say({ id: w.id, name: w.name, role: w.role, made: w.made, ban: w.ban, ...(me && me.role ? { trust: w.trust } : 0), up: s.up, down: s.down, posts: s.posts || 0, replies: s.replies || 0, recall: rc });
      }
      if (op === 'mods') return say({ mods: this.q('SELECT id, name, role FROM who WHERE role > 0 ORDER BY role DESC, id').map((w) => ({ ...w, recall: w.role === 1 ? this.tally(w.id, me) : null })) });
      if (!me) return no('join', 401);
      if (op === 'inbox') { const r = this.q('SELECT id, item, root, kind, by, ts, seen FROM inbox WHERE who = ? ORDER BY id DESC LIMIT 60', me.id); if (r.some((x) => !x.seen)) this.q('UPDATE inbox SET seen = 1 WHERE who = ? AND seen = 0', me.id); return say({ inbox: r }); }
      if (op === 'queue') {
        if (!me.role) return no('denied', 403);
        const ids = this.q("SELECT id FROM (SELECT DISTINCT item AS id FROM media WHERE st = 'held' AND item > 0 UNION SELECT id FROM items WHERE st = 'flag' UNION SELECT DISTINCT r.item FROM reports r JOIN items i ON i.id = r.item WHERE i.st = 'ok' AND i.clear = 0) ORDER BY id LIMIT 40").map((x) => x.id);
        const rows = ids.map((i) => this.row(i)).filter(Boolean); return say({ items: this.shape(rows, me).map((o) => ({ ...o, reports: this.q('SELECT r.why, w.name FROM reports r JOIN who w ON w.id = r.who WHERE r.item = ?', o.id) })) });
      }
      return no('not_found', 404);
    }
    let d = {}; try { d = JSON.parse(await request.text() || '{}') || {}; } catch (e) { return no('json'); }
    const now = Date.now(), key = this.env.MASS_KEY || this.env.STATS_KEY, right = async () => !!key && !!d.key && (await sha('k|' + d.key)) === (await sha('k|' + key));

    if (op === 'join') {
      const name = clean(d.name, 40).normalize('NFKC'); if (!/^[\p{L}\p{N}][\p{L}\p{N}\p{M}_-]{1,23}$/u.test(name)) return no('name');
      let boss = false; if (d.key) { if (!key) return no('nokey', 503); if (!(await this.gate(ip, 'k', 20))) return no('enough', 429); boss = await right(); if (!boss) return no('wrong', 403); }
      if (!boss && !this.open()) return no('closed', 403);
      if (!boss && TAKEN.test(name)) return no('taken', 409); if (this.one('SELECT id FROM who WHERE name = ?', name)) return no('taken', 409);
      if (!boss && !(await this.gate(ip, 'j', 20))) return no('enough', 429);
      const token = rand(32); this.q('INSERT INTO who (name, t, made, role, trust) VALUES (?, ?, ?, ?, ?)', name, await sha('mass|' + token), now, boss ? 2 : 0, boss ? 1 : 0);
      if (boss) this.note(name, 'opened', name); return say({ token, me: this.me(this.one('SELECT * FROM who WHERE name = ?', name)) }, 201);
    }
    if (!me) return no('join', 401);
    if (op === 'claim') { if (!key) return no('nokey', 503); if (!(await this.gate(ip, 'k', 20))) return no('enough', 429); if (!(await right())) return no('wrong', 403); this.q('UPDATE who SET role = 2, trust = 1 WHERE id = ?', me.id); this.note(me.name, 'opened', me.name); return say({ me: this.me(this.one('SELECT * FROM who WHERE id = ?', me.id)) }); }
    if (op === 'leave') {
      for (const r of this.q("SELECT * FROM items WHERE who = ? AND st != 'gone'", me.id)) await this.blank(r, 'gone');
      for (const v of this.q('SELECT item, v FROM votes WHERE who = ?', me.id)) this.q(`UPDATE items SET ${v.v > 0 ? 'up = up - 1' : 'down = down - 1'} WHERE id = ?`, v.item);
      for (const t of ['votes', 'inbox', 'recall', 'reports']) this.q(`DELETE FROM ${t} WHERE who = ?`, me.id);
      for (const m of this.q("SELECT id FROM media WHERE who = ? AND st = 'up'", me.id)) { await this.box(m.id, 'kill'); this.q('DELETE FROM media WHERE id = ?', m.id); }
      this.q("UPDATE who SET name = ?, t = ?, role = 0, trust = 0, ban = 0 WHERE id = ?", '~' + me.id, '~' + rand(16), me.id); this.memo.clear(); return say({ ok: 1 });
    }
    if (me.ban) return no('banned', 403); if (!this.open()) return no('closed', 403);

    if (op === 'media') return this.media(me, d);
    if (op === 'post' || op === 'reply') {
      const post = op === 'post', body = clean(d.body, CAP.body), title = clean(String(d.title || '').replace(/\n/g, ' '), CAP.title), link = post ? url(d.link) : ''; if (link === null) return no('link');
      const n = this.one('SELECT COUNT(*) AS n FROM items WHERE who = ? AND ts > ? AND ' + (post ? 'par = 0' : 'par != 0'), me.id, now - 36e5).n; if (!me.role && n >= (post ? CAP.post : CAP.reply)) return no('enough', 429);
      let up = null, root = null; if (post) { if (!title) return no('title'); if (!TOPICS.includes(d.topic)) return no('topic'); }
      else { up = this.row(d.par); root = up && (up.root === up.id ? up : this.row(up.root)); if (!up || up.st !== 'ok' || !root || root.st !== 'ok') return no('gone', 404); if (root.lock && !me.role) return no('locked', 403); }
      const pics = await this.take(me, d.media, post ? CAP.pics : 1); if (!pics) return no('media'); if (!post && !body && !pics.length) return no('empty');
      this.q('INSERT INTO items (par, root, who, ts, topic, title, body, link, media, cover) VALUES (?,?,?,?,?,?,?,?,?,?)', post ? 0 : up.id, post ? 0 : root.id, me.id, now, post ? d.topic : root.topic, post ? title : '', body, link, pics.length ? JSON.stringify(pics.map((m) => m.id)) : null, d.cover ? 1 : 0);
      const id = this.one('SELECT last_insert_rowid() AS id').id; if (post) this.q('UPDATE items SET root = id WHERE id = ?', id);
      else { this.q('UPDATE items SET n = n + 1 WHERE id = ?', root.id); const told = new Set([me.id]); for (const x of [up, root]) if (!told.has(x.who)) { told.add(x.who); this.q('INSERT INTO inbox (who, item, root, kind, by, ts) VALUES (?,?,?,?,?,?)', x.who, id, root.id, x === up && up.id !== root.id ? 'answer' : 'reply', me.name, now); } }
      await this.keep(me, id, pics); this.memo.clear(); const o = this.shape([this.row(id)], me)[0]; this.tell(post ? { k: 'n', id, topic: d.topic, bid: me.id } : { k: 'r', id, root: root.id, n: root.n + 1, bid: me.id }); return say({ item: o }, 201);
    }
    const r = d.id ? this.row(d.id) : null;
    if (op === 'vote') {
      const v = d.v > 0 ? 1 : d.v < 0 ? -1 : 0; if (!r || r.st !== 'ok') return no('gone', 404); if (r.who === me.id) return no('own', 403);
      const f = this.fast.get(me.id) || { at: now, n: 0 }; if (now - f.at > 6e4) { f.at = now; f.n = 0; } if (++f.n > 60) return no('enough', 429); this.fast.set(me.id, f); if (this.fast.size > 5000) this.fast.clear();
      const o = (this.one('SELECT v FROM votes WHERE who = ? AND item = ?', me.id, r.id) || { v: 0 }).v;
      if (o !== v) { if (v) this.q('INSERT INTO votes VALUES (?,?,?) ON CONFLICT (who, item) DO UPDATE SET v = excluded.v', me.id, r.id, v); else this.q('DELETE FROM votes WHERE who = ? AND item = ?', me.id, r.id); this.q('UPDATE items SET up = up + ?, down = down + ? WHERE id = ?', (v === 1) - (o === 1), (v === -1) - (o === -1), r.id); this.memo.clear(); }
      const c = this.one('SELECT up, down FROM items WHERE id = ?', r.id); this.tell({ k: 'v', id: r.id, root: r.root, up: c.up, down: c.down }); return say({ id: r.id, v, up: c.up, down: c.down });
    }
    if (op === 'edit') {
      if (!r || r.who !== me.id || r.st !== 'ok') return no('denied', 403); const body = clean(d.body, CAP.body), title = r.par ? '' : clean(String(d.title || '').replace(/\n/g, ' '), CAP.title); if (!r.par && !title) return no('title'); if (r.par && !body && !r.media) return no('empty');
      if (body !== r.body || title !== r.title) { if (this.one('SELECT COUNT(*) AS n FROM old WHERE item = ?', r.id).n >= 50) return no('enough', 429); this.q('INSERT INTO old VALUES (?,?,?,?)', r.id, r.ed || r.ts, r.title, r.body); this.q('UPDATE items SET title = ?, body = ?, ed = ? WHERE id = ?', title, body, now, r.id); this.memo.clear(); }
      return say({ item: this.shape([this.row(r.id)], me)[0] });
    }
    if (op === 'erase') { if (!r || r.who !== me.id || r.st === 'gone') return no('denied', 403); if (r.st === 'off') return no('denied', 403); await this.blank(r, 'gone'); if (r.par) this.q('UPDATE items SET n = MAX(0, n - 1) WHERE id = ?', r.root); return say({ ok: 1 }); }
    if (op === 'report') {
      if (!r || r.st !== 'ok') return no('gone', 404); if (r.who === me.id) return no('own', 403); const why = clean(d.why, 300); if (!why) return no('why');
      if (!(await this.gate('w' + me.id, 'r', 30))) return no('enough', 429);
      this.q('INSERT INTO reports VALUES (?,?,?,?) ON CONFLICT (item, who) DO UPDATE SET why = excluded.why', r.id, me.id, why, now);
      const n = this.one('SELECT COUNT(*) AS n FROM reports WHERE item = ?', r.id).n; if (!r.clear && n >= FLAGS && !r.role) { await this.blank(r, 'flag', n + ' people reported it'); this.note('', 'flag', r.name, r.id, n + ' reports'); }
      return say({ ok: 1 });
    }
    if (op === 'recall') {
      const t = this.one('SELECT * FROM who WHERE name = ?', clean(d.name, 30)); if (!t || t.role !== 1) return no('gone', 404); if (!this.old(me)) return no('young', 403);
      this.q('INSERT INTO recall VALUES (?,?,?) ON CONFLICT (whom, who) DO UPDATE SET v = excluded.v', t.id, me.id, d.v ? 1 : 0); const c = this.tally(t.id, me);
      if (c.out + c.stay >= 10 && c.out > c.stay) { this.q('UPDATE who SET role = 0 WHERE id = ?', t.id); this.q('DELETE FROM recall WHERE whom = ?', t.id); this.note('', 'recalled', t.name, 0, `${c.out} to ${c.stay}`); this.q("INSERT INTO inbox (who, item, root, kind, by, ts) VALUES (?, 0, 0, 'recalled', '', ?)", t.id, now); return say({ gone: 1 }); }
      return say({ recall: c });
    }

    /* moderators */
    if (op !== 'mod') return no('not_found', 404); if (!me.role) return no('denied', 403);
    const act = String(d.act || ''), why = clean(d.why, 300), W = d.name ? this.one('SELECT * FROM who WHERE name = ?', clean(d.name, 30)) : null;
    const hear = (id, item, root, kind) => { if (id !== me.id) this.q('INSERT INTO inbox (who, item, root, kind, by, ts) VALUES (?,?,?,?,?,?)', id, item, root, kind, '', now); };
    if (['remove', 'pic', 'ban'].includes(act) && !why) return no('why');
    if (['remove', 'restore', 'show', 'trustshow', 'pic', 'fine', 'pin', 'unpin', 'lock', 'unlock'].includes(act)) {
      if (!r || r.st === 'gone') return no('gone', 404); if (r.role > me.role && r.who !== me.id) return no('denied', 403);
      if (act === 'remove') { await this.blank(r, 'off', why); this.note(me.name, 'removed', r.name, r.id, why); hear(r.who, r.id, r.root, 'removed'); }
      if (act === 'restore' || act === 'fine') { const was = r.st; this.q("UPDATE items SET st = 'ok', why = '', clear = 1 WHERE id = ?", r.id); if (was !== 'ok') { const o = this.one('SELECT role, trust FROM who WHERE id = ?', r.who); await this.pics(r, o.role || o.trust || act === 'restore' ? 'show' : 'hide'); this.note(me.name, 'restored', r.name, r.id, why); hear(r.who, r.id, r.root, 'restored'); } this.q('DELETE FROM reports WHERE item = ?', r.id); this.memo.clear(); }
      if (act === 'show' || act === 'trustshow') { if (r.st !== 'ok') return no('gone', 409); await this.pics(r, 'show'); if (act === 'trustshow') this.q('UPDATE who SET trust = 1 WHERE id = ?', r.who); this.memo.clear(); hear(r.who, r.id, r.root, 'shown'); this.tell({ k: 'g', id: r.id, root: r.root }); }
      if (act === 'pic') { await this.pics(r, 'kill'); this.note(me.name, 'picture', r.name, r.id, why); hear(r.who, r.id, r.root, 'picture'); this.tell({ k: 'g', id: r.id, root: r.root }); }
      if (/pin|lock/.test(act)) { if (r.par) return no('gone', 409); this.q(`UPDATE items SET ${act.replace('un', '')} = ? WHERE id = ?`, act.startsWith('un') ? 0 : 1, r.id); this.note(me.name, act, r.name, r.id, why); }
      return say({ item: this.shape([this.row(r.id)], me)[0], queue: this.queueN() });
    }
    if (!W) return no('gone', 404); if (W.role >= me.role) return no('denied', 403);
    if (act === 'ban') { this.q('UPDATE who SET ban = 1, trust = 0, role = 0 WHERE id = ?', W.id); if (d.wipe) for (const x of this.q("SELECT i.*, w.name, w.role FROM items i JOIN who w ON w.id = i.who WHERE i.who = ? AND i.st IN ('ok', 'flag')", W.id)) await this.blank(x, 'off', why); this.note(me.name, 'banned', W.name, 0, why); }
    else if (act === 'unban') { this.q('UPDATE who SET ban = 0 WHERE id = ?', W.id); this.note(me.name, 'unbanned', W.name, 0, why); }
    else if (act === 'trust' || act === 'untrust') this.q('UPDATE who SET trust = ? WHERE id = ?', act === 'trust' ? 1 : 0, W.id);
    else if ((act === 'make' || act === 'unmake') && me.role === 2) { this.q('UPDATE who SET role = ?, trust = 1 WHERE id = ?', act === 'make' ? 1 : 0, W.id); this.q('DELETE FROM recall WHERE whom = ?', W.id); this.note(me.name, act, W.name, 0, why); if (act === 'make') hear(W.id, 0, 0, 'mod'); }
    else return no('denied', 403);
    this.memo.clear(); return say({ ok: 1 });
  }
  old(w) { return Date.now() - w.made > 7 * DAY && !!this.one("SELECT id FROM items WHERE who = ? AND st = 'ok' LIMIT 1", w.id); }
  tally(id, me) { const c = this.one('SELECT COALESCE(SUM(v), 0) AS o, COUNT(*) AS n FROM recall WHERE whom = ?', id), m = me && this.one('SELECT v FROM recall WHERE whom = ? AND who = ?', id, me.id); return { out: c.o, stay: c.n - c.o, need: 10, may: !!me && !me.ban && this.old(me), ...(m ? { mine: m.v } : 0) }; }
  webSocketMessage() {}
  webSocketClose(ws) { try { ws.close(); } catch (e) {} }
  async alarm() {
    this.q('DELETE FROM gate WHERE day < ?', new Date().toISOString().slice(0, 10));
    this.q("DELETE FROM media WHERE st = 'up' AND ts < ?", Date.now() - DAY); this.q('DELETE FROM inbox WHERE ts < ?', Date.now() - 90 * DAY);   // the media boxes clear themselves
    if (this.one('SELECT 1 AS x FROM gate LIMIT 1') || this.one("SELECT 1 AS x FROM media WHERE st = 'up' LIMIT 1")) await this.state.storage.setAlarm(Date.now() + DAY);
  }
}

/* one picture or one video */
export class MassMedia {
  constructor(state) { this.state = state; this.sql = state.storage.sql; }
  q(s, ...a) { return this.sql.exec(s, ...a).toArray(); }
  has() { return this.q("SELECT name FROM sqlite_master WHERE name = 'c'").length > 0; }
  get(k) { const r = this.q('SELECT v FROM meta WHERE k = ?', k)[0]; return r ? r.v : null; }
  set(k, v) { this.q('INSERT INTO meta VALUES (?, ?) ON CONFLICT (k) DO UPDATE SET v = excluded.v', k, String(v)); }
  piece(n) { const r = this.q('SELECT b FROM c WHERE n = ?', n)[0]; return r ? new Uint8Array(r.b) : null; }
  async fetch(request) {
    const u = new URL(request.url), op = u.pathname.slice(1);
    if (op === 'make') { const d = await request.json(); this.q('CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)'); this.q('CREATE TABLE IF NOT EXISTS c (n INTEGER PRIMARY KEY, b BLOB)'); for (const k of ['size', 'type', 'ticket']) this.set(k, d[k]); await this.state.storage.setAlarm(Date.now() + DAY); return say({ ok: 1 }); }
    if (!this.has()) return no('gone', 404);
    if (op === 'kill') { await this.state.storage.deleteAlarm(); await this.state.storage.deleteAll(); return say({ ok: 1 }); }
    const size = +this.get('size'), type = this.get('type'), all = Math.ceil(size / CHUNK), want = (n) => n === all - 1 ? size - n * CHUNK : CHUNK;
    if (op === 'put') {
      if (!this.get('ticket') || request.headers.get('x-ticket') !== this.get('ticket')) return no('denied', 403); const n = +u.searchParams.get('n'), b = await request.arrayBuffer();
      if (n >= all || b.byteLength !== want(n)) return no('size', 413); this.q('INSERT INTO c VALUES (?, ?) ON CONFLICT (n) DO UPDATE SET b = excluded.b', n, b); return say({ ok: 1 });
    }
    if (op === 'check') { if (this.q('SELECT COUNT(*) AS n FROM c')[0].n !== all) return no('part', 409); if (!real(type, this.piece(0))) return no('type', 415); this.set('ticket', ''); return say({ ok: 1 }); }
    if (op === 'set') { const d = await request.json(); if (d.keep) await this.state.storage.deleteAlarm(); this.set('pub', d.pub ? 1 : 0); return say({ ok: 1 }); }
    if (op !== 'get') return no('not_found', 404);
    const pub = this.get('pub') === '1'; if (!pub && request.headers.get('x-may') !== '1') return no('held', 403);
    const h = { 'content-type': type, 'accept-ranges': 'bytes', 'cache-control': pub ? 'public, max-age=3600' : 'no-store', 'x-content-type-options': 'nosniff', 'content-security-policy': "default-src 'none'; sandbox", 'cross-origin-resource-policy': 'same-origin', 'x-robots-tag': 'noindex', 'content-disposition': 'inline' };
    const m = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('range') || '');
    if (m && (m[1] || m[2])) {
      let a = m[1] ? +m[1] : Math.max(0, size - +m[2]), z = m[1] && m[2] ? Math.min(+m[2], size - 1) : size - 1; if (a >= size || a > z) return new Response(null, { status: 416, headers: { ...h, 'content-range': 'bytes */' + size } });
      z = Math.min(z, (Math.floor(a / CHUNK) + 2) * CHUNK - 1);   // two pieces at a time; the player asks for the rest
      const out = new Uint8Array(z - a + 1); for (let n = Math.floor(a / CHUNK); n * CHUNK <= z; n++) { const p = this.piece(n), s = n * CHUNK, f = Math.max(a, s), t = Math.min(z + 1, s + p.length); out.set(p.subarray(f - s, t - s), f - a); }
      return new Response(request.method === 'HEAD' ? null : out, { status: 206, headers: { ...h, 'content-range': `bytes ${a}-${z}/${size}`, 'content-length': String(out.length) } });
    }
    if (request.method === 'HEAD') return new Response(null, { headers: { ...h, 'content-length': String(size) } });
    if (all === 1) return new Response(this.piece(0), { headers: h });
    let n = 0; return new Response(new ReadableStream({ pull: (c) => { if (n >= all) return c.close(); const p = this.piece(n++); if (p) c.enqueue(p); else c.close(); } }), { headers: h });
  }
  async alarm() { await this.state.storage.deleteAll(); }   // an upload nobody posted
}
function real(type, b) {   // what the first bytes say it is
  const s = String.fromCharCode(...b.subarray(0, 16)); switch (type) { case 'image/jpeg': return b[0] === 255 && b[1] === 216 && b[2] === 255; case 'image/png': return s.startsWith('\x89PNG\r\n\x1a\n'); case 'image/webp': return s.startsWith('RIFF') && s.slice(8, 12) === 'WEBP'; case 'image/gif': return s.startsWith('GIF8');
    case 'video/webm': return b[0] === 0x1a && b[1] === 0x45 && b[2] === 0xdf && b[3] === 0xa3; default: return s.slice(4, 8) === 'ftyp' || ['moov', 'mdat', 'wide', 'free'].includes(s.slice(4, 8)); }
}
