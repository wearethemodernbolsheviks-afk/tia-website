// The five pictures Mass is made of, as clouds of points: a star in its rings, a nebula with two lobes, a black hole, a ball of hoops, a horn torus.
// The same clouds make the small icons, the big moving picture and the app's icon. A point is x, y, z, light (0 to 1), colour.
export const COL = ['237,230,220', '255,178,62', '169,196,207', '255,48,56'], TAU = 6.283185307;
const rnd = (s) => { let a = s | 0; return () => { a = a + 0x6d2b79f5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
const ball = (r, i, n) => { const y = 1 - 2 * (i + .5) / n, q = Math.sqrt(1 - y * y), a = i * 2.39996; return [Math.cos(a) * q * r, y * r, Math.sin(a) * q * r]; };
const MAKE = {
  star(n, R, small) {   // a sun, and rings of beads round it
    const P = [], k = Math.floor(n * (small ? .42 : .4)), rings = small ? 3 : 9;
    for (let i = 0; i < k; i++) { const p = ball(.44, i, k); P.push([...p, .55 + .45 * R(), 1]); }
    let tot = 0; for (let r = 0; r < rings; r++) tot += .6 + .4 * r / Math.max(1, rings - 1);
    for (let r = 0; r < rings; r++) { const q = .6 + .4 * r / Math.max(1, rings - 1), m = Math.floor((n - k) * q / tot); for (let i = 0; i < m; i++) { const a = (i + r * .37) / m * TAU; P.push([Math.cos(a) * q, 0, Math.sin(a) * q, .55 + .45 * R(), r % 3 === 1 ? 1 : 0]); } }
    return P;
  },
  nebula(n, R, small) {   // two bowls, mouth away from mouth, and the jets between them
    const P = [], j = Math.floor(n * .16);
    for (let i = 0; i < n - j; i++) { const s = i % 2 ? 1 : -1, rim = R() < (small ? .55 : .4), q = rim ? .56 + .08 * R() : .06 + .56 * Math.sqrt(R()), a = R() * TAU, y = .14 + .52 * Math.pow(q / .62, 1.7); P.push([Math.cos(a) * q + s * .1, -s * y, Math.sin(a) * q, rim ? .7 + .3 * R() : (small ? .4 : .18) + .4 * R(), R() < .35 ? 0 : 2]); }
    for (let i = 0; i < j; i++) { const u = R(), s = i % 2 ? 1 : -1, w = .02 + .05 * u; P.push([(R() - .5) * w * 2 + s * .1 * u, -s * u, (R() - .5) * w * 2, 1 - .7 * u, 0]); }
    return P;
  },
  hole(n, R, small) {   // the disc, thick at the inner edge, and the ring of light bent over the top (kept facing you: colour + 10)
    const P = [], k = Math.floor(n * (small ? .34 : .22));
    for (let i = 0; i < n - k; i++) { const q = .5 + .5 * Math.pow(R(), 1.7), a = R() * TAU; P.push([Math.cos(a) * q, (R() - .5) * .03, Math.sin(a) * q, 1.15 - q * .85 + .1 * R(), q < .62 ? 1 : 0]); }
    for (let i = 0; i < k; i++) { const a = i / k * TAU, q = .385 + (R() * R()) * .10; P.push([Math.cos(a) * q, Math.sin(a) * q, 0, .55 + .45 * R(), R() < .5 ? 11 : 10]); }
    return P;
  },
  hoops(n, R, small) {   // hoops of a ball, each its own way round, with a smaller ball inside
    const P = [], N = small ? [[0, 1, 0], [1, .55, .2], [-1, .55, .2]] : [[0, 1, 0], [1, .55, .2], [-1, .55, .2], [.15, .5, 1], [-.2, .5, -1], [1, 0, .5]], hoop = (v, r, m, w, c) => {
      const l = Math.hypot(...v), [a, b, d] = v.map((x) => x / l), t = Math.abs(b) > .9 ? [1, 0, 0] : [0, 1, 0]; let e = [b * t[2] - d * t[1], d * t[0] - a * t[2], a * t[1] - b * t[0]]; const q = Math.hypot(...e); e = e.map((x) => x / q); const f = [b * e[2] - d * e[1], d * e[0] - a * e[2], a * e[1] - b * e[0]];
      for (let i = 0; i < m; i++) { const s = i / m * TAU, o = w ? (i % 3 - 1) * w : 0, z = Math.sqrt(1 - o * o) * r; P.push([(e[0] * Math.cos(s) + f[0] * Math.sin(s)) * z + a * o * r, (e[1] * Math.cos(s) + f[1] * Math.sin(s)) * z + b * o * r, (e[2] * Math.cos(s) + f[2] * Math.sin(s)) * z + d * o * r, w && i % 3 === 1 ? .35 : .9, c]); } };
    const out = small ? .76 : .72, m = Math.floor(n * out / N.length); N.forEach((v) => hoop(v, .96, m, small ? 0 : .055, 0)); const k = Math.floor((n - m * N.length) / 2); hoop([.3, 1, .4], .46, k, 0, 1); hoop([1, .2, -.3], .46, k, 0, 1); return P;
  },
  torus(n, R, small) {   // an apple-shaped shell that turns in on itself, with a light where the two funnels meet
    const P = [], k = Math.floor(n * .16);
    for (let i = 0; i < n - k; i++) { const lines = small ? 5 : 11, hoop = R() < (small ? .75 : .45), v = hoop ? Math.floor(R() * lines) / lines * TAU + (small ? .31 : .14) : R() * TAU, a = R() * TAU, q = .5 + .48 * Math.cos(v); P.push([Math.cos(a) * q, Math.sin(v) * .78, Math.sin(a) * q, hoop ? .85 : (small ? .45 : .28) + .3 * R(), Math.cos(v) < -.3 ? 0 : 2]); }
    for (let i = 0; i < k; i++) { const p = ball(1, i, k), u = Math.pow(R(), 1.6) * .34; P.push([p[0] * u, p[1] * u, p[2] * u, 1 - u * 1.6, i % 3 ? 0 : 1]); }
    return P;
  },
};
const memo = {};
export function cloud(kind, n) { const k = kind + n; return memo[k] || (memo[k] = MAKE[kind](n, rnd(kind.length * 977 + 5), n < 700)); }
export const POSE = { star: [.42, -.5], nebula: [.34, -.24], hole: [.17, -.1], hoops: [.3, .1], torus: [.36, 0] };   // how far it leans towards you, and sideways

/* draws one cloud: g, where, how big, how far it has turned, the size of a dot. dim: 0 to 1 */
export function paint(g, kind, n, cx, cy, R, turn, dot, dim, near) {
  const P = cloud(kind, n), [tx, tz] = POSE[kind], ct = Math.cos(turn), st = Math.sin(turn), cx_ = Math.cos(tx), sx = Math.sin(tx), cz = Math.cos(tz), sz = Math.sin(tz), B = {};
  for (const p of P) {
    let x, y, z, c = p[4]; if (c > 9) { c -= 10; x = p[0]; y = p[1]; z = p[1] < 0 ? -.01 : .01; if (kind === 'hole' && p[1] > .12 && near !== false) continue; }
    else { const X = p[0] * ct - p[2] * st, Z = p[0] * st + p[2] * ct; y = p[1] * cx_ + Z * sx; z = Z * cx_ - p[1] * sx; x = X; const a = x * cz - y * sz; y = x * sz + y * cz; x = a; if (kind === 'hole' && z < 0 && x * x + y * y < .145) continue; if (kind === 'star' && z < 0 && Math.hypot(p[0], p[2]) > .5 && x * x + y * y < .19) continue; }
    const l = p[3] * (z < 0 ? .5 : 1) * (dim == null ? 1 : dim), b = c * 4 + (l > .75 ? 3 : l > .5 ? 2 : l > .28 ? 1 : 0); (B[b] || (B[b] = [])).push(cx + x * R, cy + y * R);
  }
  const h = dot / 2; for (const b in B) { g.fillStyle = 'rgba(' + COL[b >> 2] + ',' + [.22, .45, .72, 1][b & 3] + ')'; const L = B[b]; for (let i = 0; i < L.length; i += 2) g.fillRect(L[i] - h, L[i + 1] - h, dot, dot); }
}
/* a small still one on a canvas of its own */
export function icon(c, kind, turn, size) { const s = size || c.clientWidth || 44, d = Math.min(3, window.devicePixelRatio || 1); if (c.width !== Math.round(s * d)) c.width = c.height = Math.round(s * d); const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, s, s); paint(g, kind, s < 60 ? 260 : 620, s / 2, s / 2, s * (kind === 'nebula' ? .5 : .47), turn || .6, s < 60 ? 1.6 : 1.5); }
