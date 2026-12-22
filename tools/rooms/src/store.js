/* What is kept on the device: every room and message sealed with one device key. Without a passphrase that key sits in the
   browser's own key store, marked so that no script can read it out. With one, it is locked away by the passphrase. */
const te = new TextEncoder(), td = new TextDecoder(), ITER = 600000;
let db, key = null;
const req = (r) => new Promise((ok, no) => { r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
const finished = (t) => new Promise((ok, no) => { t.oncomplete = () => ok(); t.onerror = t.onabort = () => no(t.error); });
export async function openDb() {
  const r = indexedDB.open('tia-rooms', 1);
  r.onupgradeneeded = () => { const d = r.result; d.createObjectStore('vault'); d.createObjectStore('rooms'); d.createObjectStore('msgs').createIndex('room', 'room'); };
  db = await req(r); db.onversionchange = () => db.close();
  if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
  const v = await req(db.transaction('vault').objectStore('vault').get('v'));
  if (v && v.key) key = v.key;
  if (!v) { key = await crypto.subtle.generateKey({ name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']); const t = db.transaction('vault', 'readwrite'); t.objectStore('vault').put({ key }, 'v'); await finished(t); }
  return !v || v.key ? 'open' : 'locked';
}
async function kek(pass, salt, iter) { const k = await crypto.subtle.importKey('raw', te.encode(pass.normalize('NFKC')), 'PBKDF2', false, ['deriveKey']); return crypto.subtle.deriveKey({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: iter }, k, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']); }
export async function unlock(pass) {
  const v = await req(db.transaction('vault').objectStore('vault').get('v'));
  try { const raw = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: v.iv }, await kek(pass, v.salt, v.iter), v.w); key = await crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['encrypt', 'decrypt']); return true; } catch (e) { return false; }
}
const seal = async (o, k) => { const iv = crypto.getRandomValues(new Uint8Array(12)); return { iv, c: await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, k || key, te.encode(JSON.stringify(o))) }; };
const unseal = async (x) => JSON.parse(td.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: x.iv }, key, x.c)));
export async function save(rec, msgs, drop) {
  const r = await seal(rec), ms = await Promise.all(msgs.map(async (m) => [rec.id + ':' + m.id, { ...(await seal(m)), room: rec.id }]));
  const t = db.transaction(['rooms', 'msgs'], 'readwrite', { durability: 'strict' }); t.objectStore('rooms').put(r, rec.id); const s = t.objectStore('msgs');
  for (const [k, v] of ms) s.put(v, k); for (const d of drop) s.delete(rec.id + ':' + d); await finished(t);
}
export async function all() {
  const t = db.transaction(['rooms', 'msgs']), [rs, ms] = await Promise.all([req(t.objectStore('rooms').getAll()), req(t.objectStore('msgs').getAll())]), out = [], by = {};
  for (const m of ms) { try { (by[m.room] = by[m.room] || []).push(await unseal(m)); } catch (e) {} }
  for (const r of rs) { try { const rec = await unseal(r); out.push([rec, (by[rec.id] || []).sort((a, b) => a.n - b.n)]); } catch (e) {} } return out;
}
export async function forget(id) { const t = db.transaction(['rooms', 'msgs'], 'readwrite'); t.objectStore('rooms').delete(id); const s = t.objectStore('msgs'); for (const k of await req(s.index('room').getAllKeys(id))) s.delete(k); await finished(t); }
/* Changing the passphrase makes a new device key and seals everything again under it. '' takes the passphrase off. */
export async function setPass(pass) {
  const every = await all(), raw = crypto.getRandomValues(new Uint8Array(32)), nk = await crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['encrypt', 'decrypt']); let v = { key: nk };
  if (pass) { const salt = crypto.getRandomValues(new Uint8Array(16)), iv = crypto.getRandomValues(new Uint8Array(12)); v = { salt, iv, iter: ITER, w: await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, await kek(pass, salt, ITER), raw) }; }
  raw.fill(0); const R = [], Q = [];
  for (const [rec, ms] of every) { R.push([rec.id, await seal(rec, nk)]); for (const m of ms) Q.push([rec.id + ':' + m.id, { ...(await seal(m, nk)), room: rec.id }]); }
  const t = db.transaction(['vault', 'rooms', 'msgs'], 'readwrite'); t.objectStore('vault').put(v, 'v'); for (const [k, x] of R) t.objectStore('rooms').put(x, k); for (const [k, x] of Q) t.objectStore('msgs').put(x, k); await finished(t); key = nk;
}
export const hasPass = async () => !(await req(db.transaction('vault').objectStore('vault').get('v'))).key;
export async function burn() { key = null; db.close(); await new Promise((ok) => { const r = indexedDB.deleteDatabase('tia-rooms'); r.onsuccess = r.onerror = r.onblocked = ok; }); if (self.caches) for (const n of await caches.keys()) { const c = await caches.open(n); for (const q of await c.keys()) if (new URL(q.url).pathname.startsWith('/rooms/')) await c.delete(q); } }
