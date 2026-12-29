// A sleeping stone head that belongs to nobody: a few dozen rounded shapes melted together and lit from one side, worked out once and then kept.
const smin = (a, b, k) => { const h = Math.max(0, k - Math.abs(a - b)) / k; return Math.min(a, b) - h * h * k * .25; }, smax = (a, b, k) => -smin(-a, -b, k);
const ell = (x, y, z, X, Y, Z, a, b, c) => { const p = (x - X) / a, q = (y - Y) / b, r = (z - Z) / c, k0 = Math.sqrt(p * p + q * q + r * r), u = p / a, v = q / b, w = r / c, k1 = Math.sqrt(u * u + v * v + w * w); return k1 < 1e-6 ? -Math.min(a, b, c) : k0 * (k0 - 1) / k1; };
const cap = (x, y, z, A, B, r) => { const ax = B[0] - A[0], ay = B[1] - A[1], az = B[2] - A[2], px = x - A[0], py = y - A[1], pz = z - A[2], h = Math.max(0, Math.min(1, (px * ax + py * ay + pz * az) / (ax * ax + ay * ay + az * az))); return Math.hypot(px - ax * h, py - ay * h, pz - az * h) - r; };
function sdf(X, y, z) {
  const x = Math.abs(X); let d = ell(X, y, z, 0, .3, -.12, .6, .66, .72);
  d = smin(d, ell(X, y, z, 0, -.18, .12, .46, .7, .5), .22); d = smin(d, ell(X, y, z, 0, -.74, .36, .17, .13, .17), .22); d = smin(d, ell(x, y, z, .3, -.16, .36, .16, .15, .16), .16);
  d = smin(d, ell(X, y, z, 0, .2, .5, .36, .07, .12), .14); d = smax(d, -ell(x, y, z, .19, .03, .68, .13, .085, .16), .1); d = smin(d, ell(x, y, z, .19, .02, .47, .115, .085, .1), .03);
  d = smin(d, cap(X, y, z, [0, .14, .57], [0, -.2, .74], .055), .09); d = smin(d, ell(X, y, z, 0, -.23, .7, .075, .06, .09), .05); d = smin(d, ell(x, y, z, .065, -.245, .64, .045, .04, .05), .04);
  d = smin(d, ell(X, y, z, 0, -.42, .57, .15, .035, .075), .05); d = smin(d, ell(X, y, z, 0, -.505, .55, .12, .042, .075), .05);
  d = smin(d, ell(x, y, z, .56, -.03, -.05, .05, .15, .1), .05); d = smin(d, cap(X, y, z, [0, -.55, -.12], [.06, -1.7, -.3], .31), .16); d = smin(d, ell(X, y, z, 0, -2.05, -.25, 1.45, .52, .55), .3); d = smin(d, cap(x, y, z, [.42, -.55, .0], [.12, -1.5, .1], .05), .14);
  const w = Math.sin(y * 9 + Math.sin(X * 7 + z * 5) * 1.6 + z * 4) * .5 + Math.sin(X * 13 + y * 6 + Math.sin(z * 11) * 1.2) * .35 + Math.sin(z * 17 - y * 11 + X * 5) * .25, line = .4 + .16 * Math.cos(X * 2.2) - Math.max(0, -z + .2) * 1.05;
  let h = ell(X, y, z, 0, .36, -.18, .71, .68, .77) - w * .055; h = smax(h, (line - y) * .8 + w * .035, .06); return smin(d, h, .03); }
export function bust(w, h, { yaw = .55, pitch = -.18, zoom = 1, light = [-.75, .55, .42], cy = -.28 } = {}) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const c = cv.getContext('2d'), im = c.createImageData(w, h), d = im.data, ca = Math.cos(yaw), sa = Math.sin(yaw), cb = Math.cos(pitch), sb = Math.sin(pitch), s = 3.05 / h / zoom, n = Math.hypot(...light), L = light.map((v) => v / n);
  const f = (x, y, z) => { const Y = y * cb - z * sb, Z = y * sb + z * cb; return sdf(x * ca - Z * sa, Y, x * sa + Z * ca); };
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const x = (i - w / 2) * s, y = (h / 2 - j) * s + cy; let z = 1.6, k = 0, q = 1; for (; k < 60 && z > -1.6; k++) { q = f(x, y, z); if (q < .004) break; z -= q * .8; } const o = (j * w + i) * 4; if (q >= .02) continue;
    const e = .012, nx = f(x + e, y, z) - f(x - e, y, z), ny = f(x, y + e, z) - f(x, y - e, z), nz = f(x, y, z + e) - f(x, y, z - e), m = Math.hypot(nx, ny, nz) || 1, D = Math.max(0, (nx * L[0] + ny * L[1] + nz * L[2]) / m); let sh = 1, t = .05; for (let g = 0; g < 14 && t < 1.4; g++) { const v = f(x + L[0] * t, y + L[1] * t, z + L[2] * t); sh = Math.min(sh, 9 * v / t); if (v < .003) { sh = 0; break; } t += Math.max(.03, v); }
    const rim = Math.max(0, 1 - nz / m) ** 3 * Math.max(0, nx / m) * .5, v = Math.min(1, D * Math.max(0, sh) * 1.02 + rim * .5 + .03) ** .9; d[o] = d[o + 1] = d[o + 2] = v * 255; d[o + 3] = 255; }
  c.putImageData(im, 0, 0); return cv; }
