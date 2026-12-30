// The part that carries: the signed list, the pieces kept in this browser, and passing them between browsers.
import { joinRoom, scale, defaultRelayUrls } from '@trystero-p2p/nostr'; import { verifyAsync } from '@noble/ed25519';
export const KEY = '__KEY__', ROOM = 'tia-carry-1';
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join(''), bin = (s) => Uint8Array.from(s.match(/../g), (x) => parseInt(x, 16)), sha = async (b) => hex(await crypto.subtle.digest('SHA-256', b));
export const genuine = async (L) => { try { return !!L && L.key === KEY && Number.isInteger(L.time) && typeof L.items === 'string' && L.items.length < 4e6 && await verifyAsync(bin(L.sig), new TextEncoder().encode(`tia-carry-1\n${L.time}\n${L.items}`), bin(KEY)); } catch (e) { return false; } };
/* what this browser keeps */
let db = null; const mem = new Map();
const open = () => new Promise((ok) => { try { const r = indexedDB.open('tia-carry', 1); r.onupgradeneeded = () => { r.result.createObjectStore('b'); r.result.createObjectStore('m'); }; r.onsuccess = () => ok(r.result); r.onerror = () => ok(null); r.onblocked = () => ok(null); } catch (e) { ok(null); } });
const tx = (s, mode, f) => new Promise((ok, no) => { if (!db) return ok(undefined); const t = db.transaction(s, mode), q = f(t.objectStore(s)); t.oncomplete = () => ok(q && q.result); t.onerror = t.onabort = () => no(t.error || new Error('full')); });
export const S = { list: null, items: [], pieces: [], size: new Map(), have: new Set(), peers: new Map(), on: false, got: { site: 0, peers: 0 }, sent: 0, full: false, site: true };
const say = () => dispatchEvent(new Event('carry'));
async function take(L, save) { if (S.list && L.time <= S.list.time || !await genuine(L)) return false; S.list = L; S.items = JSON.parse(L.items); S.pieces = S.items.flatMap((x) => x.p.map((p) => p[0])); S.size = new Map(S.items.flatMap((x) => x.p)); if (save) await tx('m', 'readwrite', (s) => s.put(L, 'list')).catch(() => {}); const ok = new Set(S.pieces); for (const h of [...S.have]) if (!ok.has(h)) { S.have.delete(h); tx('b', 'readwrite', (s) => s.delete(h)).catch(() => {}); } say(); hello(); return true; }
const inside = (h) => document.getElementById('b-' + h);                                            // the rescue file has the pieces written into it
export async function piece(h) {
  if (mem.has(h)) return mem.get(h); const e = inside(h); if (e) { const s = atob(e.textContent.trim()), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; }
  const b = await tx('b', 'readonly', (s) => s.get(h)).catch(() => null); return b ? new Uint8Array(b) : null;
}
async function put(h, b, from) { if (!S.size.has(h) || b.byteLength !== S.size.get(h) || await sha(b) !== h) return false; if (S.have.has(h)) return true; if (db) { try { await tx('b', 'readwrite', (s) => s.put(b.slice().buffer, h)); } catch (e) { S.full = true; mem.set(h, b); } } else mem.set(h, b); S.have.add(h); S.got[from] += b.byteLength; tell(); say(); return true; }
export async function start() {
  db = await open(); const kept = await tx('m', 'readonly', (s) => s.get('list')).catch(() => null), ks = (await tx('b', 'readonly', (s) => s.getAllKeys()).catch(() => null)) || [], own = document.getElementById('list');
  ks.forEach((k) => S.have.add(k)); document.querySelectorAll('script[id^="b-"]').forEach((e) => S.have.add(e.id.slice(2)));
  if (own) await take(JSON.parse(own.textContent), false); if (kept) await take(kept, false);
  if (location.protocol.startsWith('http')) { try { const r = await fetch('/carry/list.json', { cache: 'no-cache' }); await take(await r.json(), true); } catch (e) { S.site = false; } } else S.site = false; say();
}
/* one text, put back together. Pieces come from here, then from whoever is connected, then from the site */
export async function text(x) { const bs = []; for (const [h] of x.p) { let b = await piece(h); if (!b) { await fetchOne(h); b = await piece(h); } if (!b) return null; if (await sha(b) !== h) return null; bs.push(b); } return new Response(new Blob(bs).stream().pipeThrough(new DecompressionStream('gzip'))).text(); }
/* ---- meeting and passing on ---- */
let room = null, hi, get, news; const asked = new Map();
const bits = () => { const u = new Uint8Array(Math.ceil(S.pieces.length / 8)); S.pieces.forEach((h, i) => { if (S.have.has(h)) u[i >> 3] |= 1 << (i & 7); }); return hex(u); };
const me = () => ({ t: S.list ? S.list.time : 0, b: bits(), c: colour }); let colour = 0, timer = 0;
const hello = (to) => { if (room) hi.send(me(), to ? { target: to } : undefined).catch(() => {}); }, tell = () => { clearTimeout(timer); timer = setTimeout(() => hello(), 400); };
export const holds = (p, h) => { const i = S.pieces.indexOf(h); return p.t === S.list.time && !!(parseInt(p.b.slice((i >> 3) * 2, (i >> 3) * 2 + 2) || '0', 16) >> (i & 7) & 1); };
export function meet() {
  if (room) return; try { colour = Number(localStorage.getItem('tia-carry-c')) || 0; if (!colour) { colour = 1 + Math.floor(Math.random() * 1e6); localStorage.setItem('tia-carry-c', colour); } } catch (e) { colour = 1 + Math.floor(Math.random() * 1e6); }
  let urls = ['wss://invariancetech.info/api/meet', ...[...defaultRelayUrls].sort((a, b) => (sum(a) - sum(b))).slice(0, 9)]; if (/^(localhost|127\.0\.0\.1)$/.test(location.hostname) || globalThis.TIA_MEET) urls = [globalThis.TIA_MEET || `ws://${location.host}/api/meet`];
  room = joinRoom({ appId: 'invariancetech.info', use: [scale({ maxDirectPeers: 10 })], relayConfig: { urls, redundancy: urls.length } }, ROOM);
  hi = room.makeAction('hi'); news = room.makeAction('list'); get = room.makeAction('get', { kind: 'request' });
  get.onRequest(async (h) => { if (typeof h !== 'string' || !S.have.has(h)) return new Uint8Array(0); const b = await piece(h); if (b) { S.sent += b.byteLength; say(); } return b || new Uint8Array(0); });
  news.onMessage((L) => take(L, true));
  hi.onMessage((m, { peerId, userId }) => { const id = peerId || userId; if (!m || typeof m.b !== 'string' || m.b.length > 4000) return; S.peers.set(id, { t: Number(m.t) || 0, b: m.b, c: Number(m.c) || 1 }); if (S.list && m.t < S.list.time) news.send(S.list, { target: id }).catch(() => {}); say(); });
  room.onPeerJoin(({ peerId }) => { hello(peerId); }); room.onPeerLeave(({ peerId }) => { S.peers.delete(peerId); say(); });
}
const sum = (s) => [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7);
export function part() { if (room) { room.leave(); room = null; S.peers.clear(); say(); } }
async function fetchOne(h) {
  const from = [...S.peers].filter(([, p]) => holds(p, h)).sort(() => Math.random() - .5);
  for (const [id] of from.slice(0, 3)) { try { const b = new Uint8Array(await get.request(h, { target: id, timeoutMs: 25000 })); if (b.byteLength && await put(h, b, 'peers')) return true; } catch (e) {} }
  if (S.site) { try { const r = await fetch('/carry/b/' + h); if (r.ok && await put(h, new Uint8Array(await r.arrayBuffer()), 'site')) return true; } catch (e) {} } return false;
}
/* the rarest pieces first, so that what only one person has gets a second home soonest */
export async function carry() {
  if (S.on) return; S.on = true; meet(); say(); if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {}); const dead = new Map();
  const work = async () => { while (S.on) { const now = Date.now(), t = S.pieces.filter((h) => !S.have.has(h) && !asked.has(h) && (dead.get(h) || 0) < now).map((h) => [[...S.peers.values()].filter((p) => holds(p, h)).length + Math.random(), h]).sort((a, b) => a[0] - b[0])[0]; if (!t) { await new Promise((r) => setTimeout(r, 1500)); continue; } asked.set(t[1], 1); if (!await fetchOne(t[1])) dead.set(t[1], now + 20000); asked.delete(t[1]); } };
  work(); work(); work(); work();
}
export const rest = () => { S.on = false; say(); };
export async function drop() { rest(); S.have.clear(); mem.clear(); document.querySelectorAll('script[id^="b-"]').forEach((e) => S.have.add(e.id.slice(2))); await tx('b', 'readwrite', (s) => s.clear()).catch(() => {}); tell(); say(); }
export const copies = (h) => [...S.peers.values()].filter((p) => holds(p, h)).length + (S.have.has(h) ? 1 : 0);
/* the rescue file: this page, the list and every piece we have, in one document that opens without a site */
export async function rescue(progress) {
  const own = document.getElementById('shell');
  const html = own ? new TextDecoder().decode(Uint8Array.from(atob(own.textContent.trim()), (c) => c.charCodeAt(0))) : await (await fetch('/carry/rescue.html')).text(), out = []; const mark = '<!--PIE' + 'CES-->', at = html.indexOf(mark), a = html.slice(0, at), b = html.slice(at + mark.length);
  const b64 = (u) => { let s = ''; for (let i = 0; i < u.length; i += 24576) s += btoa(String.fromCharCode.apply(null, u.subarray(i, i + 24576))); return s; }; out.push(a, `<script type="application/json" id="list">${JSON.stringify(S.list).replace(/</g, '\\u003c')}</` + 'script>', `<script type="text/plain" id="shell">${b64(new TextEncoder().encode(html))}</` + 'script>');
  let n = 0; for (const h of S.pieces) { let u = await piece(h); if (!u) { await fetchOne(h); u = await piece(h); } if (u) { out.push(`<script type="text/plain" id="b-${h}">${b64(u)}</` + 'script>'); n++; } progress(n / S.pieces.length); } out.push(b); return { blob: new Blob(out, { type: 'text/html' }), n };
}
