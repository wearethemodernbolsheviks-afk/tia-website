// Buildings in the Americas. Each function receives a Builder and models one headquarters at 1 unit = 1 metre.
const Models = {};
const Shared = {
  // vertical wall round a closed plan, facing out or in
  wall(B, p, y0, y1, M, inward) { const n = p.length; for (let i = 0; i < n; i++) { let a = p[i], b = p[(i + 1) % n]; if (!inward) [a, b] = [b, a]; B.pane(M, [a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y1, b[1]], [a[0], y1, a[1]]); } },
  // flat ring between two plans with matching points
  deck(B, o, q, y, M, y2 = y) { const n = o.length; for (let i = 0; i < n; i++) { const j = (i + 1) % n; B.quad(M, [o[i][0], y, o[i][1]], [q[i][0], y2, q[i][1]], [q[j][0], y2, q[j][1]], [o[j][0], y, o[j][1]]); } },
  annulus(B, ro, ri, y0, y1, M, top, n) { const o = Kit.circ(ro, n), q = Kit.circ(ri, n); Shared.wall(B, o, y0, y1, M); Shared.wall(B, q, y0, y1, M, true); Shared.deck(B, o, q, y1, top); },
  // solid strip following a centre line: pts [x, z], half width hw
  strip(pts, hw) { const L = [], R = []; pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, h = typeof hw === 'function' ? hw(i / (pts.length - 1)) : hw; L.push([p[0] - dz / l * h, p[1] + dx / l * h]); R.push([p[0] + dz / l * h, p[1] - dx / l * h]); }); return [...L, ...R.reverse()]; },
  arc: (r, a0, a1, n) => Array.from({ length: n + 1 }, (_, i) => { const a = a0 + (a1 - a0) * i / n; return [Math.cos(a) * r, Math.sin(a) * r]; }),
  scatter(n, R, keep, seed = 5) { const o = []; let s = seed; const r = () => (s = s * 16807 % 2147483647) / 2147483647; let g = 0; while (o.length < n && g++ < n * 30) { const x = (r() * 2 - 1) * R[0], z = (r() * 2 - 1) * R[1]; if (keep(x, z)) o.push([x, z]); } return o; }
};
{
  const { P, mat, fac, circ, rect, cham, rrect, polar, xf, steps, mix } = Kit, PI = Math.PI, S = Shared;

  Models.apple = B => {
    const n = B.hi ? 180 : 72, G = fac('#5f8796', '#e9ecec', { h: 5.2, w: 5, s: .2, m: .04 });
    B.ext(circ(300, n), -2, 0, P.plate, { capM: P.grass });
    S.annulus(B, 227, 180, 0, 21, G, P.white, n);
    for (let k = 1; k <= 4; k++) { const y = k * 5.2; const a = circ(k === 4 ? 230.5 : 229.5, n), b = circ(226, n), c = circ(k === 4 ? 176 : 177.5, n), d = circ(181, n);
      S.wall(B, a, y - .45, y, P.white); S.deck(B, a, b, y, P.white); S.wall(B, c, y - .45, y, P.white, true); S.deck(B, d, c, y, P.white); }
    S.annulus(B, 224, 207.5, 21, 21.8, P.white, P.solar, n); S.annulus(B, 199.5, 183, 21, 21.8, P.white, P.solar, n);
    for (let i = 0; i < 9; i++) { const a = i / 9 * 2 * PI; B.at(Math.cos(a) * 203.5, Math.sin(a) * 203.5, -a, b => { b.box(47, 1.4, 7, 0, 21, 0, P.white); }); }
    B.lawn(xf(circ(34, 40, 24), { x: 70, z: 40 }), 0, P.water);
    B.ext(circ(172, n), 0, .2, P.grass, { capM: P.grass }); S.annulus(B, 150, 146, 0, .6, P.plate, P.plate, n);
    B.trees(S.scatter(B.hi ? 260 : 120, [165, 165], (x, z) => { const r = Math.hypot(x, z); return r < 160 && Math.abs(r - 148) > 6 && Math.hypot((x - 70) / 38, (z - 40) / 28) > 1; }), 9);
    B.trees(S.scatter(B.hi ? 220 : 90, [290, 290], (x, z) => { const r = Math.hypot(x, z); return r > 242 && r < 292; }, 11), 10);
  };

  Models.amazon = B => {
    B.plate(170, 130); const G = fac('#4d7486', '#c9d2d4', { h: 4.2, w: 1.6, s: .3, m: .16 });
    const slab = (w, d, h, x, z) => B.loft([{ y: 0, p: xf(rect(w, d), { x, z }) }, { y: h, p: xf(rect(w, d), { x, z }) }], G, { led: 4.2, lo: .25, lh: .35, lm: P.steel });
    slab(52, 19, 158, 22, -34); slab(48, 11, 150, 14, -20); slab(20, 32, 142, 46, -30); B.box(30, 5, 14, 22, 158, -34, P.dark); slab(74, 34, 17, 26, -32);
    const g = mat('#9fc4c0', .08, .55), st = P.white;
    [[-34, 26, 16.5, 8], [0, 28, 20, 9], [34, 26, 16.5, 8]].forEach(([x, z, r, y]) => {
      const low = p => [p[0], Math.max(.1, p[1]), p[2]];
      B.geo(new THREE.IcosahedronGeometry(r, B.hi ? 5 : 3), g, x, y, z, low);
      const e = new THREE.EdgesGeometry(new THREE.IcosahedronGeometry(r + .15, 2), 1).attributes.position;
      for (let i = 0; i < e.count; i += 2) { const a = [e.getX(i) + x, e.getY(i) + y, e.getZ(i) + z], b = [e.getX(i + 1) + x, e.getY(i + 1) + y, e.getZ(i + 1) + z]; if (a[1] > 0 || b[1] > 0) B.beam(low(a), low(b), .55, st); }
      B.ext(xf(circ(r * .93, B.n(40)), { x, z }), 0, 1.6, P.conc);
    });
    B.row(-76, 54, 76, 54, 14, 9); B.row(-76, -4, -76, 50, 5, 9); B.trees([[-60, -40], [-50, -30], [-64, -22], [-40, -44]], 10);
  };

  Models.google = B => {
    B.plate(250, 210, P.grass); const W = 190, D = 150, nx = 5, nz = 4, cx = W / nx, cz = D / nz, m = B.hi ? 10 : 5;
    const scale = fac('#8d99a1', '#c9d0d3', { h: 1, w: 1, s: .12, m: .1, gm: .7, gr: .28, v: .35, lit: 0 });
    B.ext(rect(W - 12, D - 12), 0, 11, fac('#6c93a0', '#eceeec', { h: 5.5, w: 4, m: .06 }), { capM: P.white, led: 5.5, lo: 1.2 });
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
      const X = (i + .5) * cx - W / 2, Z = (j + .5) * cz - D / 2, mid = 1 - Math.hypot((i - 2) / 3.2, (j - 1.5) / 2.8) * .45, hi = 18.8 + 18 * mid;
      const f = (x, z) => { const u = Math.abs(x) / (cx / 2), v = Math.abs(z) / (cz / 2), k = Math.max(u, v); return hi - (hi - 9.5) * Math.pow(k, .72) - Math.sin(Math.min(u, v) * PI) * .8 * k; };
      B.at(X, Z, 0, b => {
        b.field(cx * 1.02, cz * 1.02, m, m, f, scale, 16); b.field(cx * 1.02, cz * 1.02, m, m, (x, z) => f(x, z) - .8, P.white);
        // clerestory slit on two sides of each tent, where the scales overlap
        for (const s of [-1, 1]) { const N = 8; for (let q = 0; q < N; q++) { const x0 = (q / N - .5) * cx, x1 = ((q + 1) / N - .5) * cx, z = s * cz * .25; b.beam([x0, f(x0, z) + .25, z], [x1, f(x1, z) + .25, z], .7, P.white); } }
        b.cyl(0, 0, 11, hi - .5, .5, .5, P.white, 10);
      });
    }
    B.trees(S.scatter(B.hi ? 130 : 60, [120, 100], (x, z) => Math.abs(x) > 101 || Math.abs(z) > 81), 9);
  };

  Models.nvidia = B => {
    B.plate(470, 250, P.plate, 10);
    const G = fac('#50676f', '#dfe3e3', { h: 7, w: 4, s: .12, m: .05 }), sky = mat('#2f4a56', .1, .6), a = mat('#e6e7e3', .6), b2 = mat('#d2d5d2', .6);
    const make = (cx, cz, R, h, rot, facets, cut) => B.at(cx, cz, rot, b => {
      // triangle with its corners cut off
      const tri = k => { const o = []; for (let i = 0; i < 3; i++) { const t = i / 3 * 2 * PI, v = [Math.cos(t) * R, Math.sin(t) * R], q = d => { const u = (i + d + 3) % 3 / 3 * 2 * PI; return [mix(v[0], Math.cos(u) * R, cut) * k, mix(v[1], Math.sin(u) * R, cut) * k]; }; o.push(q(-1), q(1)); } return o; };
      b.loft([{ y: 0, p: tri(.86) }, { y: h * .72, p: tri(.93) }], G, { led: 7, lo: .6 });
      const eave = tri(1), inside = (x, z) => { for (let i = 0; i < 6; i++) { const p = eave[i], q = eave[(i + 1) % 6]; if ((q[0] - p[0]) * (z - p[1]) - (q[1] - p[1]) * (x - p[0]) < -1e-3) return 0; } return 1; };
      b.loft([{ y: h * .7, p: eave }, { y: h * .7 + 1.4, p: eave }], P.white, { bottom: true, capM: P.white });
      // roof of folded triangular facets, some of them glazed
      const s = R * 2 / facets, H = s * Math.sqrt(3) / 2, y0 = h * .7 + 1.4, hh = (x, z) => { const d = Math.min(1, (R * .8 - Math.hypot(x, z)) / (R * .5)); return y0 + Math.max(0, d) * (h - y0) * (.8 + .2 * Math.sin(x * .07) * Math.cos(z * .09)); };
      for (let j = -facets; j < facets; j++) for (let i = -facets; i < facets; i++) for (const up of [0, 1]) {
        const v = (p, q) => [(p + q / 2) * s, q * H], t = up ? [v(i, j), v(i, j + 1), v(i + 1, j)] : [v(i + 1, j), v(i, j + 1), v(i + 1, j + 1)];
        if (!t.every(q => inside(...q))) continue; const c = [(t[0][0] + t[1][0] + t[2][0]) / 3, (t[0][1] + t[1][1] + t[2][1]) / 3], Q = t.map(q => [q[0], hh(...q), q[1]]);
        b.tri((i + 2 * j + 40) % 3 ? a : b2, ...Q);
        if ((i + 2 * j + 60) % 4 === (up ? 0 : 1)) { const k = .55; b.tri(sky, ...Q.map(q => [mix(c[0], q[0], k), hh(mix(c[0], q[0], k), mix(c[1], q[2], k)) + .5, mix(c[1], q[2], k)])); }
      }
    });
    make(-116, 14, 122, 20.7, PI / 2, 15, .17); make(116, -10, 108, 18, -PI / 2, 13, .16);
    // solar trellis over the park between the buildings
    for (let i = 0; i < 6; i++) for (let j = 0; j < 9; j++) { const x = -28 + i * 11, z = -88 + j * 22; B.tri(P.solar, [x - 5, 9, z - 8], [x, 9, z + 8], [x + 5, 9, z - 8]); if (i % 2) B.beam([x, 0, z], [x, 9, z], .4, P.white); }
    B.trees(S.scatter(B.hi ? 150 : 60, [228, 118], (x, z) => Math.abs(z) > 104 || (Math.abs(x) < 26 && Math.abs(z) < 90)), 8);
  };

  Models.meta = B => {
    B.plate(520, 190, P.grass, 10); const line = Array.from({ length: 25 }, (_, i) => { const t = i / 24; return [-235 + 470 * t, Math.sin(t * PI * 1.6) * 16 - 6]; });
    const hw = t => 34 + 7 * Math.sin(t * 9) + (t < .04 || t > .96 ? -12 : 0), G = fac('#6d8f9c', '#efefec', { h: 7, w: 3, s: .16, m: .06 }), body = S.strip(line, hw);
    B.ext(body, 0, 1, P.conc); B.ext(xf(body, { s: .97 }), 1, 14, G, { capM: P.grass }); B.band(xf(body, { s: .975 }), 12.6, 1.4, 1.4, P.white);
    const cols = ['#f2f1ee', '#d9583b', '#e3a72f', '#3f7f9f', '#c9ccc9', '#f2f1ee'], r = S.scatter(B.hi ? 46 : 26, [215, 60], (x, z) => { const t = (x + 235) / 470, c = Math.sin(t * PI * 1.6) * 16 - 6; return Math.abs(z - c) > 22; }, 3);
    r.forEach(([x, z], i) => { const t = (x + 235) / 470, c = Math.sin(t * PI * 1.6) * 16 - 6, s = Math.sign(z - c), e = c + s * hw(t); B.at(x, e - s * (i % 3) * 2, Math.sin(i * 5) * .5, b => b.box(9 + i % 4 * 3, 8 + i % 5 * 2.4, 8 + i % 3 * 3, 0, i % 4 === 0 ? 5 : 0, 0, mat(cols[i % 6], .7))); });
    for (let i = 0; i < 9; i++) { const t = (i + .5) / 9, x = -235 + 470 * t, c = Math.sin(t * PI * 1.6) * 16 - 6; B.at(x, c + (i % 2 ? 8 : -8), .3 * i, b => b.box(14, 5, 9, 0, 14, 0, i % 2 ? P.glass : P.white)); }
    B.at(0, 0, 0, b => S.scatter(B.hi ? 150 : 60, [225, 40], (x, z) => { const t = (x + 235) / 470, c = Math.sin(t * PI * 1.6) * 16 - 6; return Math.abs(z - c) < 25; }, 9).forEach(q => b.tree(...q, 6)), 14);
    B.ext(S.strip(line.map(([x, z]) => [x, z + Math.sin(x * .05) * 12]), 1.6), 14, 14.4, P.plate, { capM: P.plate });
    B.trees(S.scatter(B.hi ? 90 : 40, [250, 88], (x, z) => Math.abs(z) > 66, 17), 10);
  };

  Models.microsoft = B => {
    B.plate(420, 300, P.grass, 10); const f = ['#527584', '#64848c', '#4b6b80'], skin = ['#e9e7e1', '#c5a987', '#8b8f92', '#f3f2ee'];
    const bld = (x, z, w, d, fl, r, i) => B.at(x, z, r, b => { const G = fac(f[i % 3], skin[i % 4], { h: 4.4, w: 2.6, s: .3, m: .14 }), h = fl * 4.4;
      b.ext(rect(w, d * .46), 0, h, G, { led: 4.4, lo: .35, lh: .35, capM: P.white }); b.at(w * .08, d * .5, 0, c => c.ext(rect(w * .84, d * .46), 0, h - 4.4, G, { led: 4.4, lo: .35, lh: .35, capM: P.grass })); b.box(w * .3, h + 3, d * .3, -w * .1, 0, d * .24, P.glass); b.box(w * .4, 3, d * .2, 0, h, 0, P.dark); });
    B.ext(rrect(300, 200, 40), 0, .25, P.plate, { capM: P.plate }); B.ext(rrect(190, 74, 30), .2, .5, P.grass, { capM: P.grass }); B.ext(xf(circ(20, 32, 12), { x: 45 }), .4, .7, P.water, { capM: P.water });
    [[-140, -92, 78, 44, 5, .05], [-45, -100, 74, 42, 4, -.04], [48, -98, 76, 44, 5, 0], [142, -84, 70, 42, 4, .25], [-150, 72, 76, 42, 4, -.2], [-55, 88, 78, 40, 5, 0], [42, 90, 74, 42, 4, .05], [140, 74, 72, 42, 5, -.15], [-168, -8, 58, 40, 4, PI / 2], [172, -2, 56, 38, 4, PI / 2]].forEach((q, i) => bld(...q, i));
    B.trees(S.scatter(B.hi ? 60 : 30, [90, 32], (x, z) => Math.hypot((x - 45) / 26, z / 16) > 1), 10); B.trees(S.scatter(B.hi ? 130 : 50, [205, 145], (x, z) => Math.abs(z) > 134 || Math.abs(x) > 198, 21), 13);
  };

  Models.tesla = B => {
    B.plate(1300, 520, P.plate, 14); const w = 1166, d = 390, W = mat('#eceded', .6), G = fac('#2b3339', '#3b4247', { h: 6, w: 6, s: .1, m: .08 });
    B.ext(rect(w, d), 0, 13, W); B.ext(rect(w + 1, d + 1), 13, 19, G, { cap: false }); B.ext(rect(w, d), 19, 25, W, { capM: mat('#d8dadb', .8) });
    for (let i = 0; i < 26; i++) for (let j = 0; j < 7; j++) { if ((i * 5 + j * 11) % 13 === 0) continue; B.box(38, .7, 40, -540 + i * 43.2, 25, -160 + j * 53, P.solar); }
    for (let i = 0; i < 10; i++) B.box(10, 5, 340, -520 + i * 115, 25, 0, mat('#c9cccd', .7));
    if (B.hi) for (let i = 0; i < 70; i++) for (const s of [-1, 1]) B.box(5, 5, 1.2, -560 + i * 16.2, 0, s * (d / 2 + .5), P.dark);
    B.box(120, 30, 30, -480, 0, 200, fac('#3d5460', '#e8e9e9', { h: 5, w: 4 })); B.box(70, 18, 40, 520, 0, -208, W); [0, 1, 2, 3].forEach(i => B.cyl(-420 + i * 26, -222, 0, 16, 10, 10, W, 24));
    B.row(-620, 246, 620, 246, 60, 9);
  };

  Models.jpmorgan = B => {
    B.plate(150, 90); const G = fac('#5b7078', '#8c6e52', { h: 6.2, w: 3, s: .22, m: .14, fm: .6, fr: .4 }), Z = P.bronze;
    // symmetrical slabs, tallest in the middle, stepping down to the east and west
    const T = [[112, 40, 152], [90, 43, 232], [66, 46, 312], [44, 36, 378], [22, 24, 423]];
    T.forEach(([w, d, h], i) => { const s = [{ y: 24, p: rect(w, d) }, { y: h, p: rect(w, d) }]; B.loft(s, G, { bottom: true, capM: P.dark, led: 6.2, lo: .25, lh: .4, lm: Z, l0: i ? T[i - 1][2] : 30 }); });
    // diamond bracing on both long faces
    const zf = 23.3; for (const s of [-1, 1]) { const Q = [[56, 24, 152], [45, 152, 232], [33, 232, 312], [22, 312, 378], [11, 378, 423]];
      for (const [x, a, b] of Q) { const m = Math.max(1, Math.round(x / 22)), st = x * 2 / m, dz = s * (x < 12 ? 12.6 : x < 23 ? 18.5 : zf); for (let k = 0; k < m; k++) { const l = -x + k * st, n = Math.max(1, Math.round((b - a) / 66)); for (let q = 0; q < n; q++) { const y0 = mix(a, b, q / n), y1 = mix(a, b, (q + 1) / n), ym = (y0 + y1) / 2; B.beam([l, y0, dz], [l + st / 2, ym, dz], 1.1, Z); B.beam([l + st, y0, dz], [l + st / 2, ym, dz], 1.1, Z); B.beam([l + st / 2, ym, dz], [l, y1, dz], 1.1, Z); B.beam([l + st / 2, ym, dz], [l + st, y1, dz], 1.1, Z); } } for (const e of [-x, x]) B.beam([e, a, dz], [e, b, dz], 1.4, Z); } }
    // fan columns lifting the tower 24 m
    for (const s of [-1, 1]) for (const x of [-42, -14, 14, 42]) for (const k of [-14, -5, 5, 14]) B.beam([x + k * .12, 0, s * 13], [x + k, 24.5, s * 20.5], 1.5, Z);
    for (const s of [-1, 1]) for (const k of [-16, -6, 6, 16]) B.beam([s * 42, 0, k * .15], [s * 55, 24.5, k], 1.5, Z);
    B.ext(rect(74, 22), 0, 24, fac('#7f979c', '#a88a6a', { h: 8, w: 3, m: .05, s: .05 })); B.row(-68, 40, 68, 40, 11, 8); B.row(-68, -40, 68, -40, 11, 8);
  };

  Models.bofa = B => {
    B.plate(110, 100); const G = fac('#4a5c66', '#c9ab95', { h: 4.1, w: 2.4, s: .34, m: .42 }), p = k => { const w = 25.5 * k; return polar(a => { const c = Math.abs(Math.cos(a)), s = Math.abs(Math.sin(a)); return Math.min(w / Math.max(c, s), w * 1.19); }, B.n(72)); };
    [[1, 0, 52], [.95, 52, 120], [.89, 120, 172], [.82, 172, 206], [.73, 206, 224], [.6, 224, 236]].forEach(([k, a, b], i) => { B.ext(p(k), a, b, G, { fin: i < 4 ? 4.8 : 3.6, fd: .5, fw: .7, fm: mat('#d2b5a0', .7), capM: P.stone }); B.band(p(k), b - 1.4, .6, 1.4, P.white); });
    // crown of aluminium rods stepping up to the centre
    [[.56, 247], [.44, 254], [.3, 260], [.16, 265]].forEach(([k, h], i) => { const q = p(k), n = B.hi ? 44 - i * 8 : 18 - i * 3; for (let j = 0; j < n; j++) { const a = q[Math.floor(j / n * q.length)]; B.beam([a[0], 234, a[1]], [a[0], h, a[1]], .55, P.steel); } B.ext(xf(q, { s: .93 }), 234, h - 6, mat('#dfe5e8', .35, .5)); });
    B.box(100, 14, 40, 0, 0, 26, P.stone); B.box(90, 8, 26, 0, 14, 28, P.glass); B.row(-48, -44, 48, -44, 9, 8);
  };

  Models.goldman = B => {
    B.plate(150, 110); const G = fac('#5e8394', '#d5dcdf', { h: 4.9, w: 1.8, s: .2, m: .08 });
    // long bowed face to the Hudson, straight face to the city
    const plan = (w, d, bow, x = 0) => { const n = B.n(28), o = []; for (let i = 0; i <= n; i++) { const t = i / n; o.push([-w / 2 + w * t + x, -d / 2 - Math.sin(t * PI) * bow]); } o.push([w / 2 + x, d / 2], [-w / 2 + x, d / 2]); return o; };
    B.loft([{ y: 0, p: plan(98, 40, 13) }, { y: 228, p: plan(98, 24, 13) }], G, { led: 4.9, lo: .25, lh: .35, lm: P.steel, fin: 0, capM: P.dark });
    B.loft([{ y: 0, p: xf(rect(88, 30), { z: 28 }) }, { y: 190, p: xf(rect(88, 22), { z: 22 }) }], G, { led: 4.9, lo: .25, lh: .35, lm: P.steel }); B.ext(xf(rect(98, 62), { z: 16 }), 0, 48, fac('#6b8a96', '#e4e2dc', { h: 5.4, w: 2.4 }), { led: 5.4, lo: .3 });
    B.box(60, 5, 12, 0, 228, -4, P.dark); B.ext(xf(rect(12, 64), { x: -58, z: 14 }), 11, 12, P.glass, { bottom: true }); B.row(-68, -50, 68, -50, 12, 8);
  };

  Models.metlife = B => {
    B.plate(140, 90); const G = fac('#4c5a61', '#cfc8bb', { h: 4.1, w: 2.1, s: .42, m: .38 }), p = cham(94, 41, 21, 10), D = mat('#3a3e42', .7);
    B.ext(p, 28, 236, G, { fin: 4.2, fd: .45, fw: .5, fm: mat('#d8d1c4', .8) });
    [[98, 6], [180, 6], [228, 8]].forEach(([y, h]) => { B.ext(xf(p, { s: .985 }), y, y + h, D, { cap: false }); B.band(p, y, .3, h, D); B.band(p, y - 1, .7, 1, P.stone); }); B.ext(xf(p, { s: .8 }), 236, 246, G);
    B.ext(rect(118, 62), 0, 28, G, { led: 4.1, lo: .4, lm: P.stone, capM: P.stone }); B.band(rect(118, 62), 26, 1.2, 2, P.stone); B.row(-64, 40, 64, 40, 11, 8);
  };

  Models.hearst = B => {
    B.plate(100, 90); const St = P.stone, G = fac('#6c8b98', '#dfe4e5', { h: 4, w: 2, s: .16, m: .06 }), w = 48, d = 37;
    // 1928 stone base
    B.ext(rect(62, 61), 0, 25, fac('#4c5558', '#cbb998', { h: 4.2, w: 3.4, s: .42, m: .5, gm: .4 }), { capM: P.roof }); B.band(rect(62, 61), 23.6, .9, 1.6, St); B.band(rect(62, 61), 6, .5, .8, St);
    for (const [x, z] of [[-31, -30.5], [31, -30.5], [31, 30.5], [-31, 30.5], [-9, 31], [9, 31]]) { B.box(5, 29, 5, x, 0, z, St); B.cyl(x, z, 29, 37, 1.3, .5, St, 10); }
    // tower: corners bite in and out every four floors
    const y0 = 25, n = 9, mod = (182 - y0) / n, secs = []; for (let i = 0; i <= n; i++) { const c = i % 2 ? 4.6 : .5; secs.push({ y: y0 + i * mod, p: cham(w, d, c) }); }
    B.loft(secs, G, { crease: .995, led: 4, lo: .12, lh: .25, lm: P.steel, capM: P.dark });
    const col = P.steel, fx = 4, fz = 3; for (let i = 0; i < n; i++) { const a = y0 + i * mod, b = a + mod, o = i % 2;
      for (const s of [-1, 1]) { for (let k = 0; k < fx; k++) { const u = w / fx, l = -w / 2 + k * u, z = s * (d / 2 + .2), c = l + u / 2, e = q => Math.max(-w / 2 + (Math.abs(q) > w / 2 - .1 ? 0 : 0), Math.min(w / 2, q)); if (o) { B.beam([e(c), a, z], [l, b, z], .95, col); B.beam([e(c), a, z], [l + u, b, z], .95, col); } else { B.beam([l, a, z], [c, b, z], .95, col); B.beam([l + u, a, z], [c, b, z], .95, col); } }
        for (let k = 0; k < fz; k++) { const u = d / fz, l = -d / 2 + k * u, x = s * (w / 2 + .2), c = l + u / 2; if (o) { B.beam([x, a, c], [x, b, l], .95, col); B.beam([x, a, c], [x, b, l + u], .95, col); } else { B.beam([x, a, l], [x, b, c], .95, col); B.beam([x, a, l + u], [x, b, c], .95, col); } } B.beam([-w / 2, b, s * (d / 2 + .2)], [w / 2, b, s * (d / 2 + .2)], .7, col); B.beam([s * (w / 2 + .2), b, -d / 2], [s * (w / 2 + .2), b, d / 2], .7, col); } }
    B.row(-44, 40, 44, 40, 8, 7);
  };

  Models.salesforce = B => {
    B.plate(110, 100); const G = fac('#7f9aa8', '#e6eaec', { h: 4.6, w: 1.6, s: .16, m: .1 }), R = (y) => { const t = y / 326, k = 1 - .1 * t - .34 * Math.pow(t, 4.2); return rrect(50.5 * k, 50.5 * k, 13 * k, B.hi ? 8 : 3); };
    B.loft(steps(R, 0, 296, 16), G, { led: 4.6, lo: .5, lh: .28, lm: P.white, fin: 3.2, fd: .4, fw: .18, fm: P.white, capM: P.dark });
    const top = steps(R, 296, 326, 5); B.loft(top, fac('#aebcc4', '#f1f3f4', { h: 2.4, w: 1.6, s: .5, m: .3, gm: .4 }), { capM: P.dark, led: 2.4, lo: .5, lh: .4, fin: 1.6, fd: .45, fw: .3 });
    B.ext(rrect(62, 40, 6), 0, 10, P.glass); B.box(90, 1.2, 20, 0, 21, -44, P.grass); B.box(90, 14, 18, 0, 6, -44, P.white); B.row(-50, 44, 50, 44, 9, 8);
  };

  Models.comcast = B => {
    B.plate(110, 100); const G = fac('#6f8d9c', '#aebac0', { h: 4.6, w: 1.5, s: .12, m: .05, gr: .08 }), cl = fac('#a9c3cd', '#eef2f3', { h: 4.6, w: 1.5, s: .1, m: .06 });
    const p = (w, d, n) => [[-w / 2 + n, -d / 2], [w / 2 - n, -d / 2], [w / 2 - n, -d / 2 + n], [w / 2, -d / 2 + n], [w / 2, d / 2 - n], [w / 2 - n, d / 2 - n], [w / 2 - n, d / 2], [-w / 2 + n, d / 2], [-w / 2 + n, d / 2 - n], [-w / 2, d / 2 - n], [-w / 2, -d / 2 + n], [-w / 2 + n, -d / 2 + n]];
    B.loft([{ y: 0, p: p(57, 40, 3) }, { y: 262, p: p(53, 37, 3) }], G, { led: 4.6, lo: .1, lh: .25, lm: P.steel }); B.loft([{ y: 262, p: p(48, 33, 4) }, { y: 292, p: p(46, 31, 4) }], cl, { capM: P.dark }); B.loft([{ y: 262, p: p(38, 38, 4) }, { y: 297, p: p(36, 34, 4) }], cl, { capM: P.white });
    B.box(50, 34, 12, 0, 0, 25, cl); B.box(34, 12, 20, 0, 0, 38, P.glass); B.row(-46, 46, -14, 46, 4, 8); B.row(18, 46, 46, 46, 4, 8);
  };

  Models.willis = B => {
    B.plate(130, 130); const u = 22.86, G = fac('#46555f', '#2a2d32', { h: 4, w: 1.5, s: .32, m: .2, fr: .4, fm: .5 }), L = mat('#1d1f23', .6), H = [[205, 368, 270], [442, 442, 368], [270, 368, 205]];
    H.forEach((r, i) => r.forEach((h, j) => { const x = (j - 1) * u, z = (i - 1) * u; B.ext(xf(rect(u, u), { x, z }), 0, h, G, { capM: P.dark, fin: 4.57, fd: .35, fw: .5, fm: P.black });
      [118, 200, 264, 362, 434].forEach(y => { if (y < h) B.ext(xf(rect(u + .3, u + .3), { x, z }), y, Math.min(h, y + (y > 400 ? 8 : 6)), L, { cap: false }); }); }));
    [-1, 0].forEach(k => { const x = (k * u); B.cyl(x, 0, 442, 452, 2.6, 2.4, P.white, 16); B.cyl(x, 0, 452, 490, 1.5, 1.2, P.white, 12); B.cyl(x, 0, 490, 527, .8, .2, P.white, 8); });
    B.box(86, 12, 24, 0, 0, 47, P.dark); B.box(80, 6, 20, 0, 12, 47, P.glass); B.row(-60, 60, 60, 60, 10, 8);
  };

  Models.ppg = B => {
    B.plate(170, 150); const G = fac('#5d7582', '#39464e', { h: 3.9, w: 1.5, s: .1, m: .05, gr: .06, gm: .9 }), sp = (x, z, y, w, h) => B.loft([{ y, p: xf(rect(w, w), { x, z }) }, { y: y + h, p: xf(rect(.1, .1), { x, z }) }], G, { cap: false });
    const crenel = (w, d) => { const o = [], b = 3, side = (L, f) => { const n = Math.round(L / (b * 2)) | 1; for (let i = 0; i < n; i++) { const a = -L / 2 + i / n * L, c = a + L / n; const q = i % 2 ? 1.3 : 0; o.push(f(a, q), f(c, q)); } }; side(w, (t, q) => [t, -d / 2 - q]); side(d, (t, q) => [w / 2 + q, t]); side(w, (t, q) => [-t, d / 2 + q]); side(d, (t, q) => [-w / 2 - q, -t]); return o; };
    B.ext(crenel(38, 38), 0, 172, G); for (const [x, z] of [[-19, -19], [19, -19], [19, 19], [-19, 19]]) { B.box(7, 178, 7, x, 0, z, G); sp(x, z, 178, 7, 16); }
    for (let i = 0; i < 5; i++) for (const s of [-1, 1]) { const t = -12 + i * 6; sp(t, s * 19, 172, 2.8, i === 2 ? 14 : 9); sp(s * 19, t, 172, 2.8, i === 2 ? 14 : 9); } B.box(28, 5, 28, 0, 172, 0, G);
    const low = (x, z, w, d, h) => B.at(x, z, 0, b => { b.ext(crenel(w, d), 0, h, G); for (const [a, c, L, ax] of [[-w / 2, -d / 2, w, 0], [-w / 2, d / 2, w, 0], [-w / 2, -d / 2, d, 1], [w / 2, -d / 2, d, 1]]) { const n = Math.round(L / 6.5); for (let i = 0; i <= n; i++) b.loft([{ y: h, p: xf(rect(2.4, 2.4), { x: a + (ax ? 0 : L * i / n), z: c + (ax ? L * i / n : 0) }) }, { y: h + 7, p: xf(rect(.1, .1), { x: a + (ax ? 0 : L * i / n), z: c + (ax ? L * i / n : 0) }) }], G, { cap: false }); } });
    low(-58, -22, 36, 46, 24); low(56, -20, 34, 50, 24); low(-54, 44, 44, 26, 24); low(54, 44, 44, 26, 58); low(0, 62, 34, 16, 24);
    B.box(4, 4, 4, 0, 0, 36, P.granite); B.loft([{ y: 4, p: xf(rect(2.6, 2.6), { z: 36 }) }, { y: 14, p: xf(rect(1.6, 1.6), { z: 36 }) }, { y: 16, p: xf(rect(.1, .1), { z: 36 }) }], P.granite);
  };

  Models.capitol = B => {
    B.plate(64, 56, P.plate, 4); const n = 48, W = mat('#efece3', .7), g = fac('#4f6268', '#cfcabd', { h: 3.2, w: 1.6, s: .4, m: .12 }); B.ext(rect(46, 30), 0, 5, W); B.box(40, 3, 10, 0, 1, 11, P.dark);
    for (let i = 0; i < 12; i++) { const y = 5 + i * 3.05; B.cyl(0, 0, y, y + 3.05, 13.6, 13.6, g, n); const a = circ(16.2, B.n(n)); B.loft([{ y: y + 1.75, p: a }, { y: y + 2.5, p: circ(15.2, B.n(n)) }], W, { bottom: true, capM: W }); if (B.hi) for (let k = 0; k < 28; k++) { const t = k / 28 * 2 * PI; B.beam([Math.cos(t) * 13.5, y + 2.4, Math.sin(t) * 13.5], [Math.cos(t) * 16, y + 1.9, Math.sin(t) * 16], .18, W); } }
    B.cyl(0, 0, 41.6, 43, 14.6, 14.4, W, n); B.cyl(0, 0, 43, 46, 6, 6, W, 24); B.loft([{ y: 46, p: circ(1.6, 10) }, { y: 73, p: circ(.08, 10) }], P.white); [50, 55, 60].forEach(y => B.cyl(0, 0, y, y + .3, 2.4 - (y - 46) * .08, 2.4 - (y - 46) * .08, P.steel, 12));
    B.trees([[-28, 22], [-20, 24], [22, 24], [28, 20], [28, -22], [-28, -20]], 9);
  };

  Models.scj = B => {
    B.plate(150, 130); const br = mat('#8e4a37', .9), cr = mat('#e6d6b8', .7), gl = mat('#cfe0dc', .15, .3), rr = (w, d) => rrect(w, d, 5, B.hi ? 6 : 3);
    // administration building: long, windowless, streamlined
    const layer = (x, z, w, d, y0, h) => { B.ext(xf(rr(w, d), { x, z }), y0, y0 + h, br, { capM: cr }); B.ext(xf(rr(w + .5, d + .5), { x, z }), y0 + h, y0 + h + 1.2, gl, { capM: cr }); B.ext(xf(rr(w, d), { x, z }), y0 + h + 1.2, y0 + h + 2, br, { capM: cr }); };
    layer(18, 14, 78, 56, 0, 5.4); layer(18, 14, 66, 44, 7.4, 3); layer(18, -18, 40, 14, 7.4, 3.4); layer(-30, 30, 34, 20, 0, 3.4);
    // research tower: square floors with round mezzanines on a hidden core
    B.ext(xf(rrect(38, 38, 5), { x: -42, z: -30 }), 0, 4.5, br, { capM: cr }); B.cyl(-42, -30, 0, 46, 2.2, 2.2, P.conc, 20);
    for (let i = 0; i < 7; i++) { const y = 5.5 + i * 5.7; B.ext(xf(rrect(12.6, 12.6, 2.4, B.hi ? 6 : 3), { x: -42, z: -30 }), y, y + 1.6, br, { capM: cr, bottom: true }); B.ext(xf(rrect(12.4, 12.4, 2.4, B.hi ? 6 : 3), { x: -42, z: -30 }), y + 1.6, y + 5.7, gl, { led: .5, lo: .06, lh: .12, lm: P.white }); B.cyl(-42, -30, y + 3.2, y + 3.5, 5.2, 5.2, cr, 24); }
    B.ext(xf(rrect(12.6, 12.6, 2.4, 6), { x: -42, z: -30 }), 45.4, 47, br, { capM: cr }); B.lawn(xf(circ(9, 30), { x: -58, z: 8 }), 0, P.water); B.trees([[-66, 40], [-60, 52], [-30, 56], [0, 56], [30, 56], [64, 52], [66, -40], [40, -52], [10, -52]], 10);
  };

  Models.petrobras = B => {
    B.plate(170, 160); const G = fac('#3f4f55', '#b7ae9d', { h: 3.6, w: 2.2, s: .4, m: .3, gm: .5 }), C = mat('#bdb39f', .85), v = 22, W = 86;
    // stacked bars that turn each time, leaving square holes and hanging gardens
    const L = [[0, 10, 'c'], [10, 24, 'x'], [24, 42, 'z'], [42, 56, 'x'], [56, 74, 'z'], [74, 88, 'x'], [88, 110, 'f']];
    L.forEach(([a, b, k]) => { const o = { capM: P.grass, bottom: true, fin: 2.2, fd: .8, fw: .3, fm: C };
      if (k === 'c') { for (const x of [-1, 0, 1]) for (const z of [-1, 0, 1]) B.box(14, b - a, 14, x * 32, a, z * 32, C); }
      if (k === 'x') for (const z of [-1, 0, 1]) B.ext(xf(rect(W, 20), { z: z * 33 }), a, b, G, o);
      if (k === 'z') for (const x of [-1, 0, 1]) B.ext(xf(rect(20, W), { x: x * 33 }), a, b, G, o);
      if (k === 'f') { B.ext(rect(W, W), a, a + 8, G, { ...o, capM: C }); for (const s of [-1, 1]) { B.ext(xf(rect(W, 26), { z: s * 30 }), a + 8, b, G, o); B.ext(xf(rect(26, W - 52), { x: s * 30 }), a + 8, b, G, o); } } });
    B.box(26, 104, 26, 0, 0, 0, C); B.ext(rect(120, 110), 0, 1.2, P.conc); B.trees(S.scatter(B.hi ? 60 : 24, [80, 74], (x, z) => Math.abs(x) > 62 || Math.abs(z) > 57), 10);
  };
}
