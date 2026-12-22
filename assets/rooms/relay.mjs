// Council rooms relay, Technical Invariance Authority. MIT. Needs Node 22.13 or newer:  node relay.mjs

// relay.mjs
import http from "node:http";
import { createHash } from "node:crypto";
import { DatabaseSync } from "node:sqlite";
import { mkdirSync, readdirSync, rmSync, existsSync } from "node:fs";
import { join } from "node:path";

// ../../worker/rooms.js
var LIM = { blob: 720 * 1024, lane: 60 * 1024 * 1024, rows: 4e4, keepMs: 30 * 864e5, idleMs: 60 * 864e5, page: 3 * 1024 * 1024 };
var CORS = { "access-control-allow-origin": "*", "access-control-allow-methods": "GET, POST, OPTIONS", "access-control-allow-headers": "authorization, content-type", "access-control-max-age": "86400" };
var reply = (o, status) => new Response(o == null ? null : JSON.stringify(o), { status: status || 200, headers: { ...CORS, "content-type": "application/json", "cache-control": "no-store", "x-robots-tag": "noindex", "referrer-policy": "no-referrer" } });
async function sha(b) {
  const d = await crypto.subtle.digest("SHA-256", typeof b === "string" ? new TextEncoder().encode(b) : b);
  return [...new Uint8Array(d)].map((x) => x.toString(16).padStart(2, "0")).join("");
}
function parse(pathname) {
  const m = /^\/api\/room\/([0-9a-f]{32})\/(open|put|get|live)$/.exec(pathname);
  return m ? { id: m[1], op: m[2] } : null;
}
function tokenOf(request) {
  const a = /^Bearer ([A-Za-z0-9_-]{43})$/.exec(request.headers.get("authorization") || "");
  if (a) return a[1];
  const p = (request.headers.get("sec-websocket-protocol") || "").split(",").map((s) => s.trim());
  return p[0] === "tia-room" && /^[A-Za-z0-9_-]{43}$/.test(p[1] || "") ? p[1] : "";
}
var b64 = (u) => {
  let s = "";
  for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768));
  return btoa(s);
};
var LaneStore = class {
  /* sql.exec(query, ...args).toArray(), as Durable Objects give it */
  constructor(sql) {
    this.sql = sql;
    sql.exec("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)");
    sql.exec("CREATE TABLE IF NOT EXISTS log (seq INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER, h TEXT UNIQUE, b BLOB, n INTEGER)");
  }
  q(s, ...a) {
    return this.sql.exec(s, ...a).toArray();
  }
  meta(k) {
    const r = this.q("SELECT v FROM meta WHERE k = ?", k);
    return r.length ? r[0].v : null;
  }
  set(k, v) {
    this.q("INSERT INTO meta VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v", k, String(v));
  }
  async allowed(token) {
    const t = this.meta("t");
    return !!t && !!token && t === await sha("lane|" + token);
  }
  async open(token) {
    if (!token) return reply({ error: "token" }, 401);
    if (this.meta("t")) return await this.allowed(token) ? reply({ ok: true }) : reply({ error: "denied" }, 403);
    this.set("t", await sha("lane|" + token));
    this.set("g", (await sha(crypto.getRandomValues(new Uint8Array(16)))).slice(0, 12));
    this.set("used", Date.now());
    return reply({ ok: true, made: true }, 201);
  }
  async put(buf) {
    const u = new Uint8Array(buf);
    if (!u.length || u.length > LIM.blob) return reply({ error: "size" }, 413);
    const h = await sha(u), old = this.q("SELECT seq, ts FROM log WHERE h = ?", h)[0];
    if (old) return reply({ seq: old.seq, ts: old.ts });
    const c = this.q("SELECT COUNT(*) AS c, COALESCE(SUM(n), 0) AS n FROM log")[0];
    if (c.c >= LIM.rows || c.n + u.length > LIM.lane) return reply({ error: "full" }, 507);
    const ts = Math.max(Date.now(), (+this.meta("last") || 0) + 1);
    this.set("last", ts);
    this.set("used", ts);
    this.q("INSERT INTO log (ts, h, b, n) VALUES (?, ?, ?, ?)", ts, h, u, u.length);
    return reply({ seq: this.q("SELECT seq FROM log WHERE h = ?", h)[0].seq, ts });
  }
  get(after) {
    const r = this.q("SELECT MIN(seq) AS a FROM log")[0], s = this.q("SELECT seq FROM sqlite_sequence WHERE name = 'log'")[0], last = s ? s.seq : 0;
    const items = [];
    let size = 0, more = false;
    for (const x of this.q("SELECT seq, ts, n FROM log WHERE seq > ? ORDER BY seq LIMIT 200", after)) {
      if (size && size + x.n > LIM.page) {
        more = true;
        break;
      }
      size += x.n;
      const b = this.q("SELECT b FROM log WHERE seq = ?", x.seq)[0].b;
      items.push([x.seq, x.ts, b64(b instanceof Uint8Array ? b : new Uint8Array(b))]);
    }
    if (items.length === 200) more = true;
    return reply({ gen: this.meta("g"), min: r.a || last + 1, last, items, more });
  }
  sweep(now) {
    this.q("DELETE FROM log WHERE ts < ?", now - LIM.keepMs);
    return now - (+this.meta("used") || 0) > LIM.idleMs;
  }
};

// relay.mjs
var PORT = +process.env.PORT || 8790;
var DATA = process.env.DATA || "./relay-data";
mkdirSync(DATA, { recursive: true, mode: 448 });
var open = /* @__PURE__ */ new Map();
var live = /* @__PURE__ */ new Map();
function lane(id, make) {
  let o = open.get(id);
  if (o) return o;
  const f = join(DATA, id + ".db");
  if (!make && !existsSync(f)) return null;
  const db = new DatabaseSync(f);
  const sql = { exec: (q, ...a) => {
    const s = db.prepare(q), r = /^\s*SELECT/i.test(q) ? s.all(...a) : (s.run(...a), []);
    return { toArray: () => r };
  } };
  o = { db, store: new LaneStore(sql) };
  open.set(id, o);
  return o;
}
async function send(res, r) {
  res.writeHead(r.status, Object.fromEntries(r.headers));
  res.end(Buffer.from(await r.arrayBuffer()));
}
var srv = http.createServer(async (req, res) => {
  try {
    if (req.method === "OPTIONS") {
      res.writeHead(204, CORS);
      return res.end();
    }
    const url = new URL(req.url, "http://x"), p = parse(url.pathname);
    if (url.pathname === "/") {
      res.writeHead(200, { "content-type": "text/plain" });
      return res.end("Council rooms relay\n");
    }
    if (!p) return send(res, reply({ error: "not_found" }, 404));
    const parts = [];
    let n = 0;
    for await (const c of req) {
      n += c.length;
      if (n > LIM.blob) {
        await send(res, reply({ error: "size" }, 413));
        return req.destroy();
      }
      parts.push(c);
    }
    const L = lane(p.id, p.op === "open" && req.method === "POST");
    if (!L) return send(res, reply({ error: "no_lane" }, 404));
    const tok = tokenOf({ headers: { get: (k) => req.headers[k] || "" } });
    if (p.op === "open" && req.method === "POST") return send(res, await L.store.open(tok));
    if (!await L.store.allowed(tok)) return send(res, reply({ error: "denied" }, 403));
    if (p.op === "put" && req.method === "POST") {
      const r = await L.store.put(new Uint8Array(Buffer.concat(parts)));
      if (r.ok) tell(p.id, JSON.stringify({ s: (await r.clone().json()).seq }));
      return send(res, r);
    }
    if (p.op === "get") return send(res, L.store.get(Math.max(0, +url.searchParams.get("after") || 0)));
    return send(res, reply({ error: "method" }, 405));
  } catch (e) {
    try {
      await send(res, reply({ error: "server" }, 500));
    } catch (x) {
    }
  }
});
function tell(id, s) {
  const b = Buffer.from(s), f = Buffer.concat([Buffer.from([129, b.length]), b]);
  for (const k of live.get(id) || []) k.write(f);
}
srv.on("upgrade", async (req, sock) => {
  const no = () => {
    sock.end("HTTP/1.1 403 Forbidden\r\n\r\n");
  };
  sock.on("error", () => {
  });
  try {
    const p = parse(new URL(req.url, "http://x").pathname), L = p && p.op === "live" && lane(p.id), tok = tokenOf({ headers: { get: (k) => req.headers[k] || "" } });
    if (!L || !await L.store.allowed(tok)) return no();
    const set = live.get(p.id) || /* @__PURE__ */ new Set();
    if (set.size >= 200) return no();
    live.set(p.id, set);
    set.add(sock);
    sock.write("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Protocol: tia-room\r\nSec-WebSocket-Accept: " + createHash("sha1").update(req.headers["sec-websocket-key"] + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest("base64") + "\r\n\r\n");
    const ping = setInterval(() => sock.write(Buffer.from([137, 0])), 3e4), end = () => {
      clearInterval(ping);
      set.delete(sock);
      if (!set.size) live.delete(p.id);
    };
    sock.on("data", (d) => {
      if ((d[0] & 15) === 8) sock.end();
    });
    sock.on("close", end);
    sock.on("end", () => sock.end());
  } catch (e) {
    no();
  }
});
setInterval(() => {
  for (const f of readdirSync(DATA)) if (/^[0-9a-f]{32}\.db$/.test(f)) {
    const id = f.slice(0, 32), L = lane(id);
    if (L.store.sweep(Date.now())) {
      L.db.close();
      open.delete(id);
      rmSync(join(DATA, f), { force: true });
    }
  }
}, 6 * 36e5).unref();
srv.listen(PORT, () => console.log("Relay listening on port " + PORT));
