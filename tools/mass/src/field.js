// The live picture: whatever the list shows, as bodies round the middle. The further up a post is, the nearer it runs to the centre;
// the more people voted on it, either way, the bigger it is. Votes from anybody move it while you watch.
import { paint, COL, TAU, POSE } from './shapes.js';
const score = (o) => o.up - o.down;
export class Field {
  constructor(box, pick) {
    this.box = box; this.c = document.createElement('canvas'); this.c.setAttribute('aria-hidden', 'true'); box.append(this.c); this.g = this.c.getContext('2d'); this.N = new Map(); this.kind = 'star'; this.old = null; this.mix = 1; this.pick = pick; this.hot = 0; this.turn = .6; this.t = 0; this.still = matchMedia('(prefers-reduced-motion: reduce)');
    const at = (e) => { const r = this.c.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let b = 0, d = 26; for (const n of this.N.values()) if (n.live) { const q = Math.hypot(n.x - x, n.y - y) - n.s; if (q < d) { d = q; b = n.id; } } return b; };
    this.c.addEventListener('pointermove', (e) => { if (e.pointerType !== 'touch') this.point(at(e), true); }); this.c.addEventListener('pointerleave', () => this.point(0, true)); this.c.addEventListener('click', (e) => { const i = at(e); if (i) pick(i); });
    new ResizeObserver(() => { this.size(); this.draw(0); }).observe(box); new IntersectionObserver((e) => { this.seen = e[0].isIntersecting; this.run(); }).observe(box); document.addEventListener('visibilitychange', () => this.run()); this.still.addEventListener('change', () => this.run()); this.size();
  }
  size() { const r = this.box.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); this.W = r.width; this.H = r.height; this.c.width = Math.max(1, Math.round(r.width * d)); this.c.height = Math.max(1, Math.round(r.height * d)); this.g.setTransform(d, 0, 0, d, 0, 0); this.small = r.width < 560 || r.height < 380; }
  point(i, tell) { if (this.hot === i) return; this.hot = i; this.c.style.cursor = i ? 'pointer' : ''; if (tell && this.onpoint) this.onpoint(i); if (!this.moving) this.draw(0); }
  set(kind, items) {
    if (kind !== this.kind) { this.old = this.kind; this.kind = kind; this.mix = 0; }
    const keep = new Set(); items = items.slice(0, 32); items.forEach((o, k) => { let n = this.N.get(o.id); if (!n) { n = { id: o.id, a: (o.id * 2.39996) % TAU, r: kind === 'hole' ? 1.5 : .1, s: 1, light: 0 }; this.N.set(o.id, n); } keep.add(o.id);
      const v = score(o); if (n.v !== undefined && n.v !== v) { n.hit = 1; n.way = v > n.v; } n.v = v; n.live = true; n.k = k; n.to = .5 + .5 * Math.sqrt((k + 1) / (items.length + .6)); n.S = Math.min(this.small ? 14 : 26, (this.small ? 3.8 : 6) + (this.small ? 2.2 : 3) * Math.sqrt(o.up + o.down)); n.c = v > 0 ? 1 : v < 0 ? 2 : 0; n.t = o.title || (o.body || '').slice(0, 60); n.by = o.by; });
    for (const n of this.N.values()) if (!keep.has(n.id)) n.live = false; if (this.still.matches) this.settle(); this.run(); this.draw(0);
  }
  settle() { for (const [i, n] of this.N) { if (!n.live) this.N.delete(i); else { n.r = n.to; n.s = n.S; n.light = 1; n.hit = 0; } } this.mix = 1; }
  run() { const on = this.seen && !document.hidden && !this.still.matches; if (on && !this.moving) { this.moving = true; this.last = 0; requestAnimationFrame((t) => this.tick(t)); } else if (!on) this.moving = false; }
  tick(t) { if (!this.moving) return; requestAnimationFrame((x) => this.tick(x)); if (this.last && t - this.last < 30) return; const e = this.last ? Math.min(.08, (t - this.last) / 1000) : .03; this.last = t; this.draw(e); }
  draw(e) {
    const g = this.g, W = this.W, H = this.H; if (!W || !H) return; g.clearRect(0, 0, W, H); this.t += e; this.turn += e * .11; this.mix = Math.min(1, this.mix + e * 1.1);
    const cx = W / 2, cy = H * .5, R = Math.min(W * .47, H * .66), f = Math.max(.34, Math.min(.66, H / W * .46)), w = this.kind === 'hole' ? -.12 : -.38, cw = Math.cos(w), sw = Math.sin(w), at = (r, a) => { const x = Math.cos(a) * r * R, y = Math.sin(a) * r * R * f; return [cx + x * cw - y * sw, cy + x * sw + y * cw]; };
    const core = R * ({ star: .42, nebula: .62, hole: .5, hoops: .46, torus: .52 })[this.kind], n = this.small ? 1300 : 2600, dot = this.small ? 1.15 : 1.5, half = (kind, r, m) => paint(g, kind === 'star' ? 'star' : kind, n, cx, cy, r, this.turn, dot, m);
    for (let j = 0; j < (this.small ? 90 : 260); j++) { const x = (j * .754877666) % 1 * W, y = (j * .569840296) % 1 * H; g.fillStyle = `rgba(${COL[j % 9 ? 0 : 1]},${.1 + .22 * ((j * 7) % 10) / 10})`; g.fillRect(x, y, 1.2, 1.2); }
    if (this.mix < 1 && this.old) half(this.old, R * ({ star: .42, nebula: .62, hole: .5, hoops: .46, torus: .52 })[this.old] * (1 - this.mix * .5), 1 - this.mix); half(this.kind, core * (.6 + .4 * this.mix), this.mix);
    const L = []; for (const [i, q] of this.N) {
      const to = q.live ? q.to : this.kind === 'hole' ? .1 : 1.6; q.r += (to - q.r) * Math.min(1, e * 1.8); q.s += (q.S - q.s) * Math.min(1, e * 3); q.light += ((q.live ? 1 : 0) - q.light) * Math.min(1, e * 3); if (!q.live && q.light < .04) { this.N.delete(i); continue; } if (q.hit) q.hit = Math.max(0, q.hit - e * .7); q.a += e * .085 / Math.pow(Math.max(.3, q.r), 1.5); [q.x, q.y] = at(q.r, q.a); L.push(q);
    }
    for (const q of L) {   // the path it runs on
      const m = Math.round((this.small ? 60 : 120) * q.r), hot = q.id === this.hot; g.fillStyle = `rgba(${COL[q.c]},${(hot ? .75 : .2) * q.light})`; for (let j = 0; j < m; j++) { const p = at(q.r, q.a - j / m * TAU), z = hot ? 1.6 : 1.1; if (Math.hypot(p[0] - cx, p[1] - cy) < core * .5 && Math.sin(q.a - j / m * TAU) < 0) continue; g.fillRect(p[0], p[1], z, z); }
    }
    g.textBaseline = 'middle'; const names = L.filter((q) => q.id === this.hot || (q.live && q.k < (this.small ? 1 : 3)));
    g.font = (this.small ? 12 : 14) + 'px Invariance Text, ui-monospace, monospace'; const boxes = []; names.sort((a, b) => (b.id === this.hot) - (a.id === this.hot) || a.k - b.k).forEach((q) => { const room = [q.x - q.s - 16, W - q.x - q.s - 16], rt = q.x > cx ? room[1] > 130 || room[1] > room[0] : !(room[0] > 130 || room[0] > room[1]), fit = Math.min(room[rt ? 1 : 0], this.small ? 190 : 280); let s = q.t || '·'; if (g.measureText(s).width > fit) { while (s.length > 1 && g.measureText(s + '…').width > fit) s = s.slice(0, -1); s = s.trimEnd() + '…'; } const tw = g.measureText(s).width, x = rt ? q.x + q.s + 9 : q.x - q.s - 9 - tw; const b = [x - 5, q.y - 11, tw + 10, 22]; if (boxes.some((o) => o[0] < b[0] + b[2] && b[0] < o[0] + o[2] && o[1] < b[1] + b[3] && b[1] < o[1] + o[3])) return; boxes.push(b); g.fillStyle = `rgba(${COL[q.id === this.hot ? 1 : 0]},${q.light})`; g.fillText(s, x, q.y + 1); });
    for (const q of L) {
      const hot = q.id === this.hot, m = Math.min(90, Math.round(7 + q.s * q.s * .32)), k = q.s / Math.sqrt(m); g.clearRect(q.x - q.s * .8, q.y - q.s * .8, q.s * 1.6, q.s * 1.6); g.fillStyle = `rgba(${COL[q.c]},${q.light})`; for (let j = 0; j < m; j++) { const a = j * 2.39996 + this.turn * 3, r = k * Math.sqrt(j); g.fillRect(q.x + Math.cos(a) * r - .8, q.y + Math.sin(a) * r - .8, 1.7, 1.7); }
      if (q.hit) { const r = q.s + (1 - q.hit) * (this.small ? 26 : 48), u = Math.round(r * 1.6); g.fillStyle = `rgba(${COL[q.way ? 1 : 2]},${q.hit})`; for (let j = 0; j < u; j++) g.fillRect(q.x + Math.cos(j / u * TAU) * r, q.y + Math.sin(j / u * TAU) * r, 1.6, 1.6); }
    }
  }
}
