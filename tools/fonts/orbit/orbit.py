"""Invariance Orbit: a wide, light headline face made of lines and arcs. In every letter one joint is left open.
A stroke is a line of points; (x, y, r) rounds the corner with radius r. The outlines are true arcs, written as quadratic curves."""
import math
from math import hypot, tan, sin, cos, pi, atan2
CAP = 700; KEYS = [100, 400, 900]; STROKE = (24, 62, 138)
def stroke_of(wt):
    i = 0 if wt <= 400 else 1; return STROKE[i] + (STROKE[i + 1] - STROKE[i]) * (wt - KEYS[i]) / (KEYS[i + 1] - KEYS[i])
def unit(a, b): d = hypot(b[0] - a[0], b[1] - a[1]) or 1; return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
def cross(p, u, q, v):
    d = u[0] * v[1] - u[1] * v[0]
    if abs(d) < 1e-9: return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / d; return (p[0] + u[0] * t, p[1] + u[1] * t)
class Pen:
    """collects contours as [(x, y, on)]"""
    def __init__(s, wt):
        s.wt, s.w = wt, stroke_of(wt); s.c = []; w = s.w; s.y0, s.y1, s.m = w / 2, CAP - w / 2, CAP / 2; s.R = (CAP - w) / 2; s.q = s.R / 2; s.gap = w * .72 + 40; s.adv = 0
        s.dot = w * .60 + 9
    def side(s, pts, us, sg, w, closed):
        """one edge of the stroke: a list of points between the two ends"""
        n = len(pts); out = []
        for i in (range(n) if closed else range(1, n - 1)):
            a, b = us[i - 1], us[i]; p = pts[i]; r = p[2] if len(p) > 2 else 0; tr = a[0] * b[1] - a[1] * b[0]; ang = atan2(tr, a[0] * b[0] + a[1] * b[1])
            na, nb = (-a[1] * sg * w / 2, a[0] * sg * w / 2), (-b[1] * sg * w / 2, b[0] * sg * w / 2)
            if not r: out.append((*cross((p[0] + na[0], p[1] + na[1]), a, (p[0] + nb[0], p[1] + nb[1]), b), 1)); continue
            t = r * tan(abs(ang) / 2); st = (p[0] - a[0] * t, p[1] - a[1] * t); left = 1 if ang > 0 else -1; ce = (st[0] - a[1] * r * left, st[1] + a[0] * r * left)
            rr = max(.5, r - sg * left * w / 2); k = max(1, math.ceil(abs(ang) / .5236 - .2)); a0 = atan2(st[1] - ce[1], st[0] - ce[0]); da = ang / k
            out.append((ce[0] + rr * cos(a0), ce[1] + rr * sin(a0), 1))
            for j in range(k):
                x = a0 + da * (j + .5); f = rr / cos(da / 2); out.append((ce[0] + f * cos(x), ce[1] + f * sin(x), 0)); x = a0 + da * (j + 1); out.append((ce[0] + rr * cos(x), ce[1] + rr * sin(x), 1))
        return out
    def S(s, *pts, a='c', z='c', w=None, closed=False):
        """ends: c the 45-degree blade, f square, h level"""
        w = w or s.w; n = len(pts); us = [unit(pts[i], pts[(i + 1) % n]) for i in range(n if closed else n - 1)]
        if closed:
            A, B = s.side(pts, us, 1, w, True), s.side(pts, us, -1, w, True); s.ring(A); s.ring(B, True); return
        L, R = s.side(pts, us, 1, w, False), s.side(pts, us, -1, w, False)
        def end(e, u, kind):
            nx = (-u[1], u[0]); l, r = (e[0] + nx[0] * w / 2, e[1] + nx[1] * w / 2), (e[0] - nx[0] * w / 2, e[1] - nx[1] * w / 2)
            if kind == 'h': return [(*cross(l, u, e, (1, 0)), 1), (*cross(r, u, e, (1, 0)), 1)]
            if kind == 'c' and abs(u[0] * u[1]) < 1e-6:
                if abs(u[0]) < .5: l = (l[0] - u[0] * w, l[1] - u[1] * w)
                else: r = (r[0] - u[0] * w, r[1] - u[1] * w)
            return [(*l, 1), (*r, 1)]
        z_ = end(pts[-1], us[-1], z); a_ = end(pts[0], (-us[0][0], -us[0][1]), a); s.ring(L + z_ + R[::-1] + a_)
    def ring(s, r, hole=False):
        ar = sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r)))
        if (ar > 0) != hole: r = r[::-1]
        k = next(i for i, p in enumerate(r) if p[2]); s.c.append(r[k:] + r[:k])
    def poly(s, *p): s.ring([(x, y, 1) for x, y in p])
    def disc(s, x, y, r, hole=False):
        o = []
        for i in range(12): a = i * pi / 6; o += [(x + r * cos(a), y + r * sin(a), 1), (x + r / cos(pi / 12) * cos(a + pi / 12), y + r / cos(pi / 12) * sin(a + pi / 12), 0)]
        s.ring(o, hole)
    def slant(s, xt, st, yt, xb, sb, yb, w=None):
        w = w or s.w; hw = w
        for _ in range(12): ct, cb = xt - st * hw / 2, xb - sb * hw / 2; hw = w * hypot(ct - cb, yt - yb) / abs(yt - yb)
        s.poly((ct - hw / 2, yt), (ct + hw / 2, yt), (cb + hw / 2, yb), (cb - hw / 2, yb))
    def turn(s): s.c = [[(s.adv - x, CAP - y, o) for x, y, o in r] for r in s.c]
    def flip(s): s.c = [[(s.adv - x, y, o) for x, y, o in r][::-1] for r in s.c]
    def move(s, dx, dy, i=0): s.c[i:] = [[(x + dx, y + dy, o) for x, y, o in r] for r in s.c[i:]]
    def zoom(s, k, x0, y0, i=0): s.c[i:] = [[(x0 + (x - x0) * k, y0 + (y - y0) * k, o) for x, y, o in r] for r in s.c[i:]]
G = {}
STEM, RND, OPEN = 92, 64, 44          # white space at the side of a stem, a bowl, an open side
def g(names, adv):
    def f(fn):
        def d(p):
            p.adv = adv(p) if callable(adv) else adv; fn(p, p.w / 2)
        for n in names.split(): G[n] = d
        return fn
    return f
def turned(n): return lambda p: (G[n](p), p.turn())
def flipped(n): return lambda p: (G[n](p), p.flip())
# x positions are edges of the letter; h is half a stroke
def loop(p, h, l, r, ro=None, b=0, t=CAP): ro = ro if ro is not None else p.R; p.S((l + h, t - h, ro), (r - h, t - h, ro), (r - h, b + h, ro), (l + h, b + h, ro), closed=True)
def legs(p, h, l, r, ap=None, top=CAP):       # the pointed A
    c = (l + r) / 2; a = math.atan2((r - l) / 2 - h * 1.1, top); p.S((l + h * 1.12, 0), (c, top - h / sin(a)), (r - h * 1.12, 0), a='h', z='h')
g('A Λ', 800)(lambda p, h: legs(p, h, 24, 776))
@g('А Α', 800)
def _(p, h): legs(p, h, 24, 776); p.disc(400, 190, p.dot)
@g('B В Β', 740)
def _(p, h): x0, x1 = STEM + h, 740 - RND - h; p.S((STEM, p.y1), (x1 - 34, p.y1, p.q), (x1 - 34, p.m, p.q), (STEM + p.w + p.gap, p.m)); p.S((x1 - p.q - 40, p.m), (x1, p.m, p.q), (x1, p.y0, p.q), (x0, p.y0), (x0, p.m + h), a='f')
def C(p, h, r=None): x0, x1 = RND + h, p.adv - OPEN; p.S((x1, p.y1), (x0, p.y1, p.R), (x0, p.y0, p.R), (x1, p.y0))
g('C С', 720)(C)
@g('D', 800)
def _(p, h): x0, x1 = STEM + h, 800 - RND - h; p.S((STEM, p.y1), (x1, p.y1, p.R), (x1, p.y0, p.R), (x0, p.y0), (x0, CAP - p.w - p.gap))
@g('E Е Ε Є', 700)
def E(p, h): C(p, h); p.S((RND + p.w + p.gap * .9, p.m), (p.adv - OPEN - 50, p.m))
@g('F', 660)
def _(p, h): x0 = STEM + h; p.S((STEM, p.y1), (660 - 28, p.y1)); p.S((660 - 88, p.m), (x0, p.m), (x0, 0))
@g('G', 780)
def _(p, h): x0, x1 = RND + h, 780 - 78 - h; p.S((x1 + h - 20, p.y1), (x0, p.y1, p.R), (x0, p.y0, p.R), (x1, p.y0), (x1, p.m), (x1 - 230, p.m))
@g('H Н Η', 790)
def _(p, h): a, b = STEM + h, 790 - STEM - h; p.S((a, 0), (a, CAP)); p.S((b, CAP), (b, 0)); p.S((a + h + p.gap, p.m), (b, p.m), z='f')
g('I І Ι', lambda p: 2 * STEM + p.w)(lambda p, h: p.S((STEM + h, CAP), (STEM + h, 0)))
@g('J Ј', 640)
def _(p, h): x1 = 640 - STEM - h; p.S((x1, CAP), (x1, p.y0, p.R * .86), (24, p.y0))
@g('K К Κ', 700)
def _(p, h):
    x = STEM + p.w + p.gap * .55; p.S((STEM + h, CAP), (STEM + h, 0)); a = p.w * .7071
    p.S((676 - a, CAP), (x + a, p.m), (676 - a, 0), a='h', z='h')
g('L', 620)(lambda p, h: p.S((STEM + h, CAP), (STEM + h, p.y0), (620 - 24, p.y0)))
@g('M М Μ', 960)
def _(p, h): a, b = STEM + h, 960 - STEM - h; r = 215; p.S((a, 0), (a, p.y1, r), (b, p.y1, r), (b, 0)); p.S((480, CAP - p.w - p.gap), (480, 0))
@g('N', 760)
def _(p, h): a, b = STEM + h, 760 - STEM - h; r = (b - a) / 2 - 8; p.S((a, 0), (a, p.y1, r), (b, p.y1, r), (b, 0))
@g('O О Ο', 840)
def _(p, h): loop(p, h, RND, 840 - RND); p.disc(420, p.m, p.dot)
@g('P Р Ρ', 700)
def Pe(p, h): x0, x1 = STEM + h, 700 - RND + 6 - h; m = 300; r = (p.y1 - m) / 2; p.S((STEM, p.y1), (x1, p.y1, r), (x1, m, r), (x0, m), (x0, 0))
@g('Q', 840)
def _(p, h): loop(p, h, RND, 840 - RND); p.S((490, 230), (800, -80), a='f', z='h')
@g('R', 740)
def _(p, h): x0, x1 = STEM + h, 740 - 84 - h; m = 318; r = (p.y1 - m) / 2; p.S((STEM, p.y1), (x1, p.y1, r), (x1, m, r), (x0, m), (x0, 0)); p.S((x1 - 210, m), (x1 + 8, m, 120), (x1 + 8, 0), a='f')
@g('S Ѕ', 700)
def _(p, h): x0, x1 = 58 + h, 700 - 58 - h; p.S((x1 + h - 16, p.y1), (x0, p.y1, p.q), (x0, p.m, p.q), (x1, p.m, p.q), (x1, p.y0, p.q), (x0 - h + 16, p.y0))
g('T Т Τ', 700)(lambda p, h: (p.S((24, p.y1), (676, p.y1)), p.S((350, CAP - p.w - p.gap * .8), (350, 0))))
G['U'] = turned('N'); G['V'] = turned('A'); G['W'] = turned('M')
@g('X Х Χ', 760)
def _(p, h): p.slant(40, -1, CAP, 720, 1, 0); d = p.gap * .5 + p.w * .72; f = lambda y: 380 + (y - 350) * (680 - p.w * 1.4) / CAP; p.slant(720, 1, CAP, f(350 + d), 0, 350 + d); p.slant(f(350 - d), 0, 350 - d, 40, -1, 0)
@g('Y Υ', 740)
def _(p, h): m = 318; a = p.w * .74; p.S((30 + a, CAP), (370, m + a * .4), (710 - a, CAP), a='h', z='h'); p.S((370, m - p.gap * .72 - p.w * .3), (370, 0))
@g('Z Ζ', 700)
def _(p, h): p.S((46, p.y1), (654, p.y1), z='f'); p.S((46, p.y0), (654, p.y0), a='f'); d = p.w + p.gap * .55; k = (608 - p.w * 1.3) / CAP; f = lambda y: 350 + (y - 350) * k; p.slant(f(CAP - d), 0, CAP - d, f(d), 0, d)
# ------------------------------------------------------------ Cyrillic and Greek
@g('Б', 740)
def _(p, h): x0, x1 = STEM + h, 740 - RND - h; m = 395; r = (m - p.y0) / 2; p.S((740 - 76, p.y1), (STEM, p.y1)); p.S((x0 + 0, m + 0), (x1, m, r), (x1, p.y0, r), (x0, p.y0), (x0, CAP - p.w - p.gap), a='f')
g('Г Γ', 620)(lambda p, h: (p.S((STEM, p.y1), (596, p.y1)), p.S((STEM + h, CAP - p.w - p.gap), (STEM + h, 0))))
@g('Ґ', 640)
def _(p, h): p.S((STEM, p.y1), (596 - h, p.y1), (596 - h, 820)); p.S((STEM + h, CAP - p.w - p.gap), (STEM + h, 0))
@g('Д', 820)
def _(p, h): b = 100; a, c = 170 + h, 820 - 130 - h; p.S((50 + h, -110), (50 + h, b), (770 - h, b), (770 - h, -110)); p.S((a, b), (a, p.y1, 230), (c, p.y1), (c, b), a='f', z='f')
@g('Ж', 1000)
def _(p, h): a = p.w * .7071; x = 500; d = h + p.gap * .5; p.S((x, CAP), (x, 0)); p.S((944 - a, CAP), (x + d + a, p.m), (944 - a, 0), a='h', z='h'); p.S((56 + a, CAP), (x - d - a, p.m), (56 + a, 0), a='h', z='h')
@g('З', 700)
def _(p, h): x1 = 700 - 64 - h; p.S((40, p.y1), (x1 - 34, p.y1, p.q), (x1 - 34, p.m, p.q), (210, p.m)); p.S((x1 - p.q - 40, p.m), (x1, p.m, p.q), (x1, p.y0, p.q), (40, p.y0), a='f')
@g('И', 790)
def _(p, h): a, b = STEM + h, 790 - STEM - h; p.S((a, CAP), (a, 0)); p.S((b, CAP), (b, 0)); d = p.gap * .5; p.slant(b - h - d * .4, 1, CAP - 0, a + h + d * .4, -1, 0)
@g('Л', 780)
def _(p, h): a, b = 180 + h, 780 - STEM - h; p.S((24, p.y0), (a, p.y0, 110), (a, p.y1, 200), (b, p.y1), (b, 0))
@g('П Π', 780)
def _(p, h): a, b = STEM + h, 780 - STEM - h; p.S((STEM, p.y1), (b, p.y1), (b, 0)); p.S((a, CAP - p.w - p.gap), (a, 0))
@g('У', 740)
def _(p, h): a, b = STEM - 10 + h, 740 - STEM - h; m = 290; p.S((a, CAP), (a, m, 230), (b - h - p.gap, m)); p.S((b, CAP), (b, p.y0, 200), (110, p.y0))
@g('Ф Φ', 900)
def _(p, h): r = (560 - p.w) / 2; p.S((60 + h, 630 - h, r), (840 - h, 630 - h, r), (840 - h, 70 + h, r), (60 + h, 70 + h, r), closed=True); p.S((450, 780), (450, 630 - p.w - p.gap)); p.S((450, 70 + p.w + p.gap), (450, -80))
def tail(p, x): p.S((x, p.y0), (x + 74, p.y0), (x + 74, -130), a='f')
@g('Ц', 830)
def _(p, h): a, b = STEM + h, 700 - h; p.S((a, CAP), (a, p.y0), (b + 78, p.y0), (b + 78, -130)); p.S((b, CAP), (b, p.w + p.gap))
@g('Ч', 740)
def _(p, h): a, b = STEM + h, 740 - STEM - h; m = 300; p.S((a, CAP), (a, m, 240), (b - h - p.gap, m)); p.S((b, CAP), (b, 0))
@g('Ш', 1000)
def _(p, h): a, b = STEM + h, 1000 - STEM - h; p.S((a, CAP), (a, p.y0), (b, p.y0), (b, CAP)); p.S((500, CAP), (500, p.w + p.gap))
@g('Щ', 1050)
def _(p, h): a, b = STEM + h, 1000 - STEM - h; p.S((a, CAP), (a, p.y0), (b + 78, p.y0), (b + 78, -130)); p.S((500, CAP), (500, p.w + p.gap)); p.S((b, CAP), (b, p.w + p.gap))
def soft(p, h, x, r1): m = 395; r = (m - p.y0) / 2; p.S((x, m), (r1 - h, m, r), (r1 - h, p.y0, r), (x, p.y0), (x, CAP), a='f')
g('Ь', 700)(lambda p, h: soft(p, h, STEM + h, 640)); g('Ъ', 840)(lambda p, h: (soft(p, h, 254 + h, 780), p.S((24, p.y1), (254 - p.gap * .5, p.y1)))); g('Ы', 920)(lambda p, h: (soft(p, h, STEM + h, 620), p.S((920 - STEM - h, CAP), (920 - STEM - h, 0))))
@g('Э', 700)
def _(p, h): E(p, h); p.flip()
@g('Ю', 1080)
def _(p, h): p.S((STEM + h, CAP), (STEM + h, 0)); loop(p, h, 330, 1080 - RND); p.S((STEM + p.w + 0, p.m), (330 - p.gap * .7, p.m), a='f'); 
@g('Я', 740)
def _(p, h): x0, x1 = STEM + h, 740 - 84 - h; m = 318; r = (p.y1 - m) / 2; p.S((STEM, p.y1), (x1, p.y1, r), (x1, m, r), (x0, m), (x0, 0)); p.S((x1 - 210, m), (x1 + 8, m, 120), (x1 + 8, 0), a='f'); p.flip()
@g('Δ', 800)
def _(p, h): c = 400; a = math.atan2(376 - h * 1.1, CAP); p.S((24 + h * 1.12, 0), (c, CAP - h / sin(a)), (776 - h * 1.12, 0), a='h', z='h'); p.S((24 + p.w * 1.2 + p.gap, p.y0), (776 - p.w * 1.2 - p.gap * .8, p.y0))
@g('Θ', 840)
def _(p, h): loop(p, h, RND, 776); p.S((RND + p.w + p.gap, p.m), (776 - p.w - p.gap, p.m))
g('Ξ', 700)(lambda p, h: (p.S((40, p.y1), (660, p.y1)), p.S((130, p.m), (570, p.m)), p.S((40, p.y0), (660, p.y0))))
@g('Σ', 700)
def _(p, h): p.S((660, p.y1), (60, p.y1), z='f'); p.S((60, p.y0), (660, p.y0), a='f'); a = p.w * .72; d = p.w + p.gap * .4; p.S((120, CAP - d), (430, p.m), (120, d), a='h', z='h')
@g('Ψ', 900)
def _(p, h): a, b = STEM + h, 900 - STEM - h; p.S((a, CAP), (a, 230, 230), (b, 230, 230), (b, CAP)); p.S((450, CAP), (450, 230 + h + p.gap)); p.S((450, 230 - h - 0), (450, 0), a='f')
@g('Ω', 860)
def _(p, h): r = 300; a, b = RND + 20 + h, 860 - RND - 20 - h; p.S((50, p.y0), (300, p.y0), (300, 120), (a, 330, 120), (a, p.y1, p.R * .8), (b, p.y1, p.R * .8), (b, 330, 120), (560, 120), (560, p.y0), (810, p.y0))
# ------------------------------------------------------------ figures
g('0', 760)(lambda p, h: loop(p, h, RND, 760 - RND, min(p.R, 316 - h)))
g('1', 430)(lambda p, h: p.S((30, p.y1), (430 - STEM - h, p.y1), (430 - STEM - h, 0)))
@g('2', 700)
def _(p, h): a, b = 60 + h, 640 - h; p.S((44, p.y1), (b, p.y1, p.q), (b, p.m, p.q), (a, p.m, p.q), (a, p.y0), (656, p.y0))
G['3'] = G['З']
@g('4', 740)
def _(p, h): b = 740 - 170 - h; m = 210; p.S((70 + h, CAP), (70 + h, m), (b - h - p.gap * .8, m)); p.S((b, CAP), (b, 0)); p.S((b, m), (710, m), a='f')
@g('5', 700)
def _(p, h): a, b = 70 + h, 640 - h; m = 420; r = (m - p.y0) / 2; p.S((630, p.y1), (a, p.y1), (a, m), (b, m, r), (b, p.y0, r), (44, p.y0))
@g('6', 740)
def _(p, h): a, b = RND + h, 740 - RND - h; m = 420; r = (m - p.y0) / 2; p.S((650, p.y1), (a, p.y1, p.R), (a, p.y0, r), (b, p.y0, r), (b, m, r), (a + h + p.gap, m))
G['9'] = turned('6')
@g('7', 660)
def _(p, h): p.S((40, p.y1), (630, p.y1), z='f'); d = p.w + p.gap * .5; p.slant(630 - d * .52, 1, CAP - d, 210, -1, 0)
@g('8', 720)
def _(p, h): r = p.q - 1; m = p.m; p.S((92 + h, p.y1, r), (628 - h, p.y1, r), (628 - h, m, r), (92 + h, m, r), closed=True); p.S((62 + h, m, r), (658 - h, m, r), (658 - h, p.y0, r), (62 + h, p.y0, r), closed=True)
# ------------------------------------------------------------ signs
dr = lambda p: p.w * .66 + 8
def dots(adv, *pt): return lambda p: (setattr(p, 'adv', adv), [p.disc(x, dr(p) if y == 0 else y, dr(p)) for x, y in pt])
G['.'] = dots(250, (125, 0)); G[':'] = dots(250, (125, 0), (125, 470)); G['·'] = G['•'] = dots(260, (130, 350)); G['…'] = dots(660, (120, 0), (330, 0), (540, 0))
def com(p, x, y): r = dr(p); p.disc(x, y, r); p.slant(x + r * .98, 1, y - r * .1, x - r * 1.0, -1, y - r * 1.2 - 86, p.w * .8 + 6)
g(',', 250)(lambda p, h: com(p, 135, dr(p))); g(';', 250)(lambda p, h: (com(p, 135, dr(p)), p.disc(135, 470, dr(p))))
g('! ', 260)(lambda p, h: (p.disc(130, dr(p), dr(p)), p.S((130, CAP), (130, 2 * dr(p) + 70)))); g('¡', 260)(lambda p, h: (p.disc(130, CAP - dr(p), dr(p)), p.S((130, CAP - 2 * dr(p) - 70), (130, 0))))
@g('?', 640)
def _(p, h): r = (p.y1 - 330) / 2; p.disc(300, dr(p), dr(p)); p.S((36, p.y1), (590 - h, p.y1, r), (590 - h, 330, r), (300, 330), (300, 2 * dr(p) + 60))
G['¿'] = turned('?')
for c, l, r in (('-', 60, 340), ('‐', 60, 340), ('‑', 60, 340), ('–', 50, 550), ('—', 40, 860), ('−', 70, 530)): g(c, l + r)(lambda p, h, l=l, r=r: p.S((l, p.m), (r, p.m)))
g('+', 640)(lambda p, h: (p.S((70, p.m), (570, p.m)), p.S((320, 600), (320, 100)))); g('=', 640)(lambda p, h: (p.S((70, 450), (570, 450)), p.S((70, 250), (570, 250)))); g('×', 600)(lambda p, h: (p.slant(80, -1, 570, 520, 1, 130), p.slant(520, 1, 570, 80, -1, 130)))
g('_', 700)(lambda p, h: p.S((0, -110), (700, -110), a='f', z='f')); g('|', 260)(lambda p, h: p.S((130, 800), (130, -100))); g('/', 560)(lambda p, h: p.slant(530, 1, 780, 30, -1, -80)); g('\\', 560)(lambda p, h: p.slant(30, -1, 780, 530, 1, -80))
def par(p, h): p.S((360, 800 - h), (90 + h, 800 - h, 230), (90 + h, -100 + h, 230), (360, -100 + h))
g('(', 380)(par); G[')'] = flipped('('); g('[', 380)(lambda p, h: p.S((350, 800 - h), (100 + h, 800 - h), (100 + h, -100 + h), (350, -100 + h))); G[']'] = flipped('[')
g("'", 220)(lambda p, h: p.S((110, 720), (110, 500))); g('"', 360)(lambda p, h: (p.S((110, 720), (110, 500)), p.S((250, 720), (250, 500))))
g('’', 230)(lambda p, h: com(p, 125, 720 - dr(p))); g('”', 400)(lambda p, h: (com(p, 125, 720 - dr(p)), com(p, 295, 720 - dr(p)))); g('‚', 250)(lambda p, h: com(p, 135, dr(p))); g('„', 420)(lambda p, h: (com(p, 135, dr(p)), com(p, 305, dr(p))))
def six(p, *xs):
    for x in xs: i = len(p.c); com(p, 0, 0); p.c[i:] = [[(x - a, 720 - dr(p) - 90 - b, o) for a, b, o in r] for r in p.c[i:]]
g('‘', 230)(lambda p, h: six(p, 105)); g('“', 400)(lambda p, h: six(p, 105, 275))
def chev(p, l, r, s=170, y=330): a = p.w * .72; p.S((r, y + s), (l + a, y), (r, y - s), a='h', z='h')
g('‹', 330)(lambda p, h: chev(p, 60, 230)); G['›'] = flipped('‹'); g('«', 520)(lambda p, h: (chev(p, 60, 230), chev(p, 250, 420))); G['»'] = flipped('«'); g('<', 640)(lambda p, h: chev(p, 90, 520, 240, 350)); G['>'] = flipped('<')
def arr(p, h, L=880): a = p.w * .72; p.S((60, p.m), (L - 60 - a - p.gap * .8 - h, p.m)); p.S((L - 330, p.m + 260), (L - 60 - a, p.m), (L - 330, p.m - 260), a='h', z='h')
g('→', 880)(arr); G['←'] = flipped('→')
def up(p): arr(p, p.w / 2, 780); p.c = [[(320 - (y - 350), x - 40, o) for x, y, o in r] for r in p.c]; p.adv = 640
G['↑'] = up
def dn(p): up(p); p.c = [[(640 - x, 700 - y, o) for x, y, o in r] for r in p.c]
G['↓'] = dn
@g('↗', 760)
def _(p, h): p.S((190, CAP - h), (690 - h, CAP - h), (690 - h, 200)); k = p.w * .7071; e = 690 - p.w - p.gap * .55; p.S((90, 90 + 10), (e, e + 10), a='f', z='f')
@g('&', 780)
def _(p, h): a = 70 + h; q = p.q; p.S((600, p.y1), (a + 34, p.y1, q), (a + 34, p.m, q), (560, p.m)); p.S((a + q + 40, p.m), (a, p.m, q), (a, p.y0, q), (640 - h, p.y0, 170), (640 - h, p.m - p.gap), a='f'); p.S((640 - h, p.m), (740, p.m), a='f') if 0 else p.S((600, p.m), (740, p.m))
@g('@', 920)
def _(p, h): loop(p, h, 60, 860); r = 165 - h; p.S((460 - 165 + h, 515 - h, r), (460 + 165 - h, 515 - h, r), (460 + 165 - h, 185 + h, r), (460 - 165 + h, 185 + h, r), closed=True)
@g('#', 740)
def _(p, h): [p.slant(x + 60, 0, CAP, x - 60, 0, 0) for x in (260, 480)]; [p.S((60, y), (680, y)) for y in (230, 470)]
@g('%', 900)
def _(p, h): r = 150 - h; [p.S((x - 150 + h, y + 150 - h, r), (x + 150 - h, y + 150 - h, r), (x + 150 - h, y - 150 + h, r), (x - 150 + h, y - 150 + h, r), closed=True) for x, y in ((210, 550), (690, 150))]; p.slant(700, 1, CAP, 200, -1, 0)
g('*', 460)(lambda p, h: [p.S((230 - 150 * cos(a), 540 - 150 * sin(a)), (230 + 150 * cos(a), 540 + 150 * sin(a)), a='f', z='f') for a in (pi / 2, pi / 6, -pi / 6)])
g('°', 380)(lambda p, h: p.S((70 + h, 700 - h, 120 - h), (310 - h, 700 - h, 120 - h), (310 - h, 460 + h, 120 - h), (70 + h, 460 + h, 120 - h), closed=True))
g('€', 760)(lambda p, h: (C(p, h), p.move(0, 0), p.S((20, 420), (520, 420)), p.S((20, 280), (480, 280)))); g('$', 700)(lambda p, h: (G['S'](p), p.S((350, 800), (350, CAP - p.w - 0)), p.S((350, p.w), (350, -100))))
@g('£', 700)
def _(p, h): p.S((640, p.y1), (180 + h, p.y1, 200), (180 + h, p.y0), ); p.S((50, p.y0), (650, p.y0)); p.S((50, p.m), (470, p.m))
@g('☭ ★', 800)
def _(p, h): p.poly(*[(400 + (340 if i % 2 == 0 else 136) * sin(i * pi / 5), 340 + (340 if i % 2 == 0 else 136) * cos(i * pi / 5)) for i in range(10)])
del G['☭']
G['\u00a0'] = G[' '] = lambda p: setattr(p, 'adv', 330)
g('Æ', 1100)(lambda p, h: (p.S((STEM + h, 0), (STEM + h, p.y1, 260), (1060, p.y1)), p.S((560, CAP - p.w - p.gap), (560, p.y0), (1060, p.y0)), p.S((STEM + p.w + p.gap, p.m), (560, p.m), z='f'), p.S((560 + h + p.gap, p.m), (1000, p.m)))); g('Œ', 1160)(lambda p, h: (p.S((1120, p.y1), (RND + h, p.y1, p.R), (RND + h, p.y0, p.R), (1120, p.y0)), p.S((600, CAP - p.w - p.gap), (600, p.w + p.gap)), p.S((600 + h + p.gap, p.m), (1060, p.m))))
g('Ø', 840)(lambda p, h: (loop(p, h, RND, 776), p.slant(690, 1, 760, 150, -1, -60, p.w * .9))); g('Ł', 640)(lambda p, h: (p.S((STEM + 40 + h, CAP), (STEM + 40 + h, p.y0), (616, p.y0)), p.slant(330, 1, 470, 24, -1, 270))); g('Đ Ð', 820)(lambda p, h: (G['D'](p), p.move(20, 0), setattr(p, 'adv', 820), p.S((20, p.m), (380, p.m)))); g('ẞ ß', 740)(lambda p, h: (G['B'](p)))
g('Þ', 700)(lambda p, h: (p.S((STEM + h, CAP), (STEM + h, 0)), p.S((STEM + p.w + p.gap, 560), (640 - h, 560, 190), (640 - h, 180, 190), (STEM + h, 180), z='f')))
# lower case is the same alphabet; the plain O and A are kept as a stylistic set
PLAIN = {'O': lambda p: (setattr(p, 'adv', 840), loop(p, p.w / 2, RND, 776)), 'A': lambda p: (setattr(p, 'adv', 800), legs(p, p.w / 2, 24, 776), p.S((232, 200), (568, 200)) )}
import unicodedata as UD
MK = {}
w_ = lambda p: p.w * .9
MK['\u0301'] = lambda p: p.slant(110, 1, 150, -60, -1, 0, w_(p)); MK['\u0300'] = lambda p: p.slant(-110, -1, 150, 60, 1, 0, w_(p)); MK['\u0302'] = lambda p: p.S((-150, 0), (0, 130), (150, 0), a='h', z='h', w=w_(p)); MK['\u030c'] = lambda p: p.S((-150, 150), (0, 20), (150, 150), a='h', z='h', w=w_(p))
MK['\u0308'] = lambda p: [p.disc(x, 70, p.w * .55 + 9) for x in (-120, 120)]; MK['\u0307'] = lambda p: p.disc(0, 70, p.w * .55 + 9); MK['\u0304'] = lambda p: p.S((-160, 60), (160, 60), w=w_(p)); MK['\u030a'] = lambda p: p.S((-95 + p.w * .4, 185 - p.w * .4, 95 - p.w * .4), (95 - p.w * .4, 185 - p.w * .4, 95 - p.w * .4), (95 - p.w * .4, -5 + p.w * .4, 95 - p.w * .4), (-95 + p.w * .4, -5 + p.w * .4, 95 - p.w * .4), closed=True, w=p.w * .8)
MK['\u0303'] = lambda p: p.S((-170, 40), (-70, 110), (70, 30), (170, 100), a='f', z='f', w=w_(p)); MK['\u030b'] = lambda p: (p.slant(0, 1, 150, -140, -1, 0, w_(p)), p.slant(190, 1, 150, 50, -1, 0, w_(p))); MK['\u0306'] = lambda p: p.S((-140, 150), (-140, 30, 90), (140, 30, 90), (140, 150), w=w_(p))
UN = {'\u0327': lambda p: p.S((0, 10), (0, -80), (70, -80), (70, -190), (-60, -190), a='f', w=p.w * .8), '\u0328': lambda p: p.S((150, 10), (90, -90), (90, -180), (210, -180), a='f', w=p.w * .8), '\u0326': lambda p: p.slant(40, 1, -60, -50, -1, -190, w_(p)), '\u0323': lambda p: p.disc(0, -110, p.w * .55 + 9)}
def comp(ch):
    d = UD.normalize('NFD', ch)
    if len(d) != 2 or d[0] not in G: return
    b, m = d
    if m not in MK and m not in UN: return
    def f(p):
        G[b](p); i = len(p.c); (MK.get(m) or UN[m])(p); p.move(p.adv / 2, CAP + 62 if m in MK else 0, i)
    return f
for c in [*range(0xC0, 0x180), *range(0x218, 0x21C), *range(0x1E80, 0x1E9E), *range(0x388, 0x3AC), *range(0x400, 0x410), 0x419]:
    ch = chr(c)
    if ch not in G and ch.upper() == ch and (f := comp(ch)): G[ch] = f
for c in list(G):
    lo = c.lower()
    if len(lo) == 1 and lo != c and lo not in G: G[lo] = G[c]
G['ς'] = G['Σ']; G['ß'] = G['ẞ']; G['ı'] = G['I']
for a, b in {'ά': 'Ά', 'έ': 'Έ', 'ή': 'Ή', 'ί': 'Ί', 'ό': 'Ό', 'ύ': 'Ύ', 'ώ': 'Ώ'}.items():
    if b in G: G[a] = G[b]
