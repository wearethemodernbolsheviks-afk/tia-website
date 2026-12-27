// Buildings in Europe, the Middle East and Asia. 1 unit = 1 metre.
{
  const { P, mat, fac, circ, rect, cham, rrect, polar, xf, steps, mix } = Kit, PI = Math.PI, S = Shared;

  // ---------- Europe ----------
  Models.lloyds = B => {
    B.plate(110, 90); const st = mat('#c4cbd0', .28, .9), G = fac('#7d949c', '#c2c8ca', { h: 4.4, w: 1.8, s: .22, m: .1, gm: .5 }), bl = mat('#2b5fa5', .5);
    // terraced block round a barrel-vaulted atrium
    B.box(66, 28, 44, 0, 0, 0, G, { led: 4.4, lo: .8, lm: st }); [[60, 40, 28, 42], [54, 36, 42, 54]].forEach(([w, d, a, b]) => B.ext(xf(rect(w, d), { z: -(44 - d) / 2 }), a, b, G, { led: 4.4, lo: .8, lm: st }));
    const N = B.n(22), v = []; for (let i = 0; i <= N; i++) { const a = PI * i / N; v.push([Math.cos(a) * 9, 60 + Math.sin(a) * 10]); }
    B.box(44, 60, 18, 0, 0, 6, G); for (let i = 0; i < N; i++) { const [a, b] = [v[i], v[i + 1]]; B.quad(P.glass, [-22, a[1], 6 + a[0]], [22, a[1], 6 + a[0]], [22, b[1], 6 + b[0]], [-22, b[1], 6 + b[0]]); if (B.hi) for (let k = 0; k <= 10; k++) B.beam([-22 + k * 4.4, a[1], 6 + a[0]], [-22 + k * 4.4, b[1], 6 + b[0]], .35, st); }
    for (const x of [-22, 22]) for (let i = 1; i < N - 1; i++) { const o = [x, 60, 6], a = [x, v[i][1], 6 + v[i][0]], b = [x, v[i + 1][1], 6 + v[i + 1][0]]; x > 0 ? B.tri(P.glass, o, b, a) : B.tri(P.glass, o, a, b); } B.tri(P.glass, [22, 60, 15], [22, 60, -3], [22, 61, 14.9]);
    // six satellite towers with stair drums, service pods and cranes
    [[-38, -16, 74], [-38, 14, 84], [38, -16, 84], [38, 14, 72], [-14, -28, 78], [16, -28, 70]].forEach(([x, z, h], q) => { for (let y = 0; y < h - 4; y += 4.4) { B.cyl(x + 3.4, z, y + .3, y + 4.1, 3.3, 3.3, st, 16); B.box(6, 3.6, 6.4, x - 3.2, y + .4, z, st); if (B.hi) B.box(4, 2.6, 2, x - 3.2, y + .8, z + 4, P.dark); }
      for (const [a, b] of [[-6.6, -3.6], [-6.6, 3.6], [0, 3.6], [0, -3.6]]) B.beam([x + a, 0, z + b], [x + a, h, z + b], .7, P.conc); B.box(9, 7, 8, x - 1.5, h - 4, z, st); B.beam([x, h + 3, z], [x, h + (h === 84 ? 4 : 8), z], .5, bl); if (h !== 84) B.beam([x - 6, h + 7, z], [x + 8, h + 7.6, z], .6, bl); });
    B.row(-48, 40, 48, 40, 8, 7);
  };

  Models.bmw = B => {
    B.plate(190, 130); const al = mat('#c5cbce', .35, .8), G = fac('#46565f', '#c3cacd', { h: 3.7, w: 1.7, s: .4, m: .16, fm: .7, fr: .35 });
    B.at(-30, -10, PI / 4, b => { b.cyl(0, 0, 0, 100, 7, 7, P.conc, 16); const q = [[1, 0], [0, 1], [-1, 0], [0, -1]];
      q.forEach(([x, z]) => { const X = x * 13.6, Z = z * 13.6, n = 40; const c = (r, y0, y1, M, o) => b.cyl(X, Z, y0, y1, r, r, M, n, o); c(11.4, 12, 48, G, { bottom: true, led: 3.7, lo: .3, lh: .9, lm: al }); c(9.6, 48, 52, P.dark); c(11.4, 52, 92, G, { bottom: true, led: 3.7, lo: .3, lh: .9, lm: al }); c(9.8, 92, 95, P.dark); c(10.6, 95, 99, al, { capM: P.dark }); });
      for (const s of [-1, 1]) { b.beam([s * 12, 99, 0], [s * 4, 101, 0], 2, P.conc); b.beam([0, 99, s * 12], [0, 101, s * 4], 2, P.conc); } });
    // museum bowl and low office block
    B.loft([{ y: 0, p: xf(circ(10, B.n(48)), { x: 46, z: 26 }) }, { y: 6, p: xf(circ(15.5, B.n(48)), { x: 46, z: 26 }) }, { y: 19, p: xf(circ(20.5, B.n(48)), { x: 46, z: 26 }) }], mat('#d9dcdc', .4, .5), { capM: P.white }); B.cyl(46, 26, 19, 19.4, 16, 16, P.solar, 40);
    B.box(70, 12, 34, 42, 0, -36, G, { led: 3.7, lo: .3, lm: al }); B.box(34, 9, 26, 6, 0, 32, G); B.row(-86, 56, 86, 56, 14, 9); B.row(-86, -20, -86, 48, 6, 9);
  };

  Models.commerzbank = B => {
    B.plate(120, 110); const G = fac('#5d7a87', '#dcdedb', { h: 3.9, w: 1.5, s: .36, m: .16 }), gard = mat('#a6c7b5', .1, .4), R = 36;
    const tri = (r, bow, n = B.n(20)) => { const V = [0, 1, 2].map(i => [Math.cos(i / 3 * 2 * PI - PI / 2) * r, Math.sin(i / 3 * 2 * PI - PI / 2) * r]), o = []; for (let i = 0; i < 3; i++) { const a = V[i], b = V[(i + 1) % 3], mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, l = Math.hypot(mx, mz); for (let k = 2; k <= n - 2; k++) { const t = k / n, q = Math.sin(t * PI) * bow; o.push([mix(a[0], b[0], t) + mx / l * q, mix(a[1], b[1], t) + mz / l * q]); } } return o; };
    const p = tri(R, 6); B.ext(p, 0, 222, G, { led: 3.9, lo: .3, lh: .35, lm: P.white, capM: P.dark });
    // four-storey sky gardens spiralling round the three sides
    for (let i = 0; i < 9; i++) { const a = (i % 3) / 3 * 2 * PI - PI / 2 + PI / 3, y = 26 + i * 21, n = [Math.cos(a), Math.sin(a)], t = [-n[1], n[0]], d = R / 2 + 5.4, c = (u, o) => [n[0] * (d + o) + t[0] * u, n[1] * (d + o) + t[1] * u]; B.ext([c(-9, -4), c(9, -4), c(9, .9), c(-9, .9)], y, y + 14.5, gard, { bottom: true, led: 14, lo: .3, lm: P.white }); if (B.hi) for (const u of [-5, 0, 5]) { const q = c(u, -.4); B.geo(new THREE.IcosahedronGeometry(2, 1), P.leaf, q[0] + n[0] * .8, y + 3, q[1] + n[1] * .8); } }
    [0, 1, 2].forEach(i => { const a = i / 3 * 2 * PI - PI / 2, h = [259, 238, 246][i], x = Math.cos(a) * 31, z = Math.sin(a) * 31; B.at(x, z, -a, b => { b.ext(rrect(11, 17, 4), 0, h, mat('#e4e3dd', .6)); b.box(2, h - 12, 7, 5, 4, 0, P.glass); }); });
    const z = -31; B.box(7, 9, 7, 0, 259 - 4, z, P.dark); B.cyl(0, z, 262, 282, 1.3, 1, P.white, 10); B.cyl(0, z, 282, 300, .5, .15, P.red, 8);
    B.box(50, 20, 24, -26, 0, 42, fac('#64767d', '#cdbfa5', { h: 4, w: 2.4, s: .4, m: .4 })); B.box(40, 24, 22, 34, 0, 42, fac('#64767d', '#d8cfba', { h: 4, w: 2.4, s: .4, m: .4 })); B.row(-54, -48, -20, -48, 4, 8);
  };

  Models.unicredit = B => {
    B.plate(180, 170, P.plate, 30); const G = fac('#7ea1b1', '#e8ecee', { h: 4.2, w: 1.5, s: .16, m: .08 }), cres = (r0, r1, a0, a1) => { const n = B.n(36); return [...S.arc(r1, a0, a1, n), ...S.arc(r0, a1, a0, n)]; };
    const tw = (r0, r1, a0, a1, h) => { const s = [{ y: 0, p: cres(r0, r1, a0, a1) }, { y: h, p: cres(r0, r1, a0, a1) }]; B.loft(s, G, { led: 4.2, lo: .7, lh: .22, lm: P.white, capM: P.dark }); };
    tw(44, 68, PI * .98, PI * 1.48, 146); tw(46, 66, PI * 1.56, PI * 1.94, 100); tw(48, 66, PI * .62, PI * .9, 62); tw(44, 68, PI * 1.02, PI * 1.4, 152);
    // stainless spiral spire on the tallest tower
    const a = PI * 1.22, cx = Math.cos(a) * 57, cz = Math.sin(a) * 57, N = B.hi ? 150 : 60; B.cyl(cx, cz, 150, 231, 1.5, .2, P.steel, 12); let pr = null; for (let i = 0; i <= N; i++) { const t = i / N, r = 11 * Math.pow(1 - t, 1.15) + .3, th = t * PI * 9, q = [cx + Math.cos(th) * r, 152 + t * 70, cz + Math.sin(th) * r]; if (pr) B.beam(pr, q, .9, P.white); if (B.hi && i % 5 === 0) B.beam([cx, q[1], cz], q, .25, P.steel); pr = q; }
    B.ext(circ(40, B.n(60)), 0, .6, P.stone, { capM: P.stone }); for (const [r, x, z] of [[13, 8, 4], [6, -16, 12], [5, -10, -14]]) B.ext(xf(circ(r, 40), { x, z }), .5, .9, P.water, { capM: P.water }); B.trees(S.scatter(B.hi ? 34 : 14, [84, 78], (x, z) => { const r = Math.hypot(x, z); return z > 30 && r > 50 && r < 82 && x > -20; }), 9);
  };

  Models.bbva = B => {
    B.plate(230, 190); const G = fac('#6f939f', '#e8e9e5', { h: 4.2, w: 2.4, s: .14, m: .05 }), n = B.n(72), W = mat('#efeee9', .6);
    // low blocks cut by alleys
    for (let i = 0; i < 8; i++) { const z = -70 + i * 20; if (i === 3 || i === 4) { B.box(70, 13, 15, -66, 0, z, G, { capM: P.solar, led: 4.2, lo: 1.8, lm: W }); B.box(60, 13, 15, 72, 0, z, G, { capM: P.solar, led: 4.2, lo: 1.8, lm: W }); } else B.box(202, 13, 15, 0, 0, z, G, { capM: i % 2 ? P.solar : P.roof, led: 4.2, lo: 1.8, lm: W }); }
    // the sail: an upright disc 93 m tall and 16 m thick
    B.ext(rect(62, 38), 0, .6, P.grass, { capM: P.grass }); const el = (k) => Array.from({ length: n }, (_, i) => { const a = i / n * 2 * PI; return [Math.cos(a) * 43 * k, Math.max(0, 42 + Math.sin(a) * 51 * k)]; });
    const e = el(1), T = 8; for (let i = 0; i < n; i++) { const a = e[i], b = e[(i + 1) % n]; B.quad(W, [a[0], a[1], T], [a[0], a[1], -T], [b[0], b[1], -T], [b[0], b[1], T]); }
    for (const s of [-1, 1]) { const M = G, D = 8 * 2.4, H = 8 * 4.2; for (let i = 0; i < n; i++) { const a = e[i], b = e[(i + 1) % n], c = [0, 42], uv = q => [q[0] / D, q[1] / H], v = q => [q[0], q[1], s * T]; s > 0 ? B.tri(M, v(c), v(a), v(b), null, null, null, uv(c), uv(a), uv(b)) : B.tri(M, v(c), v(b), v(a), null, null, null, uv(c), uv(b), uv(a)); }
      for (let y = 4.2; y < 91; y += 4.2) { const x = 43 * Math.sqrt(Math.max(0, 1 - ((y - 42) / 51) ** 2)); if (x > 1) B.beam([-x, y, s * (T + .6)], [x, y, s * (T + .6)], 1.2, W, .3); } if (B.hi) for (let x = -40; x <= 40; x += 4.8) { const q = Math.sqrt(1 - (x / 43) ** 2) * 51; B.beam([x, Math.max(0, 42 - q), s * (T + .7)], [x, 42 + q, s * (T + .7)], .3, W, 1.1); } }
    B.trees(S.scatter(B.hi ? 46 : 20, [108, 88], (x, z) => Math.abs(z) > 82 || Math.abs(x) > 105), 8);
  };

  Models.iberdrola = B => {
    B.plate(100, 100); const G = fac('#87a4b0', '#dde4e6', { h: 4.1, w: 1.5, s: .14, m: .06 }), n = B.n(20);
    const p = k => { const V = [0, 1, 2].map(i => [Math.cos(i / 3 * 2 * PI + PI / 2) * 33 * k, Math.sin(i / 3 * 2 * PI + PI / 2) * 33 * k]), o = []; for (let i = 0; i < 3; i++) { const a = V[i], b = V[(i + 1) % 3], mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, l = Math.hypot(mx, mz); for (let j = 1; j < n; j++) { const t = j / n, q = Math.sin(t * PI) * 6 * k; o.push([mix(a[0], b[0], t) + mx / l * q, mix(a[1], b[1], t) + mz / l * q]); } } return o; };
    B.loft(steps(y => p(1 - .3 * (y / 165)), 0, 157, 6), G, { led: 4.1, lo: .35, lh: .25, lm: P.steel, capM: P.dark }); B.loft([{ y: 157, p: p(.71) }, { y: 165, p: p(.695) }], mat('#b9ced6', .12, .5), { capM: P.dark, fin: 1.5, fd: .3, fw: .2, fm: P.white }); B.loft([{ y: 0, p: p(1.22) }, { y: 11, p: p(1.05) }], P.glass, { fin: 3, fd: .3 }); B.trees(S.scatter(B.hi ? 40 : 16, [48, 48], (x, z) => Math.hypot(x, z) > 44), 8);
  };

  Models.gazprom = B => {
    B.plate(260, 200, P.plate, 20); const G = fac('#8fb0c2', '#dfe8ec', { h: 4.3, w: 2.1, s: .08, m: .05, gr: .08 }), n = B.hi ? 60 : 30;
    // five-pointed plan turning 90 degrees on the way up
    const prof = t => t < .12 ? mix(27, 31, t / .12) : 31 * Math.pow(1 - Math.pow((t - .12) / .88, 1.75), .9) + .25;
    const sec = y => { const t = y / 462, r = prof(t), tw = t * PI / 2; return polar(a => r * (1 + .17 * Math.abs(Math.cos((a - tw) * 2.5)) ** 1.5 - .06), n); };
    B.loft(steps(sec, 0, 404, B.hi ? 60 : 24), G, { cap: false, led: 4.3, lo: .15, lh: .22, lm: P.steel }); B.loft(steps(sec, 404, 461.6, 10), P.steel, {});
    if (B.hi) for (let k = 0; k < 5; k++) { let pr = null; for (let i = 0; i <= 60; i++) { const t = i / 60 * .97, r = prof(t) * 1.115, a = k / 5 * 2 * PI + t * PI / 2 , q = [Math.cos(a) * r, t * 462, Math.sin(a) * r]; if (pr) B.beam(pr, q, .7, P.steel); pr = q; } }
    // the long low wing with its stepped, glazed ends, and the entrance arch
    const w = (x, z, L, h, r) => B.at(x, z, r, b => { b.loft([{ y: 0, p: rect(L, 24) }, { y: h, p: rect(L * .9, 19) }], G, { led: 4.3, lo: .3, lm: P.white, capM: P.white }); }); w(-50, 62, 130, 52, 0); w(66, 58, 90, 74, -.12); w(80, -40, 60, 34, .5);
    for (let i = 0; i < 12; i++) { const t = a => [-34 + 68 * a, Math.sin(a * PI) * 22, -44 - Math.sin(a * PI) * 6]; B.beam(t(i / 12), t((i + 1) / 12), 2, P.white); } B.trees(S.scatter(B.hi ? 60 : 24, [122, 92], (x, z) => z < -50 && Math.abs(x) > 40 || x < -70 && z < 40), 9);
  };

  Models.dhl = B => {
    B.plate(130, 110, P.grass, 14); const G = fac('#86a7b3', '#dfe5e6', { h: 3.9, w: 1.4, s: .12, m: .07 }), n = B.n(36);
    // two shells of an ellipse slid past each other, joined by glazed sky gardens
    const half = (s) => { const o = []; for (let i = 0; i <= n; i++) { const a = PI * i / n; o.push([Math.cos(a) * 41 + s * 5.5, s * (3.6 + Math.sin(a) * 17)]); } return s > 0 ? o : o.reverse(); };
    for (const s of [-1, 1]) B.ext(half(s), 0, s > 0 ? 162.5 : 156, G, { led: 3.9, lo: .5, lh: .2, lm: P.white, capM: P.dark }); for (let i = 0; i < 4; i++) B.box(62, 35, 7, 0, i * 37 + 4, 0, P.glass); [0, 1, 2, 3].forEach(i => B.box(66, 1.4, 7.4, 0, i * 37 + 2.6, 0, P.white)); B.box(30, 7, 7, 0, 150, 0, P.dark);
    B.ext(xf(rrect(74, 30, 14), { x: 14, z: 38 }), 0, 14, G, { led: 4.6, lo: .6, capM: P.white }); B.trees(S.scatter(B.hi ? 60 : 24, [62, 52], (x, z) => Math.abs(z) > 28 && !(z > 20 && x > -28 && x < 54)), 10);
  };

  Models.mclaren = B => {
    B.plate(300, 290, P.grass, 30); const n = B.n(64), R = 88, G = fac('#5c7e8b', '#cfd6d8', { h: 9, w: 3, s: .04, m: .04, gr: .06 });
    // half-moon building completed by a half-moon lake, sharing an S-shaped edge
    const s1 = S.arc(R, PI * 1.02, PI * 1.98, n), curve = []; for (let i = 0; i <= n; i++) { const t = i / n; curve.push([mix(R, -R, t), 10 + Math.sin(t * 2 * PI) * 24]); }
    const b = [...s1, ...curve.slice(1, -1)]; B.ext(b, 0, 9, G, { capM: P.white, fin: 3, fd: .35, fw: .2, fm: P.white }); B.band(b, 9, 3.4, 1, P.white); B.ext(xf(b, { s: .995 }), 9, 10, P.white, { capM: mat('#dfe2e2', .5, .2) });
    for (let i = 0; i < 6; i++) { const x = -60 + i * 22; B.box(15, 2.2, 52 - Math.abs(i - 2.5) * 9, x, 10, -34 + Math.abs(i - 2.5) * 5, i % 2 ? P.steel : mat('#aab4b8', .4, .5)); if (B.hi) for (let k = 0; k < 4; k++) B.box(12, .5, 6, x, 12.2, -48 + k * 9, P.solar); }
    const lk = [...S.arc(R + 6, PI * .03, PI * .97, n), ...[...curve].reverse().slice(1, -1).map(([x, z]) => [x, z + 5])]; B.ext(lk, 0, .4, P.water, { capM: P.water }); B.trees(S.scatter(B.hi ? 260 : 100, [142, 136], (x, z) => Math.hypot(x, z) > 104), 9);
  };

  Models.roche = B => {
    B.plate(150, 130); const G = fac('#6d8b97', '#f3f3f0', { h: 4.05, w: 2.4, s: .46, m: .03 });
    // white-banded slabs with one side stepping back like a stair
    const t = (x, z, L, D, top, floors, r) => B.at(x, z, r, b => { const n = 13, h = top / n; for (let i = 0; i < n; i++) { const w = L * (1 - .72 * Math.pow(i / (n - 1), 1.05)); b.ext(xf(rect(w, D), { x: -(L - w) / 2 }), i * h, (i + 1) * h, G, { capM: P.white, led: h / 4, lo: .35, lh: 1.5, lm: P.white, l0: i * h + h / 4 - 1.5, l1: (i + 1) * h + .1 }); } });
    t(-20, 22, 62, 24, 178, 41, 0); t(20, -24, 64, 25, 205, 50, PI); B.box(50, 22, 22, 48, 0, 30, G); B.box(30, 16, 30, -52, 0, -36, fac('#5a6d75', '#e9e8e2', { h: 4, w: 3, s: .4 })); B.row(-68, 56, 68, 56, 11, 9); B.trees([[-60, -10], [-52, -4], [-64, 6], [62, -4], [64, 8]], 10);
  };

  Models.novo = B => {
    B.plate(210, 170, P.grass, 30); const n = 72, W = mat('#f4f3ef', .5), G = fac('#55707c', '#f2f1ed', { h: 4.2, w: 2.2, s: .28, m: .42 });
    for (let i = 0; i < 6; i++) { const y = 1 + i * 4.2, r = 38 + (i === 0 ? -2.5 : 0), p = polar(() => r, n); B.ext(p, y, y + 4.2, G, { capM: W }); B.band(p, y + 3.6, i ? .7 : 3, .7, W);
      // slanted window reveals that make the drum look as if it turns
      if (B.hi && i) for (let k = 0; k < 60; k++) { const a = (k + i * .5) / 60 * 2 * PI, a2 = a + .045, c = (q, e, h) => [Math.cos(q) * e, y + h, Math.sin(q) * e]; B.tri(W, c(a, 38.05, 0), c(a, 38.05, 3.6), c(a2, 39.2, 0)); B.tri(W, c(a2, 39.2, 0), c(a, 38.05, 3.6), c(a2 + .02, 38.05, 0)); } }
    B.cyl(0, 0, 26.2, 28.4, 17, 17, W, 48); B.ext(circ(15.5, 48), 28.4, 28.9, P.glass, { capM: mat('#8fb3c2', .1, .6) }); if (B.hi) for (let i = -3; i <= 3; i++) { const w = Math.sqrt(15.5 ** 2 - (i * 4) ** 2); B.beam([-w, 29.1, i * 4], [w, 29.1, i * 4], .4, W); B.beam([i * 4, 29.1, -w], [i * 4, 29.1, w], .4, W); }
    const wedge = [[52, -46], [88, -18], [92, 30], [66, 56], [58, 22], [60, -10]]; B.ext(wedge, 0, 16.8, G, { capM: W, led: 4.2, lo: .5, lh: .6 }); B.box(26, 4, 6, 48, 4, 4, P.glass); B.ext(xf(circ(20, 40, 11), { x: -66, z: 44 }), 0, .4, P.water, { capM: P.water });
    B.trees(S.scatter(B.hi ? 150 : 60, [100, 80], (x, z) => Math.hypot(x, z) > 48 && !(x > 42 && Math.abs(z) < 64) && Math.hypot((x + 66) / 24, (z - 44) / 15) > 1), 8);
  };

  Models.swatch = R => R.at(0, 0, Math.PI, B => {
    B.plate(290, 150, P.grass, 20); const N = B.hi ? 72 : 30, M = B.hi ? 18 : 10, w = P.wood, sk = [mat('#e9ece8', .25, .2), mat('#a9c3c9', .12, .5), mat('#d8dcd8', .4)];
    // snake-like vault, 240 m along its spine
    const spine = t => { const a = t * 1.15; return [-112 + 208 * t + Math.sin(t * PI) * 6, 34 - 62 * Math.pow(Math.sin(a * 1.36), 2)]; }, pt = (t, v) => { const p = spine(t), q = spine(t + .004), dx = q[0] - p[0], dz = q[1] - p[1], l = Math.hypot(dx, dz), hw = 17.5 * Math.min(1, .3 + 5 * t) * (t > .86 ? mix(1, .55, (t - .86) / .14) : 1), H = 27 * Math.min(1, .2 + 3.6 * t) * (t > .8 ? mix(1, .62, (t - .8) / .2) : 1), a = PI * v, c = Math.cos(a), s = Math.pow(Math.sin(a), .75); return [p[0] - dz / l * c * hw, s * H, p[1] + dx / l * c * hw]; };
    for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = pt(i / N, j / M), b = pt((i + 1) / N, j / M), c = pt((i + 1) / N, (j + 1) / M), d = pt(i / N, (j + 1) / M); B.quad(sk[(i * 3 + j * 5 + (i * j) % 3) % 5 < 3 ? 0 : (i + j) % 2 + 1], a, d, c, b); if (B.hi || (i + j) % 2 === 0) { B.beam(a, c, .42, w, .7); B.beam(b, d, .42, w, .7); } }
    for (const t of [0, 1]) for (let j = 1; j < M; j++) { const o = pt(t, 0), a = pt(t, j / M), b = pt(t, (j + 1) / M); t ? B.tri(sk[1], o, b, a) : B.tri(sk[1], o, a, b); }
    const e = spine(1); B.at(e[0] + 16, e[1] + 18, -PI / 2, b => { b.ext(rect(80, 17), 6, 28, fac('#7f9aa0', '#d1a673', { h: 5, w: 4, s: .16, m: .14 }), { bottom: true, capM: P.white }); for (let i = 0; i < 9; i++) for (const s of [-7, 7]) b.cyl(-36 + i * 9, s, 0, 6, .6, .6, P.wood, 8); });
    B.box(70, 26, 20, 40, 0, 52, fac('#89a3a8', '#d1a673', { h: 5, w: 4, s: .14, m: .12 }), { capM: P.solar }); B.trees(S.scatter(B.hi ? 90 : 40, [138, 68], (x, z) => { for (let t = 0; t <= 1; t += .05) { const p = spine(t); if (Math.hypot(x - p[0], z - p[1]) < 28) return false; } return !(x > 0 && z > 36) && x < 84; }), 10);
  });

  // ---------- Middle East ----------
  Models.aldar = B => {
    B.plate(190, 130, P.plate, 40); const n = B.n(80), G = fac('#6e97a8', '#a9bcc4', { h: 4, w: 2, s: .06, m: .04, gr: .07 }), R = 60.5, cy = 60.5, K = B.hi ? 12 : 7;
    // two convex dishes back to back with a recessed glass strip between
    const y0 = 5, rim = (r, a) => [Math.cos(a) * r, Math.max(y0 - 5, cy + Math.sin(a) * r)], dish = (s) => { for (let k = 0; k < K; k++) for (let i = 0; i < n; i++) { const r0 = R * k / K, r1 = R * (k + 1) / K, a = i / n * 2 * PI, b = (i + 1) / n * 2 * PI, z = r => s * (4 + 14 * Math.sqrt(Math.max(0, 1 - (r / (R * 1.03)) ** 2))), v = (r, t) => { const q = rim(r, t); return [q[0], q[1], z(r)]; }, nm = q => { const u = q[2] * s - 4, e = new THREE.Vector3(q[0] / R / R, (q[1] - cy) / R / R, s * u / 196).normalize(); return e.toArray(); }, uv = q => [q[0] / 16, q[1] / 32]; const A = v(r0, a), C = v(r1, a), D = v(r1, b), E = v(r0, b), t = (x, y, w) => s > 0 ? B.tri(G, x, y, w, nm(x), nm(y), nm(w), uv(x), uv(y), uv(w)) : B.tri(G, x, w, y, nm(x), nm(w), nm(y), uv(x), uv(w), uv(y)); t(A, C, D); if (k) t(A, D, E); } }; dish(1); dish(-1);
    for (let i = 0; i < n; i++) { const a = i / n * 2 * PI, b = (i + 1) / n * 2 * PI, p = rim(R - 2.5, a), q = rim(R - 2.5, b); B.quad(P.dark, [p[0], p[1], 5], [p[0], p[1], -5], [q[0], q[1], -5], [q[0], q[1], 5]); for (const s of [-1, 1]) { const u = rim(R, a), v = rim(R, b); B.beam([u[0], u[1], s * 5.6], [v[0], v[1], s * 5.6], 1.5, P.white, 2.4); } }
    // diamond grid
    const zf = (x, y) => { const r = Math.hypot(x, y - cy); return r > R - .6 ? null : 4.3 + 14 * Math.sqrt(1 - (r / (R * 1.03)) ** 2); }, st = 11, m = B.hi ? 5 : 2; for (const s of [-1, 1]) for (let i = -8; i <= 8; i++) for (let j = 0; j < 12; j++) for (const d of [-1, 1]) { const x0 = (i + (j % 2) / 2) * st, yb = j * st; let pr = null; for (let k = 0; k <= m; k++) { const x = x0 + d * st / 2 * k / m, y = yb + st * k / m, z = zf(x, y), q = z === null ? null : [x, y, s * z]; if (pr && q) B.beam(pr, q, .7, P.steel); pr = q; } }
    B.ext(rrect(120, 64, 28), 0, 5, P.stone, { capM: P.plate }); B.row(-86, 56, 86, 56, 14, 8); B.row(-86, -56, 86, -56, 14, 8);
  };

  Models.adnoc = B => {
    B.plate(170, 130); const St = mat('#c8bfb0', .45, .1), G = fac('#54707d', '#98a6ab', { h: 4.7, w: 1.7, s: .14, m: .07 }), D = 30, n = B.n(14);
    // granite portal frame, open at the foot, one shoulder curved, wrapped round a glass slab
    const out = [[-39, 0], [-39, 342]], inn = [[-28, 0], [-28, 328]]; for (let i = 0; i <= n; i++) { const a = PI / 2 * (1 - i / n); out.push([9 + Math.cos(a) * 30, 312 + Math.sin(a) * 30]); inn.push([10 + Math.cos(a) * 18, 310 + Math.sin(a) * 18]); } out.push([39, 0]); inn.push([28, 0]);
    for (let i = 0; i < out.length - 1; i++) { const a = out[i], b = out[i + 1], c = inn[i], d = inn[i + 1], h = D / 2; B.quad(St, [a[0], a[1], -h], [a[0], a[1], h], [b[0], b[1], h], [b[0], b[1], -h]); B.quad(St, [c[0], c[1], h], [c[0], c[1], -h], [d[0], d[1], -h], [d[0], d[1], h]); B.quad(St, [a[0], a[1], h], [c[0], c[1], h], [d[0], d[1], h], [b[0], b[1], h]); B.quad(St, [a[0], a[1], -h], [b[0], b[1], -h], [d[0], d[1], -h], [c[0], c[1], -h]); }
    B.ext(rect(56, 23), 22, 308, G, { bottom: true, led: 4.7, lo: .3, lh: .3, lm: P.steel, capM: P.dark }); B.ext(xf(rect(38, 20), { x: -9 }), 308, 327.9, G, { capM: P.dark });
    [100, 200].forEach(y => B.box(56.6, 3, 24, 0, y, 0, P.dark)); B.ext(rect(54, 20), 0, 22, P.glass, { cap: false }); B.cyl(-22, 0, 342, 344, 11, 11, P.white, 32); B.box(110, 14, 28, 10, 0, 42, G, { led: 4.7, lo: .8, lm: St }); B.row(-76, -52, 76, -52, 12, 8);
  };

  Models.kingdom = B => {
    B.plate(230, 130); const n = B.hi ? 72 : 36, G = fac('#8aa7b5', '#cfd9dd', { h: 4.3, w: 1.6, s: .1, m: .05, gr: .06 }), a = 35, b = 18, Y = 190, H = 302.3;
    B.ext(circ(a, n, b), 0, Y, G, { cap: false, led: 4.3, lo: .12, lh: .2, lm: P.steel });
    // the inverted arch: at each height the ellipse is split by a widening gap
    const gap = y => { const t = (y - Y) / (H - 10 - Y); return t <= 0 ? 0 : 27.5 * Math.pow(Math.min(1, t), .42); }, R = B.hi ? 22 : 10, half = (s, g, m = 20) => { const t = Math.acos(Math.min(.995, g / a)), o = []; for (let i = 0; i <= m; i++) { const q = -t + 2 * t * i / m; o.push([s * Math.cos(q) * a, s * Math.sin(q) * b]); } return o; };
    const lv = Array.from({ length: R + 1 }, (_, i) => Y + (H - Y) * Math.pow(i / R, 1.7)); for (const s of [-1, 1]) B.loft(lv.map(y => ({ y, p: half(s, gap(y)) })), G, { crease: .9, capM: P.steel });
    B.box(57, 7, 7, 0, H - 9, 0, P.steel); B.box(57, 1, 9, 0, H - 2, 0, P.white); B.ext(circ(48, n, 30), 0, 13, P.stone, { capM: P.plate });
    for (const s of [-1, 1]) B.loft([{ y: 0, p: xf(rrect(74, 60, 20), { x: s * 72 }) }, { y: 22, p: xf(rrect(70, 56, 18), { x: s * 72 }) }], fac('#7f959d', '#d9cfbd', { h: 7, w: 5, s: .5, m: .5 }), { capM: P.stone }); B.row(-108, 56, 108, 56, 18, 8);
  };

  // ---------- Asia ----------
  Models.petronas = B => {
    B.plate(200, 130, P.plate, 20); const n = B.hi ? 96 : 48, G = fac('#6f8790', '#c5cbcd', { h: 4, w: 2, s: .42, m: .04, fm: .75, fr: .3 }), st = P.steel;
    // two overlapping squares plus eight quarter-round bays
    const star = polar(t => { const q = x => 1 / Math.max(Math.abs(Math.cos(x)), Math.abs(Math.sin(x))), v = Math.max(q(t), q(t + PI / 4)), u = ((t - PI / 8) % (PI / 4) + PI / 4) % (PI / 4), d = u > PI / 8 ? u - PI / 4 : u, c = 1.082, r = .17, D = r * r - (c * Math.sin(d)) ** 2; return D > 0 ? Math.max(v, c * Math.cos(d) + Math.sqrt(D)) : v; }, n);
    const tower = b => { [[16.3, 0, 246], [15, 246, 300], [13, 300, 340], [10.4, 340, 361], [7.4, 361, 376]].forEach(([s, y0, y1], i) => { const p = xf(star, { s }); b.ext(p, y0, y1, G, { led: 4, lo: .7, lh: .55, lm: st, capM: st }); b.band(p, y1 - 1, .9, 1.2, st); });
      b.loft([{ y: 376, p: circ(6.4, B.n(24)) }, { y: 392, p: circ(3.4, B.n(24)) }, { y: 408, p: circ(1.6, B.n(24)) }], st); for (let y = 380; y < 408; y += 4) b.cyl(0, 0, y, y + .5, 6.6 - (y - 376) * .15, 6.6 - (y - 376) * .15, st, 20); b.cyl(0, 0, 408, 444, .9, .45, st, 10); b.ball(0, 446, 0, 1.9, st, 16); b.cyl(0, 0, 447, 451.9, .4, .1, st, 8);
      b.cyl(0, -24.5, 0, 178, 11, 11, G, 32, { led: 4, lo: .6, lh: .55, lm: st, capM: st }); };
    for (const s of [-1, 1]) B.at(s * 51, 0, 0, tower);
    B.box(58, 4, 5, 0, 170, 0, P.white); B.box(58, 3.6, 4.6, 0, 174.4, 0, P.glass); B.box(58, .7, 5.4, 0, 178, 0, st); for (const s of [-1, 1]) for (const z of [-1.4, 1.4]) B.beam([s * 33.5, 118, z], [s * 1.5, 169.5, z], 1.5, st); B.ball(0, 169, 0, 1.8, st, 12);
    B.ext(rrect(168, 74, 20), 0, 16, P.stone, { capM: P.plate }); B.ext(xf(rrect(120, 26, 12), { z: 44 }), 0, 24, fac('#8a9ea5', '#cfc4b0', { h: 6, w: 4, s: .4 })); B.row(-92, 60, 92, 60, 16, 9);
  };

  Models.hsbc = B => {
    B.plate(100, 100); const st = mat('#a9b0b4', .35, .7), G = fac('#4e626d', '#a2aaae', { h: 3.95, w: 1.2, s: .24, m: .12, fm: .6 }), X = [-22, 22], W = 68;
    // three slabs of different heights hung from eight masts
    const bay = [[-17, 128, 0], [0, 178.8, 0], [17, 156, 0]]; bay.forEach(([z, h]) => { B.ext(xf(rect(W - 14, 15), { z }), 13, h - 8, G, { bottom: true, led: 3.95, lo: .2, lh: .4, lm: st, capM: P.dark }); });
    const tiers = [38, 68, 95, 120, 143, 163]; for (const [z, h] of bay) for (const f of [-7.8, 7.8]) { for (const x of X) for (const o of [-2.4, 2.4]) { B.cyl(x + o, z + f, 0, h, .75, .6, st, 10); if (B.hi) for (let y = 8; y < h; y += 7.9) B.beam([x - 2.4, y, z + f], [x + 2.4, y, z + f], .6, st); }
      for (const y of tiers) if (y < h - 2) for (const x of X) for (const s of [-1, 1]) { const e = x + s * (s * x > 0 ? 12 : 19.6); B.beam([x + s * 2.4, y + 8, z + f], [e, y, z + f], 1, st); B.beam([x + s * 2.4, y, z + f], [e, y, z + f], .8, st); B.beam([e, y, z + f], [e, y - 24 < 13 ? 13 : y - 24, z + f], .35, st); } }
    // stair and service towers on both flanks
    for (const s of [-1, 1]) for (const [z, h] of [[-19, 118], [-7, 150], [7, 168], [19, 146]]) { B.box(7, h, 9, s * 31, 0, z, G, { led: 3.95, lo: .25, lm: st }); if (z < 0) B.box(4, h - 6, 5, s * 36, 0, z, st); }
    for (const x of X) { B.beam([x, 178, 0], [x, 178, 0], 1, st); B.box(8, 4, 5, x, 176, 0, P.dark); B.beam([x, 180, 0], [x + 13, 185, 0], .8, st); B.beam([x, 180, 0], [x, 188, 0], .6, st); B.beam([x, 188, 0], [x + 13, 185, 0], .3, st); } B.row(-46, 44, 46, 44, 8, 7);
  };

  Models.boc = B => {
    B.plate(100, 100); const G = fac('#6f93a8', '#93aab7', { h: 4, w: 1.3, s: .08, m: .05, gr: .06, gm: .85 }), w = 26, C = [0, 0], q = [[-w, -w], [w, -w], [w, w], [-w, w]], top = [307, 203, 255, 151], X = mat('#dfe5e8', .3, .6), pod = P.granite;
    B.ext(rect(58, 58), 0, 16, pod, { capM: P.roof });
    // a square cut into four triangular shafts, each ending in a sloping glass roof
    [0, 1, 2, 3].forEach(i => { const a = q[i], b = q[(i + 1) % 4], h = top[i], f = 52 * .5; B.loft([{ y: 16, p: [a, b, C] }, { y: h - f, p: [[a[0], a[1], h - f], [b[0], b[1], h - f], [0, 0, h]] }], G, { capM: G, led: 0 });
      const o = [(a[0] + b[0]) / 2 / w * .3, (a[1] + b[1]) / 2 / w * .3], v = (p, y) => [p[0] + o[0], y, p[1] + o[1]]; for (let y = 48; y < h - f - 2; y += 52) { const e = Math.min(y + 52, h - f); B.beam(v(a, y), v(b, e), 1.2, X); B.beam(v(b, y), v(a, e), 1.2, X); } B.beam(v(a, 48), v(b, 48), 1.2, X); B.beam(v(a, 16), v(b, 16), 1.2, X); B.beam(v(a, h - f), v(b, h - f), 1.2, X); for (const p of [a, b]) { B.beam([p[0], 16, p[1]], [p[0], h - f, p[1]], 1.3, X); B.beam([p[0], h - f, p[1]], [0, h, 0], 1.2, X); } });
    B.beam([0, 151, 0], [0, 307, 0], 1.3, X); for (const s of [-1, 1]) { B.cyl(s * 5, -5, 300, 330, .9, .7, X, 10); B.cyl(s * 5, -5, 330, 367, .5, .15, X, 8); } B.row(-46, 45, 46, 45, 8, 8); B.ext(xf(rrect(12, 60, 4), { x: 41 }), 0, .4, P.water, { capM: P.water });
  };

  Models.samsung = B => {
    B.plate(190, 150); const G = fac('#587c90', '#b9c6cc', { h: 4.5, w: 1.5, s: .12, m: .06 }), G2 = fac('#7197a8', '#cbd6da', { h: 4.5, w: 1.5, s: .12, m: .06 });
    // three towers built from interlocking, notched boxes
    const t = (x, z, r, h, w, d) => B.at(x, z, r, b => { const o = { bottom: true, led: 4.5, lo: .15, lh: .25, lm: P.steel, capM: P.dark }; b.ext(xf(rect(w * .56, d), { x: -w * .22 }), 0, h, G, o); b.ext(xf(rect(w * .52, d * .9), { x: w * .26 }), 0, h * .34, G2, o); b.ext(xf(rect(w * .44, d * .86), { x: w * .24, z: -d * .04 }), h * .37, h * .68, G2, o); b.ext(xf(rect(w * .5, d * .94), { x: w * .25, z: d * .05 }), h * .71, h * .93, G2, o); b.box(w * .4, 6, d * .4, -w * .2, h, 0, P.dark); });
    t(-44, -22, 0, 197, 44, 40); t(38, -34, PI / 2, 148, 40, 36); t(44, 32, PI, 126, 40, 34); B.ext(xf(rrect(60, 34, 8), { x: -44, z: 38 }), 0, 13, P.glass, { capM: P.white }); B.row(-86, 66, 86, 66, 13, 8); B.trees([[0, 10], [-4, 22], [4, 34], [-6, 46], [2, 54]], 9);
  };

  Models.lotte = B => {
    B.plate(230, 190); const G = fac('#8ba9b7', '#e6eaeb', { h: 4.4, w: 1.8, s: .12, m: .08, gr: .12 }), n = B.hi ? 12 : 5, H = 555;
    const f = y => { const t = y / H, w = 70 * (1 - .28 * t - .42 * t ** 3); return w; }, half = (y, s) => { const w = f(y), t = y / H, g = t > .84 ? (t - .84) / .16 * 7 : .7, r = w * .34, o = [[s * g, -w / 2 * .97]]; const A = (cx, cz, a0) => { for (let i = 0; i <= n; i++) { const a = a0 + PI / 2 * i / n; o.push([cx + Math.cos(a) * r, cz + Math.sin(a) * r]); } }; if (s > 0) { A(w / 2 - r, -w / 2 + r, -PI / 2); A(w / 2 - r, w / 2 - r, 0); o.push([g, w / 2 * .97]); } else { o.length = 0; o.push([-g, w / 2 * .97]); A(-w / 2 + r, w / 2 - r, PI / 2); A(-w / 2 + r, -w / 2 + r, PI); o.push([-g, -w / 2 * .97]); } return o; };
    // two leaves joined by a seam that opens into the lantern at the top
    for (const s of [-1, 1]) B.loft(steps(y => half(y, s), 0, H, 26), G, { led: 4.4, lo: .3, lh: .3, lm: P.white, fin: 5.4, fd: .5, fw: .3, fm: P.white, capM: P.white });
    B.loft(steps(y => rect(2, f(y) * .9), 0, 500, 12), P.dark); for (let y = 478; y < 548; y += 8) { const w = f(y); for (const z of [-1, 1]) { B.beam([-6, y, z * w * .4], [6, y + 8, z * w * .4], .7, P.white); B.beam([6, y, z * w * .4], [-6, y + 8, z * w * .4], .7, P.white); } }
    B.ext(xf(rrect(190, 70, 20), { z: 56 }), 0, 44, fac('#8c9ca3', '#d9d2c4', { h: 6, w: 5, s: .5, m: .3 }), { capM: P.grass, led: 11, lo: .6 }); B.row(-104, -84, 104, -84, 18, 9); B.trees(S.scatter(B.hi ? 40 : 14, [105, 60], (x, z) => Math.abs(x) > 52 && z < 10, 8), 9);
  };

  Models.amore = B => {
    B.plate(160, 150); const W = mat('#eef0ef', .4, .1), G = fac('#6c8892', '#dfe4e4', { h: 4.8, w: 2.6, s: .1, m: .06 }), a = 50, H = 110, c = 20;
    // pure cube with a courtyard and three hanging gardens cut through its sides
    const o = [[-1, 24, 48, 0], [1, 56, 82, 1], [1, 70, 96, 2]], seg = (y0, y1, holes) => { for (let i = 0; i < 4; i++) B.at(0, 0, i * PI / 2, b => { const z = (a + c) / 2, d = a - c; if (holes.includes(i)) for (const s of [-1, 1]) b.ext(xf(rect(16, d), { x: s * 42, z }), y0, y1, G, { bottom: true, capM: P.grass }); else b.ext(xf(rect(100, d), { z }), y0, y1, G, { bottom: true, capM: P.grass }); }); };
    seg(6, 24, []); seg(24, 50, [0]); seg(50, 58, []); seg(58, 84, [1]); seg(84, 88, []); seg(88, 104, [2]); seg(104, H, []); B.ext(rect(92, 92), 0, 6, P.glass, { capM: P.grass }); const hs = [[24, 50], [58, 84], null, [88, 104]];
    for (let i = 0; i < 4; i++) B.at(0, 0, i * PI / 2, b => { const g = B.hi ? 1.7 : 5, h = [[24, 50], [58, 84], [88, 104], null][i]; for (let x = -a; x <= a + .01; x += g) { const f = (y0, y1) => b.beam([x, y0, a + 1], [x, y1, a + 1], B.hi ? .5 : 1.2, W, 1.6); if (h && Math.abs(x) < 34) { f(6, h[0]); if (h[1] < 104) f(h[1], H); } else f(6, H); } b.beam([-a - 1, H, a + 1], [a + 1, H, a + 1], 1.6, W); b.beam([-a - 1, 6, a + 1], [a + 1, 6, a + 1], 1.6, W); if (h) { b.beam([-34, h[0], a], [34, h[0], a], 1.6, W); b.beam([-34, h[1], a], [34, h[1], a], 1.6, W); if (B.hi) b.at(0, 0, 0, t => [-24, -12, 0, 12, 24].forEach(x => t.tree(x, 38, 8)), h[0]); } });
    B.row(-74, 66, 74, 66, 12, 9); B.row(-74, -66, 74, -66, 12, 9);
  };

  Models.pingan = B => {
    B.plate(170, 160); const G = fac('#7391a0', '#c3ccd0', { h: 4.6, w: 1.5, s: .12, m: .08, gr: .1 }), st = P.steel, k = y => y < 90 ? mix(1.06, 1, y / 90) : mix(1, .74, Math.pow((y - 90) / 450, 1.25)), p = y => cham(56 * k(y), 56 * k(y), 8 * k(y));
    B.loft(steps(p, 0, 540, 14), G, { led: 4.6, lo: .15, lh: .3, lm: st, capM: st }); B.loft([{ y: 540, p: p(540) }, { y: 562, p: xf(p(540), { s: .82 }) }, { y: 592, p: xf(p(540), { s: .1 }) }, { y: 599.1, p: xf(p(540), { s: .02 }) }], G, {});
    // eight limestone-and-steel mega columns converging at the spire
    const at = (i, y) => { const s = k(Math.min(y, 540)), u = 28.6 * s, v = 14 * s, q = [[v, u], [-v, u], [v, -u], [-v, -u], [u, v], [u, -v], [-u, v], [-u, -v]][i], e = y > 540 ? mix(1, .1, Math.pow((y - 540) / 56, .9)) : 1; return [q[0] * e, y, q[1] * e]; };
    for (let i = 0; i < 8; i++) for (let y = 0; y < 594; y += 27) B.beam(at(i, y), at(i, Math.min(594, y + 27)), y > 530 ? 2 : 3.2, mat('#cfcac0', .4, .5)); if (B.hi) for (let i = 0; i < 4; i++) for (let y = 0; y < 540; y += 60) { const a = at(i * 2, y), b = at(i * 2 + 1, y + 60), c = at(i * 2 + 1, y), d = at(i * 2, y + 60); B.beam(a, b, .8, st); B.beam(c, d, .8, st); }
    [120, 230, 340, 440, 530].forEach(y => B.band(p(y), y, .4, 5, st)); B.ext(xf(rect(120, 44), { x: 14, z: 50 }), 0, 46, fac('#80959d', '#c9c3b6', { h: 6, w: 4, s: .3, m: .2 }), { led: 11.5, lo: .5, capM: P.grass }); B.row(-76, -70, 76, -70, 13, 8);
  };

  Models.citic = B => {
    B.plate(170, 160); const G = fac('#7b95a4', '#c9d1d5', { h: 4.6, w: 1.5, s: .12, m: .07, gr: .1 }), K = [[0, 78], [60, 70], [150, 61], [260, 55], [360, 54], [440, 58], [528, 69]], wd = y => { let i = 0; while (i < K.length - 2 && K[i + 1][0] < y) i++; let t = (y - K[i][0]) / (K[i + 1][0] - K[i][0]); t = t * t * (3 - 2 * t) * .35 + t * .65; return mix(K[i][1], K[i + 1][1], t); }, p = y => { const w = wd(y); return rrect(w, w, w * .17, B.hi ? 7 : 3); };
    // ritual-vessel profile: wide foot, narrow waist, flared top
    B.loft(steps(p, 0, 510, 30), G, { led: 4.6, lo: .2, lh: .25, lm: P.steel, fin: 4.6, fd: .55, fw: .35, fm: P.steel, capM: P.dark }); B.loft(steps(p, 510, 528, 3), mat('#a9c0cb', .1, .6), { fin: 2.3, fd: .55, fw: .4, fm: P.steel, capM: P.dark }); for (let i = 0; i < 4; i++) B.at(0, 0, i * PI / 2, b => { const n = 10; for (let k = 0; k < n; k++) { const x0 = -26 + 52 * k / n, x1 = -26 + 52 * (k + 1) / n, y = x => 7 + 15 * Math.cos(x / 27 * PI / 2); b.beam([x0, y(x0), 40.4], [x1, y(x1), 40.4], 1.6, P.white); } }); B.row(-78, 72, 78, 72, 14, 9); B.row(-78, -72, 78, -72, 14, 9);
  };

  Models.tencent = B => {
    B.plate(190, 150); const G = fac('#6d93a5', '#d3dde0', { h: 4.8, w: 1.7, s: .1, m: .05 }), o = { led: 4.8, lo: .9, lh: .22, lm: P.white, capM: P.dark }, br = fac('#8fb0bd', '#eef1f1', { h: 4.8, w: 2.4, s: .1, m: .06 });
    B.at(-46, 0, .1, b => { b.ext(rect(42, 58), 0, 248, G, o); b.box(26, 5, 36, 0, 248, 0, P.dark); }); B.at(46, 0, -.1, b => { b.ext(rect(42, 56), 0, 194, G, o); b.box(26, 5, 34, 0, 194, 0, P.dark); });
    // three thick links: culture at the foot, health in the middle, knowledge at the top
    const link = (y0, y1, d, z, sk) => B.loft([{ y: y0, p: [[-28, z - d / 2], [28, z - d / 2 + sk], [28, z + d / 2 + sk], [-28, z + d / 2]] }, { y: y1, p: [[-28, z - d / 2 - 4], [28, z - d / 2 + sk + 3], [28, z + d / 2 + sk + 3], [-28, z + d / 2 - 4]] }], br, { bottom: true, capM: P.grass, led: 4.8, lo: .5, lm: P.white }); link(0, 26, 62, 4, -6); link(98, 122, 44, -4, 6); link(163, 182, 40, 5, -8);
    if (B.hi) B.at(0, 0, 0, b => [[-16, -10], [-4, 4], [10, -4], [16, 10]].forEach(q => b.tree(...q, 7)), 122); B.row(-86, 62, 86, 62, 14, 8);
  };

  Models.cctv = B => {
    B.plate(230, 220); const G = fac('#5f7078', '#79878d', { h: 4.3, w: 2.2, s: .1, m: .05, gr: .12 }), D = mat('#aab4b8', .35, .7), H1 = 234, H2 = 210, o = { capM: G };
    // two leaning towers joined at the foot and again, on the other side, at the top
    const c = (x, z, w, d, y) => xf(rect(w, d), { x, z }).map(q => [...q, y]); const r1 = t => [mix(-52, -32, t), mix(44, 26, t)], r2 = t => [mix(52, 32, t), mix(-44, -26, t)];
    const A = t => ({ y: H1 * t, p: xf(rect(44, 52), { x: r1(t)[0], z: r1(t)[1] }) }), C = t => ({ y: H2 * t, p: xf(rect(44, 52), { x: r2(t)[0], z: r2(t)[1] }) }); B.loft([A(0), A(1)], G, { capM: P.dark }); B.loft([C(0), C(1)], G, { capM: P.dark });
    const slope = (x, z, a, b) => { const t = Math.max(0, Math.min(1, ((x + 54) + (52 - z)) / 214)); return mix(a, b, t); }, top = [[-10, 0], [10.05, 0], [10.05, -52], [54, -52], [54, 52], [-10.05, 52]]; const V = (y) => top.map(([x, z]) => [x, z, y(x, z)]);
    B.loft([{ y: 170, p: V((x, z) => mix(180, 156, (x + 54) / 108)) }, { y: H1, p: V((x, z) => mix(H1, H2, Math.max(0, Math.min(1, (x + 10) / 64 * .5 + (52 - z) / 104 * .5)))) }], G, { bottom: true, capM: P.dark });
    const foot = [[-74, -70], [74, -70], [74, -18], [-30, -18], [-30, 70], [-74, 70]]; B.loft([{ y: 0, p: foot }, { y: 38, p: foot.map(([x, z]) => [x * .985, z * .985, 40 - (x + 74) * .08]) }], G, { capM: P.dark });
    // irregular diagonal net, denser where the loads are higher
    const net = (s, nu, nv) => B.lattice(s, nu, nv, .8, D, .3); net([A(.17), A(1)], B.hi ? 22 : 12, B.hi ? 16 : 8); net([C(.17), C(1)], B.hi ? 22 : 12, B.hi ? 14 : 7);
    const F = (a, b, ya0, ya1, yb0, yb1, n, m, ox, oz) => { const P3 = (u, v) => [mix(a[0], b[0], u) + ox, mix(mix(ya0, yb0, u), mix(ya1, yb1, u), v), mix(a[1], b[1], u) + oz]; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { B.beam(P3(i / n, j / m), P3((i + 1) / n, (j + 1) / m), .8, D); B.beam(P3((i + 1) / n, j / m), P3(i / n, (j + 1) / m), .8, D); } }; F([-10, 52], [54, 52], 170, 234, 156, 222, 6, 5, 0, .3); F([54, 52], [54, -52], 156, 222, 156, 210, 9, 5, .3, 0); F([-74, 70], [-74, -70], 0, 40, 0, 40, 10, 3, -.3, 0); F([-74, -70], [74, -70], 0, 40, 0, 28, 11, 3, 0, -.3);
    B.box(60, 30, 40, 70, 0, 66, fac('#66777f', '#8d999e', { h: 5, w: 3 })); B.row(-106, 100, 106, 100, 18, 9);
  };

  Models.crland = B => {
    B.plate(130, 130, P.plate, 30); const n = 56, G = fac('#8fa9b5', '#c6d0d4', { h: 4.5, w: 1.5, s: .1, m: .05 }), H = 392.5, r = y => { const t = y / H; return t < .06 ? mix(30, 34, t / .06) : 34 * Math.pow(Math.max(0, 1 - Math.pow((t - .06) / .94, 2.9)), .62) + .05; }, p = y => circ(r(y), B.hi ? 56 : 28);
    // bamboo-shoot profile: 56 slim ribs drawn together at the tip
    B.loft(steps(p, 0, 331, 24), G, { led: 4.5, lo: .15, lh: .25, lm: P.steel }); B.loft(steps(p, 331, H, 14), mat('#b8ccd4', .1, .55)); const N = B.hi ? 56 : 28, st = mat('#d6dcde', .28, .75), Y = [0, 23]; for (let y = 23; y < 300; y += 28) Y.push(y + 28); Y.push(320, 335, 350, 362, 373, 382, 388, H);
    for (let k = 0; k < N; k++) for (let i = 1; i < Y.length - 1; i++) { const a = k / N * 2 * PI, f = y => [Math.cos(a) * (r(y) + .35), y, Math.sin(a) * (r(y) + .35)]; B.beam(f(Y[i]), f(Y[i + 1]), Y[i] > 330 ? .5 : .9, st); } for (let k = 0; k < 28; k++) for (const d of [-.5, .5]) { const a = k / 28 * 2 * PI, b = (k + d) / 28 * 2 * PI; B.beam([Math.cos(a) * 31, 0, Math.sin(a) * 31], [Math.cos(b) * (r(23) + .4), 23, Math.sin(b) * (r(23) + .4)], 1, st); }
    B.ext(xf(rrect(60, 26, 10), { x: 20, z: 48 }), 0, 18, P.glass, { capM: P.grass }); B.trees(S.scatter(B.hi ? 60 : 24, [60, 60], (x, z) => Math.hypot(x, z) > 46 && !(z > 30 && x > -14 && x < 54)), 8);
  };

  Models.dji = B => {
    B.plate(190, 120); const G = fac('#7e9dab', '#e4e8e9', { h: 4.6, w: 1.6, s: .1, m: .06 }), co = mat('#c9ccca', .55, .2), W = P.white;
    // two cores, each carrying six glass boxes hung to alternate sides
    const block = (b, x, z, w, d, y0, y1) => { b.ext(xf(rect(w, d), { x, z }), y0, y1, G, { bottom: true, led: 4.6, lo: .15, lh: .25, lm: P.steel, capM: P.grass }); for (const s of [-1, 1]) { const Z = z + s * (d / 2 + .5), n = Math.max(1, Math.round((y1 - y0) / 34)); for (let i = 0; i < n; i++) { const a = mix(y0, y1, i / n), e = mix(y0, y1, (i + 1) / n); b.beam([x, a, Z], [x - w / 2, e, Z], 1, W); b.beam([x, a, Z], [x + w / 2, e, Z], 1, W); } for (const y of [y0, y1]) b.beam([x - w / 2, y, Z], [x + w / 2, y, Z], 1, W); } };
    const tw = (X, h, L) => B.at(X, 0, 0, b => { b.ext(rect(18, 34), 0, h, co, { fin: 1.6, fd: .4, fw: .3, fm: W, capM: P.dark }); L.forEach(q => block(b, ...q)); }); tw(-52, 212, [[-20, 0, 22, 40, 34, 92], [20, 0, 22, 40, 22, 68], [20, 0, 22, 40, 116, 160], [-20, 0, 22, 40, 104, 150], [-20, 0, 22, 40, 162, 200], [20, 0, 22, 40, 170, 206]]); tw(52, 194, [[20, 0, 22, 40, 28, 84], [-20, 0, 22, 40, 40, 92], [20, 0, 22, 40, 96, 140], [-20, 0, 22, 40, 118, 158], [20, 0, 22, 40, 152, 188], [-20, 0, 22, 40, 166, 182]]);
    const y = 105, z = 0; B.box(86, .8, 4, 0, y, z, W); for (const s of [-1, 1]) for (let i = 0; i < 12; i++) { const f = x => y + 1 + 11 * (x / 43) ** 2, a = -43 + i * 86 / 12, e = a + 86 / 12; B.beam([a, f(a), s * 2], [e, f(e), s * 2], .4, W); B.beam([a, y, s * 2], [a, f(a), s * 2], .2, W); }
    B.ext(rrect(168, 70, 16), 0, 7, P.glass, { capM: P.grass }); B.row(-86, 50, 86, 50, 14, 8); B.row(-86, -50, 86, -50, 14, 8);
  };

  Models.fujitv = B => {
    B.plate(260, 130); const al = mat('#c0c8cc', .35, .75), G = fac('#5c7784', '#bcc5c9', { h: 4.2, w: 2.2, s: .3, m: .16, fm: .6 }), ti = mat('#ccd3d6', .22, .9);
    // two blocks tied by three-storey corridors, forming an open grid round a titanium sphere
    B.ext(rect(212, 72), 0, 32, G, { led: 4.2, lo: .5, lm: al, capM: P.plate }); B.box(60, 91, 44, 73, 32, -4, G, { led: 4.2, lo: .4, lm: al, capM: P.dark }); B.box(36, 91, 44, -85, 32, -4, G, { led: 4.2, lo: .4, lm: al, capM: P.dark });
    for (const y of [52, 78, 104]) for (const z of [-10, 2]) B.box(112, 11, 7, -11, y, z, G, { led: 3.6, lo: .5, lm: al, capM: al }); for (const x of [-52, -32, -12, 8, 28]) for (const z of [-13, -7, -1, 5]) B.beam([x, 32, z], [x, 119, z], 1.7, al); for (const z of [-10, 2]) B.box(130, 4, 8, -11, 119, z, al);
    B.ball(20, 98, -4, 16, ti, 48); if (B.hi) for (let i = 1; i < 8; i++) { const a = PI * i / 8, r = 16.06 * Math.sin(a), p = xf(circ(r, 40), { x: 20, z: -4 }); B.band(p, 98 + Math.cos(a) * 16, .1, .15, P.dark); }
    for (let i = 0; i < 14; i++) B.box(34, 1.6, 5, -30, i * 2.3, 60 - i * 2, P.stone); B.row(20, 54, 122, 54, 10, 8); B.cyl(73, -4, 123, 146, .8, .3, P.red, 8);
  };

  Models.ocbc = B => {
    B.plate(100, 80); const C = mat('#c9c2b4', .85), G = fac('#414d55', '#a59e90', { h: 3.7, w: 1.5, s: .28, m: .16 }), n = B.n(20);
    // two half-round concrete cores carrying three stacks of offices
    for (const s of [-1, 1]) { const o = [[s * 23, -s * 13]]; for (let i = 0; i <= n; i++) { const a = -PI / 2 + PI * i / n; o.push([s * (25 + Math.cos(a) * 12.5), s * Math.sin(a) * 12.5]); } o.push([s * 23, s * 13]); B.ext(o, 0, 197.7, C, { capM: C }); }
    [[24, 74], [82, 132], [140, 188]].forEach(([a, b]) => { B.ext(rect(46, 27), a, b, G, { bottom: true, led: 3.7, lo: .3, lh: .5, lm: C, capM: C }); for (const s of [-1, 1]) { B.box(50, 5, 2, 0, a - 4, s * 13, C); } }); B.box(46, 6, 24, 0, 190, 0, C); B.box(76, 14, 44, 0, 0, 2, C); B.box(66, 5, 45, 0, 3, 2, P.dark); B.row(-44, 34, 44, 34, 8, 8);
  };

  Models.infosys = B => {
    B.plate(170, 130, P.grass, 10); const G = fac('#6fa0b4', '#e6ebec', { h: 2.2, w: 2.2, s: .06, m: .06, gr: .06 }), W = P.white, a = 26, H = 30;
    // glass pyramid on a stone terrace
    B.ext(rect(74, 74), 0, 1.4, P.stone, { capM: P.stone }); B.loft([{ y: 1.4, p: rect(a * 2, a * 2) }, { y: H + 1.4, p: rect(.05, .05) }], G, { cap: false }); const c = [[-a, -a], [a, -a], [a, a], [-a, a]], N = 9;
    for (let i = 0; i < 4; i++) { const p = c[i], q = c[(i + 1) % 4], v = (u, t) => [mix(mix(p[0], q[0], u), 0, t) * 1.005, 1.5 + H * t, mix(mix(p[1], q[1], u), 0, t) * 1.005]; B.beam(v(0, 0), v(0, 1), .7, W); for (let k = 0; k < N; k++) { const t = k / N; B.beam(v(0, t), v(1, t), .35, W); if (B.hi) for (let m = 0; m < N - k; m++) { const n = N - k, n1 = n - 1 || 1, u = m / n, P0 = v(u, t); B.beam(P0, v(n === 1 ? .5 : m / n1, (k + 1) / N), .22, W); B.beam(v((m + 1) / n, t), v(n === 1 ? .5 : Math.min(1, m / n1), (k + 1) / N), .22, W); } } }
    B.box(14, 5, 8, 0, 1.4, 27, W); B.box(50, 15, 24, -54, 0, -44, fac('#5e8190', '#d8c7ad', { h: 3.8, w: 3, s: .4, m: .2 }), { led: 3.8, lo: .4 }); B.box(56, 19, 22, 50, 0, -46, fac('#5e8190', '#e6e2d8', { h: 3.8, w: 3, s: .4, m: .2 }), { led: 3.8, lo: .4 });
    for (const x of [-52, 52]) B.ext(xf(rrect(16, 60, 8), { x, z: 14 }), 0, .4, P.water, { capM: P.water }); B.trees(S.scatter(B.hi ? 110 : 45, [80, 60], (x, z) => (Math.abs(x) > 64 || z > 44) && z > -26), 8);
  };

  Models.tata = B => {
    B.plate(90, 74); const St = mat('#c9ad84', .9), D = mat('#b2946c', .9), G = fac('#4b4f4c', '#c9ad84', { h: 5, w: 3.6, s: .44, m: .56, gm: .25, gr: .3, fr: .9, fm: 0 }), p = cham(58, 40, 6);
    // four storeys of yellow basalt with cut corners, cornices and an arched entrance
    B.ext(p, 0, 21, G, { capM: P.roof }); [[5, .5, .6], [10.2, .4, .5], [15.4, .4, .5], [20.2, 1.4, 1]].forEach(([y, o, h]) => B.band(p, y, o, h, D)); B.band(p, 21, .2, 1.6, St); B.ext(xf(p, { s: .78 }), 21, 24.5, G, { capM: P.roof }); B.band(xf(p, { s: .78 }), 24.3, .6, .5, D);
    const pier = (x, z, r) => B.at(x, z, r, b => { b.box(.9, 20, .5, 0, 0, .3, St); b.box(1.5, .7, .8, 0, 19.6, .3, D); }); for (let x = -21.6; x <= 21.7; x += 7.2) { pier(x, 20, 0); pier(x, -20, PI); } for (let z = -10.8; z <= 11; z += 7.2) { pier(29, z, PI / 2); pier(-29, z, -PI / 2); }
    const n = B.n(16); for (let k = -1; k <= 1; k++) for (let i = 0; i < n; i++) { const a = PI * i / n, b = PI * (i + 1) / n, x = k * 6.4; B.beam([x + Math.cos(a) * 2.4, 4 + Math.sin(a) * 2.4, 21], [x + Math.cos(b) * 2.4, 4 + Math.sin(b) * 2.4, 21], .7, D); } for (let k = -1; k <= 1; k++) B.box(4.4, 5, .6, k * 6.4, 0, 20.3, P.black); B.box(24, .6, 5, 0, 7.4, 22.4, St); for (const x of [-11, -3.4, 3.4, 11]) B.cyl(x, 24, 0, 7.4, .5, .45, St, 12);
    for (const s of [-1, 1]) { B.cyl(s * 16, 14, 24.5, 28, 2.4, 2.4, St, 16); B.geo(new THREE.SphereGeometry(2.6, 16, 8, 0, 2 * PI, 0, PI / 2), D, s * 16, 28, 14); } B.row(-40, 32, 40, 32, 7, 8); B.row(-40, -32, 40, -32, 7, 8);
  };
}
