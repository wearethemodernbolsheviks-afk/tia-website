/* A ballot, as a pure function of its log. Everybody who has the link replays the same log and gets the same result.
   open (what is asked) → join (people put their names down) → roll (the opener shuts the list) → vote (signed by "somebody on the list") → end */
import { sign, check, vote as ringVote, verify, pubOf } from './ring.js';
export const MAX = 100, DAYS = [1, 3, 7, 14];
const te = new TextEncoder(), td = new TextDecoder(), hx = (u) => [...u].map((x) => x.toString(16).padStart(2, '0')).join('');
export const sha = async (s) => hx(new Uint8Array(await crypto.subtle.digest('SHA-256', te.encode(s))));
const KEY = /^[0-9a-f]{64}$/, line = (x, n) => typeof x === 'string' && x === x.trim() && x.length > 0 && x.length <= n;
const openText = (p) => JSON.stringify(['open', p.q, p.o, p.many, p.days, p.k]), rollText = (id, ks) => JSON.stringify(['roll', id, ks]);

export const fresh = (k) => ({ k, id: '', q: '', o: [], many: 0, days: 0, ts: 0, names: {}, roll: null, rid: '', from: 0, till: 0, over: 0, votes: {}, bad: 0 });
export const makeOpen = (x, q, o, many, days) => { const p = { t: 'open', q, o, many, days, k: pubOf(x) }; p.sig = sign(x, openText(p)); return p; };
export const makeJoin = (S, x, n) => { const k = pubOf(x); return { t: 'join', n, k, sig: sign(x, JSON.stringify(['join', S.id, n, k])) }; };
export const makeRoll = (S, x, ks) => ({ t: 'roll', ks, sig: sign(x, rollText(S.id, ks)) });
export const makeEnd = (S, x) => ({ t: 'end', sig: sign(x, JSON.stringify(['end', S.rid])) });
const paper = (v) => JSON.stringify(['vote', v]);
export const makeVote = (S, x, v) => ({ t: 'vote', v, r: ringVote(x, S.roll, S.rid, paper(v)) });
const okPaper = (S, v) => Array.isArray(v) && v.length <= (S.many ? S.o.length : 1) && v.every((k, i) => Number.isInteger(k) && k >= 0 && k < S.o.length && (!i || k > v[i - 1]));

/* Adds one entry. True if it counted. known: signatures this device has checked before, so it need not do it again */
export async function add(S, p, ts, known) {
  if (!p || typeof p !== 'object') return false;
  if (p.t === 'open') {
    if (S.id || p.k !== S.k || !line(p.q, 300) || !Array.isArray(p.o) || p.o.length < 2 || p.o.length > 12 || !p.o.every((x) => line(x, 120)) || (p.many !== 0 && p.many !== 1) || !DAYS.includes(p.days) || !check(p.k, openText(p), p.sig)) return false;
    Object.assign(S, { q: p.q, o: p.o, many: p.many, days: p.days, ts, id: (await sha(openText(p))).slice(0, 32) }); return true;
  }
  if (!S.id) return false;
  if (p.t === 'join') { if (S.roll || S.names[p.k] || !KEY.test(p.k) || !line(p.n, 40) || Object.keys(S.names).length >= 300 || !check(p.k, JSON.stringify(['join', S.id, p.n, p.k]), p.sig)) return false; S.names[p.k] = { n: p.n, ts }; return true; }
  if (p.t === 'roll') {
    if (S.roll || !Array.isArray(p.ks) || p.ks.length < 2 || p.ks.length > MAX || new Set(p.ks).size !== p.ks.length || !p.ks.every((k) => S.names[k]) || !check(S.k, rollText(S.id, p.ks), p.sig)) return false;
    S.roll = p.ks; S.rid = (await sha(rollText(S.id, p.ks))).slice(0, 32); S.from = ts; S.till = ts + S.days * 864e5; return true;
  }
  if (!S.roll) return false;
  if (p.t === 'end') { if (S.over || ts > S.till || !check(S.k, JSON.stringify(['end', S.rid]), p.sig)) return false; S.over = ts; return true; }
  if (p.t === 'vote') {
    if (S.over || ts > S.till || !okPaper(S, p.v) || !p.r || !KEY.test(p.r.t) || S.votes[p.r.t]) return false;
    const mark = known && await sha(S.rid + JSON.stringify([p.v, p.r.t, p.r.c, p.r.s])); if (!(known && known.has(mark))) { if (!verify(p.r, S.roll, S.rid, paper(p.v))) { S.bad++; return false; } if (known) known.add(mark); }
    S.votes[p.r.t] = p.v; return true;
  }
  return false;
}
export const isOver = (S, now) => !!S.roll && (!!S.over || now > S.till || Object.keys(S.votes).length === S.roll.length);
export const count = (S) => { const n = S.o.map(() => 0), V = Object.values(S.votes); for (const v of V) for (const k of v) n[k]++; return { n, all: V.length, blank: V.filter((v) => !v.length).length }; };

/* ---------- the link and the envelope: one secret gives an address, a token and a key. The relay is the one Council rooms uses, and can read none of it ---------- */
const b64 = (u) => btoa(String.fromCharCode(...u)), b64u = (u) => b64(u).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''), un64u = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0));
export const newLink = (k) => b64u(crypto.getRandomValues(new Uint8Array(32))) + b64u(Uint8Array.from(k.match(/../g), (x) => parseInt(x, 16)));
export function readLink(s) { const m = /([A-Za-z0-9_-]{43})([A-Za-z0-9_-]{43})$/.exec(String(s).trim().replace(/^.*#/, '')); return m && m[0].length === String(s).trim().replace(/^.*#/, '').length ? { link: m[0], secret: un64u(m[1]), k: hx(un64u(m[2])) } : null; }
export async function lane(secret) {
  const k = await crypto.subtle.importKey('raw', secret, 'HKDF', false, ['deriveBits']), d = async (info, n) => new Uint8Array(await crypto.subtle.deriveBits({ name: 'HKDF', hash: 'SHA-256', salt: te.encode('tia ballot 1'), info: te.encode(info) }, k, n * 8));
  return { relay: '', id: hx(await d('address', 16)), token: b64u(await d('token', 32)), key: await crypto.subtle.importKey('raw', await d('key', 32), 'AES-GCM', false, ['encrypt', 'decrypt']) };
}
/* Everything is padded to the same few sizes, and a vote is always as big as any other vote */
export async function seal(L, o) { const b = te.encode(JSON.stringify(o)); let n = 1024; while (n < b.length + 4) n *= 2; const p = new Uint8Array(n); new DataView(p.buffer).setUint32(0, b.length); p.set(b, 4); const iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, L.key, p)), u = new Uint8Array(12 + c.length); u.set(iv); u.set(c, 12); return u; }
export async function unseal(L, u) { const p = new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: u.subarray(0, 12) }, L.key, u.subarray(12))); return JSON.parse(td.decode(p.subarray(4, 4 + new DataView(p.buffer).getUint32(0)))); }
