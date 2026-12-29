/* A vote that can be checked but not traced: a linkable ring signature over ristretto255 (Liu, Wei and Wong, 2004), with
   noble-curves doing the arithmetic. A signature proves "somebody on this roll wrote this" and gives out one number, the tag,
   which comes out the same if the same person votes twice in the same ballot. It says nothing about which person that is. */
import { ristretto255, ristretto255_hasher } from '../../rooms/node_modules/@noble/curves/ed25519.js'; import { sha512 } from '../../rooms/node_modules/@noble/hashes/sha2.js';
const P = ristretto255.Point, G = P.BASE, F = P.Fn, te = new TextEncoder();
export const hex = (u) => [...u].map((x) => x.toString(16).padStart(2, '0')).join('');
export const unhex = (h) => { if (typeof h !== 'string' || h.length % 2 || !/^[0-9a-f]*$/.test(h)) throw new Error('hex'); return Uint8Array.from(h.match(/../g) || [], (x) => parseInt(x, 16)); };
const cat = (...a) => { const o = new Uint8Array(a.reduce((n, x) => n + x.length, 0)); let i = 0; for (const x of a) { o.set(x, i); i += x.length; } return o; };
/* every part goes in with its length, so no two different lists of parts can look alike */
const H = (label, ...parts) => { const p = [te.encode(label), ...parts].flatMap((x) => { const n = new Uint8Array(4); new DataView(n.buffer).setUint32(0, x.length); return [n, x]; }); const d = sha512(cat(...p)); let n = 0n; for (let i = 63; i >= 0; i--) n = n << 8n | BigInt(d[i]); return F.create(n); };
const num = (h) => { const u = unhex(h); if (u.length !== 32) throw new Error('scalar'); const n = F.fromBytes(u); return n; }, out = (n) => hex(F.toBytes(n)), pt = (h) => { const p = P.fromHex(h); if (p.is0()) throw new Error('point'); return p; };
const some = () => { for (;;) { const n = H('random', crypto.getRandomValues(new Uint8Array(64))); if (n !== 0n) return n; } };
const mul = (p, n) => (n === 0n ? P.ZERO : p.multiply(n)), fast = (p, n) => (n === 0n ? P.ZERO : p.multiplyUnsafe(n));
export const makeKey = () => { const x = some(); return { x: out(x), k: G.multiply(x).toHex() }; };
export const pubOf = (x) => G.multiply(num(x)).toHex();
const base = (ctx) => ristretto255_hasher.hashToCurve(te.encode(ctx), { DST: 'tia-ballot-1' });

/* an ordinary signature, for the roll and for asking to be on it */
export function sign(x, msg) { const n = num(x), r = some(), R = G.multiply(r), c = H('sign', R.toBytes(), G.multiply(n).toBytes(), te.encode(msg)); return R.toHex() + out(F.add(r, F.mul(c, n))); }
export function check(k, msg, sig) { try { const A = pt(k), R = pt(sig.slice(0, 64)), s = num(sig.slice(64)); return G.multiply(s).equals(R.add(mul(A, H('sign', R.toBytes(), A.toBytes(), te.encode(msg))))); } catch (e) { return false; } }

/* the ring. keys: the whole roll, in its order; ctx: this ballot; msg: what is being voted */
export function vote(x, keys, ctx, msg) {
  const n = keys.length, X = num(x), Y = keys.map(pt), me = keys.indexOf(G.multiply(X).toHex()); if (me < 0) throw new Error('not on the roll');
  const h = base(ctx), T = h.multiply(X), head = [te.encode(ctx), te.encode(keys.join()), T.toBytes(), te.encode(msg)], step = (a, b) => H('ring', ...head, a.toBytes(), b.toBytes());
  const u = some(), c = new Array(n), s = new Array(n); c[(me + 1) % n] = step(G.multiply(u), h.multiply(u));
  for (let k = 1; k < n; k++) { const i = (me + k) % n; s[i] = some(); c[(i + 1) % n] = step(G.multiply(s[i]).add(mul(Y[i], c[i])), h.multiply(s[i]).add(mul(T, c[i]))); }
  s[me] = F.sub(u, F.mul(X, c[me])); return { t: T.toHex(), c: out(c[0]), s: s.map(out).join('') };
}
export function verify(sig, keys, ctx, msg) {
  try {
    const n = keys.length; if (!n || sig.s.length !== n * 64) return false; const T = pt(sig.t), h = base(ctx), head = [te.encode(ctx), te.encode(keys.join()), T.toBytes(), te.encode(msg)], c0 = num(sig.c); let c = c0;
    for (let i = 0; i < n; i++) { const s = num(sig.s.slice(i * 64, i * 64 + 64)); c = H('ring', ...head, G.multiplyUnsafe(s).add(fast(pt(keys[i]), c)).toBytes(), fast(h, s).add(fast(T, c)).toBytes()); }
    return c === c0;
  } catch (e) { return false; }
}
