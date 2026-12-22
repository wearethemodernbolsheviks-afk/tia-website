// A stand-alone relay for Council rooms. One file, no packages: needs Node 22.13 or newer.
//   node relay.mjs            listens on port 8790, keeps its data in ./relay-data
//   PORT=9000 DATA=/srv/relay node relay.mjs
// Put it behind anything that gives it an https address (Caddy, nginx, a tunnel), then propose that address in your room.
// It stores sealed blobs and nothing else: no names, no messages, no addresses, no log of requests.
import http from 'node:http';
import { createHash } from 'node:crypto';
import { DatabaseSync } from 'node:sqlite';
import { mkdirSync, readdirSync, rmSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { LaneStore, LIM, CORS, parse, tokenOf, reply } from '../../worker/rooms.js';

const PORT = +process.env.PORT || 8790, DATA = process.env.DATA || './relay-data';
mkdirSync(DATA, { recursive: true, mode: 0o700 });
const open = new Map(), live = new Map();
function lane(id, make) {
  let o = open.get(id); if (o) return o;
  const f = join(DATA, id + '.db'); if (!make && !existsSync(f)) return null;
  const db = new DatabaseSync(f);
  const sql = { exec: (q, ...a) => { const s = db.prepare(q), r = /^\s*SELECT/i.test(q) ? s.all(...a) : (s.run(...a), []); return { toArray: () => r }; } };
  o = { db, store: new LaneStore(sql) }; open.set(id, o); return o;
}
async function send(res, r) { res.writeHead(r.status, Object.fromEntries(r.headers)); res.end(Buffer.from(await r.arrayBuffer())); }
const srv = http.createServer(async (req, res) => {
  try {
    if (req.method === 'OPTIONS') { res.writeHead(204, CORS); return res.end(); }
    const url = new URL(req.url, 'http://x'), p = parse(url.pathname);
    if (url.pathname === '/') { res.writeHead(200, { 'content-type': 'text/plain' }); return res.end('Council rooms relay\n'); }
    if (!p) return send(res, reply({ error: 'not_found' }, 404));
    const parts = []; let n = 0; for await (const c of req) { n += c.length; if (n > LIM.blob) { await send(res, reply({ error: 'size' }, 413)); return req.destroy(); } parts.push(c); }
    const L = lane(p.id, p.op === 'open' && req.method === 'POST'); if (!L) return send(res, reply({ error: 'no_lane' }, 404));
    const tok = tokenOf({ headers: { get: (k) => req.headers[k] || '' } });
    if (p.op === 'open' && req.method === 'POST') return send(res, await L.store.open(tok));
    if (!(await L.store.allowed(tok))) return send(res, reply({ error: 'denied' }, 403));
    if (p.op === 'put' && req.method === 'POST') { const r = await L.store.put(new Uint8Array(Buffer.concat(parts))); if (r.ok) tell(p.id, JSON.stringify({ s: (await r.clone().json()).seq })); return send(res, r); }
    if (p.op === 'get') return send(res, L.store.get(Math.max(0, +url.searchParams.get('after') || 0)));
    return send(res, reply({ error: 'method' }, 405));
  } catch (e) { try { await send(res, reply({ error: 'server' }, 500)); } catch (x) {} }
});
// the smallest WebSocket that will do: the relay only ever says "there is something new"
function tell(id, s) { const b = Buffer.from(s), f = Buffer.concat([Buffer.from([0x81, b.length]), b]); for (const k of live.get(id) || []) k.write(f); }
srv.on('upgrade', async (req, sock) => {
  const no = () => { sock.end('HTTP/1.1 403 Forbidden\r\n\r\n'); }; sock.on('error', () => {});
  try {
    const p = parse(new URL(req.url, 'http://x').pathname), L = p && p.op === 'live' && lane(p.id), tok = tokenOf({ headers: { get: (k) => req.headers[k] || '' } });
    if (!L || !(await L.store.allowed(tok))) return no();
    const set = live.get(p.id) || new Set(); if (set.size >= 200) return no(); live.set(p.id, set); set.add(sock);
    sock.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Protocol: tia-room\r\nSec-WebSocket-Accept: ' + createHash('sha1').update(req.headers['sec-websocket-key'] + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64') + '\r\n\r\n');
    const ping = setInterval(() => sock.write(Buffer.from([0x89, 0])), 30000), end = () => { clearInterval(ping); set.delete(sock); if (!set.size) live.delete(p.id); };
    sock.on('data', (d) => { if ((d[0] & 15) === 8) sock.end(); }); sock.on('close', end); sock.on('end', () => sock.end());
  } catch (e) { no(); }
});
setInterval(() => { for (const f of readdirSync(DATA)) if (/^[0-9a-f]{32}\.db$/.test(f)) { const id = f.slice(0, 32), L = lane(id); if (L.store.sweep(Date.now())) { L.db.close(); open.delete(id); rmSync(join(DATA, f), { force: true }); } } }, 6 * 36e5).unref();
srv.listen(PORT, () => console.log('Relay listening on port ' + PORT));
