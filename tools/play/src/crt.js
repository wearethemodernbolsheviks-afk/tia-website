// The picture behind all three pieces. Each frame is drawn small with ordinary canvas calls, then every pixel is pushed to the nearest of a
// few colours through an 8x8 Bayer screen, the way an old machine with six inks would have shown it.
import COAST from './coast.json';
export { COAST };
export const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const B8 = (() => { let m = [[0]]; for (let k = 0; k < 3; k++) { const n = m.length, r = []; for (let y = 0; y < n * 2; y++) { r.push([]); for (let x = 0; x < n * 2; x++) r[y][x] = 4 * m[y % n][x % n] + [[0, 2], [3, 1]][y < n ? 0 : 1][x < n ? 0 : 1]; } m = r; } return m.flat().map((v) => (v + .5) / 64 - .5); })();
const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));

export class Crt {
  constructor(el, inks, { area = 165000, spread = 74 } = {}) {
    this.el = el; this.out = el.getContext('2d', { alpha: false }); this.buf = document.createElement('canvas'); this.c = this.buf.getContext('2d', { willReadFrequently: true }); this.area = area; this.subs = [];
    this.setInks(inks, spread); this.fit(); new ResizeObserver(() => { this.fit(); this.subs.forEach((f) => f()); }).observe(el);
  }
  setInks(inks, spread = this.spread) {                 // a table from every colour (5 bits each) to the nearest ink
    const p = inks.map(hex), lut = this.lut = new Uint32Array(32768); this.spread = spread;
    for (let r = 0; r < 32; r++) for (let g = 0; g < 32; g++) for (let b = 0; b < 32; b++) {
      let best = 0, d = 1e9; p.forEach(([R, G, Bl], i) => { const e = 2 * (r * 8.2 - R) ** 2 + 4 * (g * 8.2 - G) ** 2 + 3 * (b * 8.2 - Bl) ** 2; if (e < d) { d = e; best = i; } });
      lut[r << 10 | g << 5 | b] = 0xff000000 | p[best][2] << 16 | p[best][1] << 8 | p[best][0];
    }
    this.off = Int16Array.from(B8, (v) => Math.round(v * spread));
  }
  fit() {
    const w = this.el.clientWidth || 300, h = this.el.clientHeight || 200, px = this.px = Math.max(2, Math.sqrt(w * h / this.area)); this.w = Math.max(80, Math.round(w / px)); this.h = Math.max(80, Math.round(h / px));
    this.buf.width = this.el.width = this.w; this.buf.height = this.el.height = this.h;
  }
  show(noise = 0, seed = 0) {
    const { w, h, lut, off } = this, im = this.c.getImageData(0, 0, w, h), a = im.data, o = new Uint32Array(a.buffer); let s = seed * 7919 + 13 | 0;
    for (let y = 0, i = 0; y < h; y++) { const row = (y & 7) << 3; for (let x = 0; x < w; x++, i++) {
      let t = off[row | x & 7]; if (noise) { s = Math.imul(s, 1664525) + 1013904223 | 0; t += (s >>> 24) * noise - 128 * noise; }
      let r = a[i * 4] + t, g = a[i * 4 + 1] + t, b = a[i * 4 + 2] + t; r = r < 0 ? 0 : r > 255 ? 255 : r; g = g < 0 ? 0 : g > 255 ? 255 : g; b = b < 0 ? 0 : b > 255 ? 255 : b; o[i] = lut[(r >> 3) << 10 | (g >> 3) << 5 | b >> 3];
    } }
    this.out.putImageData(im, 0, 0);
  }
  at(e) { const r = this.el.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * this.w, (e.clientY - r.top) / r.height * this.h]; }
}

// thirty pictures a second while the page is in view. With motion turned off it draws only when something changes
export function loop(fn) {
  let last = 0, t = 0, raf = 0; const tick = (now) => { raf = requestAnimationFrame(tick); if (now - last < 31) return; const dt = Math.min(.1, (now - last) / 1000); last = now; t += dt; fn(t, dt); };
  const go = () => { cancelAnimationFrame(raf); if (!document.hidden) { last = performance.now(); raf = requestAnimationFrame(tick); } }; document.addEventListener('visibilitychange', go); go();
}
export const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), ease = (k) => k * k * (3 - 2 * k), TAU = Math.PI * 2;
export function rnd(seed) { let s = seed | 0 || 1; return () => { s = Math.imul(s ^ s >>> 15, 1 | s); s = s + Math.imul(s ^ s >>> 7, 61 | s) ^ s; return ((s ^ s >>> 14) >>> 0) / 4294967296; }; }
export const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
export const $ = (s, r = document) => r.querySelector(s);

// type a line out. Screen readers get the whole of it at once
export function type(node, text, speed = 14) {
  node.textContent = ''; clearInterval(node._t); const a = el('span', 'vh', text), b = el('span'); b.setAttribute('aria-hidden', 'true'); node.append(a, b); if (still) { b.textContent = text; return; }
  let i = 0; node._t = setInterval(() => { i += 2; b.textContent = text.slice(0, i); if (i >= text.length) clearInterval(node._t); }, speed);
}

// a hand made of flat-sided boxes, in lines. curl: how far each finger is bent (0 flat, 1 closed)
const FINGER = [[-1.15, .15, 1.35, .3, -.95], [-.72, 1.55, 1.75, .27, -.12], [-.22, 1.72, 1.95, .28, -.02], [.28, 1.6, 1.8, .26, .08], [.72, 1.3, 1.4, .23, .2]];
export function hand(c, ox, oy, s, side, curl, { line = '#F0232B', fill = '#0d0204', lift = 0, turn = 0, marks = 0 } = {}) {
  const ct = Math.cos(turn), st = Math.sin(turn), P = (x, y, z) => { const X = x * ct - z * st, Z = x * st + z * ct; return [ox + X * s * side, oy - (Z * .74 + (y + lift) * .8) * s]; };
  const face = (pts, f) => { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p))); c.closePath(); if (f) { c.fillStyle = f; c.fill(); } c.stroke(); };
  c.strokeStyle = line; c.lineWidth = 1; const tips = [];
  const box = (a, b, w0, w1, h0, h1, nx, nz) => {     // a tapering box between two joints
    const A = [P(a[0] - nx * w0, a[1], a[2] - nz * w0), P(a[0] + nx * w0, a[1], a[2] + nz * w0)], B = [P(b[0] - nx * w1, b[1], b[2] - nz * w1), P(b[0] + nx * w1, b[1], b[2] + nz * w1)];
    const C = [P(a[0] - nx * w0, a[1] - h0, a[2] - nz * w0), P(a[0] + nx * w0, a[1] - h0, a[2] + nz * w0)], D = [P(b[0] - nx * w1, b[1] - h1, b[2] - nz * w1), P(b[0] + nx * w1, b[1] - h1, b[2] + nz * w1)];
    face([C[0], C[1], D[1], D[0]], fill); face([A[0], C[0], D[0], B[0]], fill); face([A[1], C[1], D[1], B[1]], fill); face([A[0], A[1], B[1], B[0]], fill);
    c.beginPath(); c.moveTo(...A[0]); c.lineTo(...B[1]); c.stroke();
  };
  const wrist = [[-.5, 0, -3.6], [.52, 0, -3.6]], palm = [[-.62, .1, -1.1], [-1.02, .2, .1], [-.95, .3, 1.35], [-.2, .36, 1.65], [.5, .3, 1.5], [.98, .16, 1.05], [.86, .06, -.4], [.56, 0, -1.15]];
  box([0, 0, -4.6], [0, .02, -1.05], .5, .58, .55, .5, 1, 0);
  FINGER.forEach(([x, z, len, w, spread], i) => {
    let a = [x, .24, z], pitch = i ? .08 : .02; const dx = Math.sin(spread), dz = Math.cos(spread), L = [len * .46, len * .32, len * .26];
    L.forEach((l, k) => { pitch -= curl[i] * (k ? .95 : .5); const b = [a[0] + dx * Math.cos(pitch) * l, a[1] + Math.sin(pitch) * l, a[2] + dz * Math.cos(pitch) * l]; box(a, b, w * (1 - k * .14), w * (.88 - k * .14), .34 - k * .06, .28 - k * .06, dz, -dx); a = b; });
    tips.push(P(...a));
  });
  face(palm.map((p) => P(p[0], p[1] - .5, p[2])), fill); face(palm.map((p) => P(...p)), fill);
  const mid = P(0, .3, .2); c.beginPath(); palm.forEach((p) => { c.moveTo(...mid); c.lineTo(...P(...p)); }); c.stroke();
  if (marks) { c.fillStyle = '#FFE9E4'; tips.forEach(([x, y]) => c.fillRect(Math.round(x) - 1, Math.round(y) - 1, 3, 3)); }
  void wrist; return tips;
}

// small relay clicks and a low tone; silent until somebody turns sound on
export const sound = { on: false, ac: null, set(v) { this.on = v; if (v && !this.ac) this.ac = new (window.AudioContext || window.webkitAudioContext)(); }, tone(f, len = .08, vol = .05, type = 'square', to = f) {
  if (!this.on || !this.ac) return; const a = this.ac, o = a.createOscillator(), g = a.createGain(), n = a.currentTime; o.type = type; o.frequency.setValueAtTime(f, n); o.frequency.exponentialRampToValueAtTime(Math.max(20, to), n + len); g.gain.setValueAtTime(vol, n); g.gain.exponentialRampToValueAtTime(.0001, n + len); o.connect(g).connect(a.destination); o.start(); o.stop(n + len + .02);
}, click() { this.tone(180, .03, .06, 'square', 60); }, bell() { [0, 260, 520].forEach((d) => setTimeout(() => this.tone(620, .16, .035, 'triangle', 560), d)); }, low() { this.tone(70, 1.4, .09, 'sine', 48); } };
export function soundKey(b) { const f = () => { b.textContent = sound.on ? 'Sound on' : 'Sound off'; b.setAttribute('aria-pressed', sound.on); }; b.addEventListener('click', () => { sound.set(!sound.on); f(); sound.click(); }); f(); }
