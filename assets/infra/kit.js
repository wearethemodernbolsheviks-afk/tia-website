// Modelling kit for /atlas/infrastructure/: everything is in metres, y is up, ground is y = 0.
// A Builder collects triangles per material, so each finished building is a handful of meshes.
const Kit = (() => {
  const T = THREE, PI = Math.PI, cache = new Map();

  // ---------- plan shapes: arrays of [x, z] or [x, z, y] ----------
  const circ = (r, n = 48, rz = r) => Array.from({ length: n }, (_, i) => [Math.cos(i / n * 2 * PI) * r, Math.sin(i / n * 2 * PI) * rz]);
  const rect = (w, d) => [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]];
  const cham = (w, d, c, cz = c) => { const x = w / 2, z = d / 2; return [[-x + c, -z], [x - c, -z], [x, -z + cz], [x, z - cz], [x - c, z], [-x + c, z], [-x, z - cz], [-x, -z + cz]]; };
  const rrect = (w, d, r, n = 5) => {
    const o = [];
    [[1, -1, -90], [1, 1, 0], [-1, 1, 90], [-1, -1, 180]].forEach(([sx, sz, a]) => {
      for (let i = 0; i <= n; i++) { const t = (a + 90 * i / n) * PI / 180; o.push([sx * (w / 2 - r) + Math.cos(t) * r, sz * (d / 2 - r) + Math.sin(t) * r]); }
    });
    return o;
  };
  const polar = (f, n) => Array.from({ length: n }, (_, i) => { const a = i / n * 2 * PI, r = f(a); return [Math.cos(a) * r, Math.sin(a) * r]; });
  const xf = (p, { s = 1, sx = s, sz = s, r = 0, x = 0, z = 0 }) => p.map(([a, b, y]) => {
    a *= sx; b *= sz; const c = Math.cos(r), k = Math.sin(r), q = [a * c - b * k + x, a * k + b * c + z]; if (y !== undefined) q.push(y); return q;
  });
  const area = p => p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0) / 2;
  const offset = (p, d) => {
    const n = p.length, sg = area(p) > 0 ? 1 : -1;
    return p.map((b, i) => {
      const a = p[(i + n - 1) % n], c = p[(i + 1) % n];
      let ax = b[1] - a[1], az = a[0] - b[0], bx = c[1] - b[1], bz = b[0] - c[0];
      const la = Math.hypot(ax, az) || 1, lb = Math.hypot(bx, bz) || 1; ax /= la; az /= la; bx /= lb; bz /= lb;
      const k = Math.max(1 + ax * bx + az * bz, .35), q = [b[0] + sg * d * (ax + bx) / k, b[1] + sg * d * (az + bz) / k];
      if (b[2] !== undefined) q.push(b[2]); return q;
    });
  };
  const steps = (f, y0, y1, n) => Array.from({ length: n + 1 }, (_, i) => { const y = y0 + (y1 - y0) * i / n; return { y, p: f(y, i / n) }; });
  const mix = (a, b, t) => a + (b - a) * t;

  // ---------- materials ----------
  const mat = (color, rough = .75, metal = 0, o = {}) => {
    const k = color + rough + metal + JSON.stringify(o);
    if (!cache.has(k)) { const m = new T.MeshStandardMaterial({ color, roughness: rough, metalness: metal, ...o }); m.color.convertSRGBToLinear(); m.name = 'solid ' + color; cache.set(k, m); }
    return cache.get(k);
  };
  const shade = (hex, k) => { const c = new T.Color(hex); c.multiplyScalar(k); return '#' + c.getHexString(); };
  // Facade: an 8 x 8 tile of window bays. h = floor height, w = bay width,
  // s = spandrel share of the floor, m = mullion share of the bay.
  const fac = (g, f, o = {}) => {
    const { h = 4, w = 3, s = .25, m = .12, gm = .75, gr = .14, fr = .6, fm = .15, v = .22, lit = .32 } = o, k = 'F' + g + f + [h, w, s, m, gm, gr, fr, fm, v, lit];
    if (cache.has(k)) return cache.get(k);
    const S = 512, C = 64, mk = () => { const c = document.createElement('canvas'); c.width = c.height = S; return c; };
    const a = mk(), b = mk(), e = mk(), A = a.getContext('2d'), B = b.getContext('2d'), E = e.getContext('2d');
    const orm = (r, mt) => `rgb(0,${Math.round(r * 255)},${Math.round(mt * 255)})`;
    let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    A.fillStyle = f; A.fillRect(0, 0, S, S); B.fillStyle = orm(fr, fm); B.fillRect(0, 0, S, S); E.fillStyle = '#000'; E.fillRect(0, 0, S, S);
    for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
      const px = x * C + m * C / 2, py = y * C + s * C / 2, pw = C * (1 - m), ph = C * (1 - s);
      A.fillStyle = shade(g, 1 - v / 2 + rnd() * v); A.fillRect(px, py, pw, ph);
      B.fillStyle = orm(gr + rnd() * .05, gm); B.fillRect(px, py, pw, ph);
      if (rnd() < lit) { E.fillStyle = rnd() < .7 ? '#ffc47a' : '#ffe6c0'; E.globalAlpha = .45 + rnd() * .55; E.fillRect(px, py, pw, ph); E.globalAlpha = 1; }
    }
    const tx = (c, srgb) => { const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; if (srgb) t.encoding = T.sRGBEncoding; return t; };
    const t2 = tx(b), M = new T.MeshStandardMaterial({ map: tx(a, 1), roughnessMap: t2, metalnessMap: t2, roughness: 1, metalness: 1, emissive: 0xffffff, emissiveMap: tx(e, 1), emissiveIntensity: 0 });
    M.name = 'facade ' + g; M.userData = { h, w, facade: true }; cache.set(k, M); return M;
  };

  class Builder {
    constructor(hi) { this.hi = hi; this.buf = new Map(); this.m = [new T.Matrix4()]; }
    n(k) { return this.hi ? k : Math.max(12, Math.round(k * .45)); }
    // run fn with everything moved to (x, y, z) and turned by ry
    at(x, z, ry, fn, y = 0, s = 1) {
      const q = new T.Matrix4().makeRotationY(ry).scale(new T.Vector3(s, s, s)).setPosition(x, y, z);
      this.m.push(this.m[this.m.length - 1].clone().multiply(q)); fn(this); this.m.pop(); return this;
    }
    sink(M) { if (!this.buf.has(M)) this.buf.set(M, { p: [], n: [], u: [] }); return this.buf.get(M); }
    tri(M, a, b, c, na, nb, nc, ua = [0, 0], ub = [0, 0], uc = [0, 0]) {
      const S = this.sink(M), m = this.m[this.m.length - 1], v = new T.Vector3();
      if (!na) { na = nb = nc = new T.Vector3().crossVectors(new T.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), new T.Vector3(c[0] - a[0], c[1] - a[1], c[2] - a[2])).normalize().toArray(); }
      for (const q of [a, b, c]) { v.set(...q).applyMatrix4(m); S.p.push(v.x, v.y, v.z); }
      for (const q of [na, nb || na, nc || na]) { v.set(...q).transformDirection(m); S.n.push(v.x, v.y, v.z); }
      S.u.push(...ua, ...ub, ...uc);
    }
    quad(M, a, b, c, d, u) { const [p, q, r, s] = u || [[0, 0], [0, 0], [0, 0], [0, 0]]; this.tri(M, a, b, c, null, null, null, p, q, r); this.tri(M, a, c, d, null, null, null, p, r, s); }
    // quad with facade UVs, counter-clockwise seen from outside
    pane(M, a, b, c, d) {
      const l = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]), D = M.userData, W = D.w ? Math.max(1, Math.round(l(a, b) / D.w)) / 8 : 0, H = D.h ? l(b, c) / D.h / 8 : 0;
      this.quad(M, a, b, c, d, [[0, 0], [W, 0], [W, H], [0, H]]);
    }
    // skin a stack of plan sections. Points may carry their own height as a third number.
    loft(secs, M, o = {}) {
      const { cap = true, bottom = false, capM = M.userData.facade ? Kit.P.roof : M, crease = .8 } = o;
      if (area(secs[0].p) < 0) secs = secs.map(s => ({ y: s.y, p: [...s.p].reverse() }));
      const n = secs[0].p.length, R = secs.length, P = secs.map(s => s.p.map(q => [q[0], q[2] ?? s.y, q[1]]));
      const D = M.userData, w = D.w || 4, h = D.h || 4, us = [0];
      for (let i = 0; i < n; i++) {
        let L = 0; for (const s of secs) { const a = s.p[i], b = s.p[(i + 1) % n]; L = Math.max(L, Math.hypot(a[0] - b[0], a[1] - b[1])); }
        us.push(L > w * 2.5 ? Math.ceil(us[i] - .01) + Math.round(L / w) : us[i] + L / w);
      }
      const N = []; // face normals
      for (let r = 0; r < R - 1; r++) { N[r] = []; for (let i = 0; i < n; i++) { const a = P[r][i], b = P[r][(i + 1) % n], c = P[r + 1][(i + 1) % n], d = P[r + 1][i];
        const e = new T.Vector3(c[0] - a[0], c[1] - a[1], c[2] - a[2]), f = new T.Vector3(d[0] - b[0], d[1] - b[1], d[2] - b[2]); N[r][i] = f.cross(e).normalize(); if (!isFinite(N[r][i].x) || N[r][i].lengthSq() < .5) N[r][i].set(0, 1, 0); } }
      const vn = (r, i, rr, ii) => { const base = N[r][i], s = new T.Vector3(); for (const a of new Set([r, Math.min(Math.max(rr, 0), R - 2)])) for (const b of [i, (ii + n) % n]) if (N[a][b].dot(base) > crease) s.add(N[a][b]); return s.normalize().toArray(); };
      for (let r = 0; r < R - 1; r++) for (let i = 0; i < n; i++) {
        const j = (i + 1) % n, a = P[r][i], b = P[r][j], c = P[r + 1][j], d = P[r + 1][i];
        const u0 = us[i] / 8, u1 = us[i + 1] / 8, v = q => q[1] / h / 8;
        const na = vn(r, i, r - 1, i - 1), nb = vn(r, i, r - 1, i + 1), nc = vn(r, i, r + 1, i + 1), nd = vn(r, i, r + 1, i - 1);
        this.tri(M, a, d, c, na, nd, nc, [u0, v(a)], [u0, v(d)], [u1, v(c)]); this.tri(M, a, c, b, na, nc, nb, [u0, v(a)], [u1, v(c)], [u1, v(b)]);
      }
      const lid = (p, up, m) => { const t = T.ShapeUtils.triangulateShape(p.map(q => new T.Vector2(q[0], q[2])), []); for (const [a, b, c] of t) up ? this.tri(m, p[a], p[c], p[b]) : this.tri(m, p[a], p[b], p[c]); };
      if (cap) lid(P[R - 1], true, capM); if (bottom) lid(P[0], false, capM);
      if (o.led) this.ledges(secs, o.led, o.lo || .3, o.lh || .5, o.lm || Kit.P.white, o.l0, o.l1, o.lall);
      if (o.fin) this.fins(secs, o.fin, o.fd || .5, o.fw || .25, o.fm || Kit.P.white, o.fall);
      return this;
    }
    ext(p, y0, y1, M, o) { return this.loft([{ y: y0, p }, { y: y1, p }], M, o); }
    static sec(secs, y) { let i = 0; while (i < secs.length - 2 && secs[i + 1].y < y) i++; const a = secs[i], b = secs[i + 1], t = Math.min(1, Math.max(0, (y - a.y) / (b.y - a.y || 1))); return a.p.map((q, k) => [mix(q[0], b.p[k][0], t), mix(q[1], b.p[k][1], t)]); }
    // projecting band at a height
    band(p, y, out, h, M) {
      if (area(p) < 0) p = [...p].reverse(); const q = offset(p, out), n = p.length;
      for (let i = 0; i < n; i++) { const j = (i + 1) % n, a = q[i], b = q[j], c = p[i], d = p[j];
        this.quad(M, [a[0], y, a[1]], [a[0], y + h, a[1]], [b[0], y + h, b[1]], [b[0], y, b[1]]);
        this.quad(M, [a[0], y + h, a[1]], [c[0], y + h, c[1]], [d[0], y + h, d[1]], [b[0], y + h, b[1]]);
        this.quad(M, [a[0], y, a[1]], [b[0], y, b[1]], [d[0], y, d[1]], [c[0], y, c[1]]); }
    }
    ledges(secs, every, out, h, M, y0, y1, all) {
      if (!this.hi && !all) return; y0 ??= secs[0].y + every; y1 ??= secs[secs.length - 1].y;
      for (let y = y0; y <= y1 - h + .01; y += every) this.band(Builder.sec(secs, y), y, out, h, M);
    }
    // vertical fins that follow the skin
    fins(secs, gap, depth, width, M, all) {
      if (!this.hi && !all) return; if (area(secs[0].p) < 0) secs = secs.map(s => ({ y: s.y, p: [...s.p].reverse() }));
      const n = secs[0].p.length, B0 = secs[0].p; let run = 0;
      for (let i = 0; i < n; i++) {
        const j = (i + 1) % n, L = Math.hypot(B0[j][0] - B0[i][0], B0[j][1] - B0[i][1]); let ts = [];
        if (L > gap * 1.5) { const k = Math.round(L / gap); for (let q = 0; q < k; q++) ts.push(q / k); run = 0; } else { if (run <= 0) { ts = [0]; run += gap; } run -= L; }
        for (const t of ts) for (let r = 0; r < secs.length - 1; r++) {
          const f = s => { const a = s.p[i], b = s.p[j], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1; return { x: mix(a[0], b[0], t), z: mix(a[1], b[1], t), y: a[2] ?? s.y, tx: dx / l, tz: dz / l }; };
          const a = f(secs[r]), b = f(secs[r + 1]), c = (q, s, d) => [q.x + q.tx * s * width / 2 + q.tz * d * depth, q.y, q.z + q.tz * s * width / 2 - q.tx * d * depth];
          this.quad(M, c(a, -1, 1), c(b, -1, 1), c(b, 1, 1), c(a, 1, 1)); this.quad(M, c(a, -1, 0), c(b, -1, 0), c(b, -1, 1), c(a, -1, 1)); this.quad(M, c(a, 1, 1), c(b, 1, 1), c(b, 1, 0), c(a, 1, 0));
          if (r === secs.length - 2) this.quad(M, c(b, -1, 1), c(b, -1, 0), c(b, 1, 0), c(b, 1, 1));
        }
      }
    }
    // diagonal lattice wrapped round a loft: nu points per ring, nv rings
    lattice(secs, nu, nv, w, M, out = .15, horiz = 0) {
      const y0 = secs[0].y, y1 = secs[secs.length - 1].y, ring = [];
      for (let j = 0; j <= nv; j++) { const y = mix(y0, y1, j / nv), p = offset(Builder.sec(secs, y), out), L = [0]; p.forEach((q, i) => { const r = p[(i + 1) % p.length]; L.push(L[i] + Math.hypot(r[0] - q[0], r[1] - q[1])); });
        ring.push(Array.from({ length: nu }, (_, k) => { const s = ((k + (j % 2) / 2) / nu % 1) * L[p.length]; let i = 0; while (L[i + 1] < s) i++; const t = (s - L[i]) / (L[i + 1] - L[i] || 1), a = p[i], b = p[(i + 1) % p.length]; return [mix(a[0], b[0], t), y, mix(a[1], b[1], t)]; })); }
      for (let j = 0; j < nv; j++) for (let k = 0; k < nu; k++) { const a = ring[j][k], o = j % 2; this.beam(a, ring[j + 1][(k + o) % nu], w, M); this.beam(a, ring[j + 1][(k + o + nu - 1) % nu], w, M); if (horiz) this.beam(a, ring[j][(k + 1) % nu], w * horiz, M); }
    }
    beam(a, b, w, M, d = w) {
      const A = new T.Vector3(...a), D = new T.Vector3(...b).sub(A), l = D.length(); if (l < .01) return; D.normalize();
      const X = new T.Vector3().crossVectors(D, Math.abs(D.y) > .95 ? new T.Vector3(0, 0, 1) : new T.Vector3(0, 1, 0)).normalize(), Z = new T.Vector3().crossVectors(X, D);
      const c = (s, t, e) => A.clone().addScaledVector(D, e * l).addScaledVector(X, s * w / 2).addScaledVector(Z, t * d / 2).toArray(), k = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
      for (let i = 0; i < 4; i++) { const p = k[i], q = k[(i + 1) % 4]; this.quad(M, c(...q, 0), c(...p, 0), c(...p, 1), c(...q, 1)); }
      this.quad(M, c(...k[0], 1), c(...k[3], 1), c(...k[2], 1), c(...k[1], 1)); this.quad(M, c(...k[0], 0), c(...k[1], 0), c(...k[2], 0), c(...k[3], 0));
    }
    box(w, h, d, x, y, z, M, o) { return this.ext(xf(rect(w, d), { x, z }), y, y + h, M, { bottom: true, ...o }); }
    cyl(x, z, y0, y1, r0, r1, M, n = 24, o) { n = this.n(n); return this.loft([{ y: y0, p: xf(circ(Math.max(r0, .01), n), { x, z }) }, { y: y1, p: xf(circ(Math.max(r1, .01), n), { x, z }) }], M, { capM: M, ...o }); }
    geo(g, M, x = 0, y = 0, z = 0, fn) {
      g = g.index ? g.toNonIndexed() : g; const p = g.attributes.position, n = g.attributes.normal, q = (a, i, dx, dy, dz) => [a.getX(i) + dx, a.getY(i) + dy, a.getZ(i) + dz];
      for (let i = 0; i < p.count; i += 3) { let v = [0, 1, 2].map(k => q(p, i + k, x, y, z)); if (fn) v = v.map(fn); this.tri(M, ...v, ...(fn ? [] : [0, 1, 2].map(k => q(n, i + k, 0, 0, 0)))); } return this;
    }
    ball(x, y, z, r, M, n = 32) { return this.geo(new T.SphereGeometry(r, this.n(n), Math.round(this.n(n) / 2)), M, x, y, z); }
    // height field over a grid: f(x, z) -> y, or null to leave a hole
    field(w, d, nx, nz, f, M, us = 0) {
      const g = (i, j) => { const x = (i / nx - .5) * w, z = (j / nz - .5) * d, y = f(x, z); return y === null ? null : [x, y, z]; };
      for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const a = g(i, j), b = g(i + 1, j), c = g(i + 1, j + 1), e = g(i, j + 1); if (!a || !b || !c || !e) continue; const u = q => us ? [q[0] / us, q[2] / us] : [0, 0]; this.quad(M, a, e, c, b, [u(a), u(e), u(c), u(b)]); }
    }
    plate(w, d, M = Kit.P.plate, r = 6, x = 0, z = 0) { return this.ext(xf(rrect(w, d, r), { x, z }), -2, 0, M, { capM: M, bottom: true }); }
    lawn(p, y = 0, M = Kit.P.grass) { return this.ext(p, y, y + .35, M, { capM: M }); }
    tree(x, z, h = 9) {
      const j = Math.sin(x * 12.9 + z * 78.2) * .5 + .5; h *= .8 + j * .45;
      this.cyl(x, z, 0, h * .4, h * .035, h * .03, Kit.P.trunk, 12, { cap: false });
      this.geo(new T.IcosahedronGeometry(h * .32, this.hi ? 1 : 0), j > .5 ? Kit.P.leaf : Kit.P.leaf2, x, h * .66, z);
    }
    trees(list, h) { list.forEach(([x, z], i) => (this.hi || i % 3 === 0) && this.tree(x, z, h)); }
    row(x0, z0, x1, z1, n, h) { this.trees(Array.from({ length: n }, (_, i) => [mix(x0, x1, n < 2 ? 0 : i / (n - 1)), mix(z0, z1, n < 2 ? 0 : i / (n - 1))]), h); }
    done() {
      const G = new T.Group();
      for (const [M, s] of this.buf) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(s.p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(s.n, 3)); if (M.userData.facade) g.setAttribute('uv', new T.Float32BufferAttribute(s.u, 2)); const m = new T.Mesh(g, M); m.name = M.name; m.castShadow = m.receiveShadow = true; G.add(m); }
      return G;
    }
  }

  const P = {
    plate: mat('#4a4441', .95), grass: mat('#4c5a3c', .95), leaf: mat('#6f8a4e', .9), leaf2: mat('#86a05c', .9), trunk: mat('#5b4636', .9),
    water: mat('#1f4f66', .12, .35), sea: mat('#0e2a38', .3, .4), roof: mat('#a9a49d', .9), white: mat('#efece4', .55), conc: mat('#b9b2a6', .85), dark: mat('#33373d', .5, .4),
    steel: mat('#c3c9ce', .32, .85), stone: mat('#c9b79c', .85), bronze: mat('#b48d60', .4, .75), wood: mat('#c08f5a', .7), solar: mat('#28344e', .25, .5),
    black: mat('#2e3238', .45, .4), red: mat('#e0232b', .6), brick: mat('#a3553c', .9), glass: mat('#86aabd', .1, .7), granite: mat('#a08d84', .6), sand: mat('#b8905f', .95),
    earth: mat('#8a6448', .95), amber: mat('#e39a2d', .6), orange: mat('#c9501f', .65), asphalt: mat('#2c2b2d', .95)
  };
  const facades = () => [...cache.values()].filter(m => m.userData.facade);
  return { Builder, P, mat, fac, facades, circ, rect, cham, rrect, polar, xf, offset, steps, mix, sec: Builder.sec };
})();
