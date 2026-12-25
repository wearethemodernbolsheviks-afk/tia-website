"""TIA Sektor: a typeface of the site's own, drawn here from strokes. Nothing is taken from another font.

Heavy, wide, every curve an octagon, like lettering cut in steel plate. Used for the largest headings (always in capitals).
Latin with accents, Cyrillic, figures, punctuation, arrows.

    python3 tools/build_font.py        writes assets/fonts/TIASektor-Wide.woff2 and .ttf"""
import math
import unicodedata
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.affinity import scale as sscale, translate
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union

OUT = Path(__file__).resolve().parent.parent / 'assets' / 'fonts'
CAP, XH, ASC, DESC = 700, 530, 740, -190


def line_x(p, d, q, e):
    """where p + t d meets q + s e"""
    k = d[0] * e[1] - d[1] * e[0]
    if abs(k) < 1e-6:
        return None
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / k
    return p[0] + t * d[0], p[1] + t * d[1]


class Cut:
    """One cut of the face: how thick a stem is, how thick a bar is, how big a corner comes off."""
    def __init__(self, name, V, H, c, slit, side, slant, narrow=1.0, tear=0, oct=0):
        self.name, self.V, self.H, self.c, self.slit, self.side, self.slant, self.nw, self.tear, self.oct = name, V, H, c, slit, side, slant, narrow, tear, oct
        self.k = 1.0          # small letters are a little lighter than capitals

    def w8(self, a, b, m=1.0):
        dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1]); n = math.hypot(dx, dy) or 1
        return (self.V * (dy / n) ** 2 + self.H * (dx / n) ** 2) * self.k * m

    def st(self, *pts, closed=False, s0=0, s1=0, m=1.0, keep=()):
        """a stroke through pts. s0, s1: how far the end leans. Right-angled turns lose their corner, except those numbered in keep"""
        P = []; n = len(pts)
        for i, p in enumerate(pts):
            a, b = pts[i - 1], pts[(i + 1) % n]
            if self.oct and i not in keep and (closed or 0 < i < n - 1):
                da, db = (a[0] - p[0], a[1] - p[1]), (b[0] - p[0], b[1] - p[1]); la, lb = math.hypot(*da), math.hypot(*db)
                if la > 1 and lb > 1 and abs(da[0] * db[0] + da[1] * db[1]) < 1e-3 * la * lb:
                    ca, cb = min(self.oct, la * .5), min(self.oct, lb * .5); k = min(ca, cb)
                    P += [(p[0] + da[0] / la * k, p[1] + da[1] / la * k), (p[0] + db[0] / lb * k, p[1] + db[1] / lb * k)]; continue
            P.append(p)
        P = [p for i, p in enumerate(P) if i == 0 or p != P[i - 1]]
        n = len(P); segs = [(P[i], P[(i + 1) % n]) for i in range(n if closed else n - 1)]
        off = []
        for a, b in segs:
            L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); nrm = (-d[1], d[0]); w = self.w8(a, b, m) / 2
            off.append((d, [((a[0] + s * nrm[0] * w, a[1] + s * nrm[1] * w), (b[0] + s * nrm[0] * w, b[1] + s * nrm[1] * w)) for s in (1, -1)], w))
        rings = []
        for side in (0, 1):
            r = []
            if not closed:
                d, o, w = off[0]; k = s0 * (1 if side == 0 else -1); r.append((o[side][0][0] - d[0] * k, o[side][0][1] - d[1] * k))
            for i in range(len(segs) if closed else len(segs) - 1):
                j = (i + 1) % len(segs); x = line_x(off[i][1][side][0], off[i][0], off[j][1][side][0], off[j][0])
                r.append(x or off[i][1][side][1])
            if not closed:
                d, o, w = off[-1]; k = s1 * (1 if side == 0 else -1); r.append((o[side][1][0] + d[0] * k, o[side][1][1] + d[1] * k))
            rings.append(r)
        if closed:
            a, b = Polygon(rings[0]).buffer(0), Polygon(rings[1]).buffer(0)
            return a.symmetric_difference(b) if a.area > b.area else b.symmetric_difference(a)
        return Polygon(rings[0] + rings[1][::-1]).buffer(0)


def draw(F, base):
    """All the glyphs: name -> (outline, advance). F is a Cut."""
    G = {}
    S = F.st

    def put(ch, shapes, w, l=None, r=None, clip=None):
        g = unary_union([s for s in shapes if s is not None])
        if clip:
            g = g.intersection(box(-900, clip[0], 2400, clip[1]))
        l = F.side if l is None else l; r = F.side if r is None else r
        G[ch] = (translate(g, l, 0), w + l + r)

    def met(h, w):
        """edges of the middle of the strokes in a box w by h"""
        v, z = F.V * F.k, F.H * F.k
        return v / 2, w - v / 2, h - z / 2, z / 2

    sl = F.slant
    slit = lambda x, y, up=1: Polygon([(x - F.slit / 2, y - 200), (x + F.slit / 2, y - 200), (x + F.slit / 2, y + 200), (x - F.slit / 2, y + 200)]) if F.slit else Polygon()

    def bar(x0, x1, y, gap=None, s0=0, s1=0):
        """a crossbar; gap 'l' or 'r' leaves the slit between it and the stem on that side"""
        g = S((x0, y), (x1, y), s0=s0, s1=s1); v = F.V * F.k / 2
        if gap and F.slit:
            for side in gap:
                x = x0 + v if side == 'l' else x1 - v
                g = g.difference(box(x - 1, y - 300, x + F.slit, y + 300) if side == 'l' else box(x - F.slit, y - 300, x + 1, y + 300))
        return g

    def dot(x, y, r=None):
        r = r or F.V * F.k * 0.54; c = r * 0.6
        return Polygon([(x - r, y + r), (x + r - c, y + r), (x + r, y + r - c), (x + r, y - r), (x - r + c, y - r), (x - r, y - r + c)])

    # ------------------------------------------------ capitals. Each is a function of its height, so Cyrillic small letters come from them too
    def caps(h, put, sub=''):
        N = lambda w: round(w * F.nw * (1 if h == CAP else 0.84))
        c = F.c * (1 if h == CAP else 0.86); M = h * 0.5 + (0 if h != CAP else 4)
        D = {}

        def O(w):
            L, R, T, B = met(h, w); return S((L, T), (R - c, T), (R, T - c), (R, B), (L + c, B), (L, B + c), closed=True)
        w = N(640); L, R, T, B = met(h, w)
        D['O'] = ([O(w)], w)
        c2 = c * 1.75
        D['A'] = ([S((L, 0), (L, T - c2), (L + c2, T), (R, T), (R, 0)), bar(L, R, h * 0.34, 'l')], w)
        w = N(610); L, R, T, B = met(h, w); u = R - 26
        D['B'] = ([S((L, M), (L, T), (u - c, T), (u, T - c), (u, M), keep=(1,)), S((L, M), (R - c * .8, M), (R, M - c * .8), (R, B), (L, B), closed=True, keep=(0, 4))], w)
        D['Bcyr'] = ([S((w - 30, T), (L, T), (L, B), (R, B), (R, M - c * .6), (R - c * .8, M + 14), (L, M + 14), s0=sl, keep=(1, 2))], w)
        D['Soft'] = ([S((L, h), (L, B), (R, B), (R, M - c * .6), (R - c * .8, M + 14), (L, M + 14), keep=(1,))], w)
        w = N(600); L, R, T, B = met(h, w)
        D['C'] = ([S((w, T), (L, T), (L, B + c), (L + c, B), (w, B), s0=sl, s1=sl)], w)
        w = N(640); L, R, T, B = met(h, w)
        D['D'] = ([S((L, T), (R - c2, T), (R, T - c2), (R, B + c), (R - c, B), (L, B), closed=True, keep=(0, 5))], w)
        w = N(560); L, R, T, B = met(h, w)
        D['E'] = ([S((w, T), (L, T), (L, B), (w, B), s0=sl, s1=-sl, keep=(1, 2)), bar(L, w - 50, M, 'l', s1=sl)], w)
        D['F'] = ([S((w, T), (L, T), (L, 0), s0=sl, keep=(1,)), bar(L, w - 60, M - 14, 'l', s1=sl)], w)
        D['Ge'] = ([S((w, T), (L, T), (L, 0), s0=sl, keep=(1,))], w - 20)
        w = N(630); L, R, T, B = met(h, w)
        D['G'] = ([S((w - 10, T), (L, T), (L, B + c), (L + c, B), (R, B), (R, M - 20), (w * .5, M - 20), s0=sl, s1=sl, keep=(5,))], w)
        D['H'] = ([S((L, 0), (L, h)), S((R, 0), (R, h)), bar(L, R, M, 'l')], w)
        v = F.V * F.k
        D['I'] = ([S((v / 2, 0), (v / 2, h))], v)
        w = N(520); L, R, T, B = met(h, w)
        D['J'] = ([S((R, h), (R, B), (L + c, B), (L, B + c), (L, h * .36))], w)
        w = N(620); L, R, T, B = met(h, w); k = L + N(150)
        kk = [S((L, 0), (L, h)), bar(L, k + 30, M, 'l'), S((k, M - 30), (R + 10, h + 60)).intersection(box(0, 0, w + 60, h)), S((k, M + 30), (R + 10, -60)).intersection(box(0, 0, w + 60, h))]
        D['K'] = (kk, w + 10)
        w = N(540); L, R, T, B = met(h, w)
        D['L'] = ([S((L, h), (L, B), (w, B), s1=-sl, keep=(1,))], w)
        w = N(840); L, R, T, B = met(h, w)
        D['M'] = ([S((L, 0), (L, T), (R - c, T), (R, T - c), (R, 0)), S((w / 2, T), (w / 2, h * .3))], w)
        D['W'] = ([S((L, h), (L, B + c), (L + c, B), (R, B), (R, h)), S((w / 2, B), (w / 2, h * .7))], w)
        D['Sha'] = ([S((L, h), (L, B + c), (L + c, B), (R, B), (R, h)), S((w / 2, B), (w / 2, h))], w)
        D['Shcha'] = ([S((L, h), (L, B + c), (L + c, B), (w + 70, B)), S((R, B), (R, h)), S((w / 2, B), (w / 2, h)), S((w + 70 - v / 2, B), (w + 70 - v / 2, -120))], w + 70)
        D['Yu'] = ([S((L, 0), (L, h)), bar(L, L + N(230), M, 'l'), translate(O(N(540)), w - N(540), 0)], w)
        w = N(660); L, R, T, B = met(h, w); g = v * 1.32
        dia = lambda a, b: Polygon([(a[0] - g / 2, a[1]), (a[0] + g / 2, a[1]), (b[0] + g / 2, b[1]), (b[0] - g / 2, b[1])])
        D['N'] = ([S((L, 0), (L, h)), S((R, 0), (R, h)), dia((L + (g - v) / 2, h), (R - (g - v) / 2, 0))], w)
        D['Ii'] = ([S((L, 0), (L, h)), S((R, 0), (R, h)), dia((R - (g - v) / 2, h), (L + (g - v) / 2, 0))], w)
        w = N(600); L, R, T, B = met(h, w); m = h * .42
        D['P'] = ([S((L, 0), (L, T), (R - c, T), (R, T - c), (R, m), (L, m), keep=(1,))], w)
        w = N(640); L, R, T, B = met(h, w)
        D['Q'] = ([O(w), dia((w * .56, h * .36), (w * .86, -96))], w)
        w = N(620); L, R, T, B = met(h, w); u = R - 16
        D['R'] = ([S((L, 0), (L, T), (u - c, T), (u, T - c), (u, m + 14), (L, m + 14), keep=(1,)), S((w * .5, m + 14), (R - c * .7, m + 14), (R, m + 14 - c * .7), (R, 0))], w)
        D['Ya'] = ([sscale(unary_union(D['R'][0]), -1, 1, origin=(w / 2, 0))], w)
        w = N(600); L, R, T, B = met(h, w)
        D['S'] = ([S((w - 10, T), (L + c, T), (L, T - c), (L, M), (R, M), (R, B + c), (R - c, B), (0, B), s0=sl, s1=sl)], w)
        w = N(620); L, R, T, B = met(h, w)
        D['T'] = ([S((0, T), (w, T), s0=0, s1=sl), S((w / 2, T), (w / 2, 0))], w)
        w = N(640); L, R, T, B = met(h, w)
        D['U'] = ([S((L, h), (L, B + c), (L + c, B), (R, B), (R, h))], w)
        q = v * 1.12

        def vee(w, x, flat=.5):
            a = Polygon([(x, h), (x + q, h), (x + w / 2 + q * .5, 0), (x + w / 2 - q * .5, 0)]); return a.union(sscale(a, -1, 1, origin=(x + w / 2, 0)))
        w = N(660)
        D['V'] = ([vee(w, 0)], w)
        w = N(640); a = Polygon([(0, h), (q * 1.12, h), (w, 0), (w - q * 1.12, 0)])
        D['X'] = ([a, sscale(a, -1, 1, origin=(w / 2, 0))], w)
        ww = w + N(190)
        D['Zhe'] = ([a, sscale(a, -1, 1, origin=(w / 2, 0)), S((w / 2, 0), (w / 2, h))], w) if False else ([translate(unary_union([a, sscale(a, -1, 1, origin=(w / 2, 0))]), N(95), 0), S((ww / 2, 0), (ww / 2, h))], ww)
        w = N(620); L, R, T, B = met(h, w); y = h * .4
        D['Y'] = ([S((L, h), (L, y + c), (L + c, y), (R, y), (R, h)), S((w / 2, y), (w / 2, 0))], w)
        D['Che'] = ([S((L, h), (L, y + c), (L + c, y), (R, y)), S((R, 0), (R, h))], w)
        D['Ucyr'] = ([S((L, h), (L, y + c), (L + c, y), (R, y)), S((R, h), (R, B), (20, B), s1=sl)], w)
        w = N(600); L, R, T, B = met(h, w); hz = F.H * F.k; e = q * 1.2
        D['Z'] = ([S((0, T), (w, T)), S((0, B), (w, B), s1=-sl), Polygon([(w - e, h - hz), (w, h - hz), (e, hz), (0, hz)])], w)
        D['Pe'] = ([S((L, 0), (L, T), (R - c, T), (R, T - c), (R, 0), keep=(1,))], w)
        D['El'] = ([S((0, B), (L * .9, B), (L + N(60), B + c), (L + N(60), T), (R, T), (R, 0))], w)
        w = N(640); L, R, T, B = met(h, w)
        D['De'] = ([S((L + N(60), B), (L + N(60), T - c), (L + N(60) + c, T), (R - N(50), T), (R - N(50), B)), S((0, B), (w, B)), S((L, B), (L, -120)), S((R, B), (R, -120))], w)
        D['Tse'] = ([S((L, h), (L, B), (w + 20, B)), S((R - 30, B), (R - 30, h)), S((w + 20 - v / 2, B), (w + 20 - v / 2, -120))], w + 20)
        D['Ze'] = ([S((0, T), (R - c, T), (R, T - c), (R, B), (0, B), s0=0, s1=sl), bar(w * .3, R, M, None, s0=sl)], w)
        D['Ee'] = ([S((0, T), (R - c, T), (R, T - c), (R, B), (0, B), s1=sl), bar(w * .28, R, M, None, s0=sl)], w)
        w = N(760); L, R, T, B = met(h, w); a, b = h * .2, h * .84
        D['Ef'] = ([S((L, b - F.H / 2), (R - c, b - F.H / 2), (R, b - F.H / 2 - c), (R, a), (L + c, a), (L, a + c), closed=True), S((w / 2, 0), (w / 2, h))], w)
        w = N(800); L, R, T, B = met(h, w); u = N(560); U = u - v / 2
        D['Yery'] = ([S((L, h), (L, B), (U, B), (U, M - c * .6), (U - c * .8, M + 14), (L, M + 14)), S((R, 0), (R, h))], w)
        D['Hard'] = ([translate(unary_union(D['Soft'][0]), N(110), 0), S((0, T), (N(110) + L, T))], N(610) + N(110))
        if F.oct:
            hz = F.H * F.k; q = v * 1.1; P = Polygon; mir = lambda g, x: sscale(g, -1, 1, origin=(x, 0))
            w = N(700); a = P([(0, 0), (q, 0), (w / 2 + q * .45, h), (w / 2 - q * .45, h)]); y = h * .22; leg = a.union(mir(a, w / 2))
            D['A'] = ([leg, box(q * .9, y, w - q * .9, y + hz).intersection(P([(0, 0), (w, 0), (w / 2, h * 1.12)]))], w)
            w = N(840); L, R, T, B = met(h, w); g = P([(0, h), (q * 1.05, h), (w / 2 + q * .5, h * .22), (w / 2 - q * .5, h * .22)])
            D['M'] = ([S((L, 0), (L, h)), S((R, 0), (R, h)), g, mir(g, w / 2)], w)
            w = N(980); u = w / 4; g = P([(0, h), (q, h), (u + q * .5, 0), (u - q * .5, 0)]); g2 = P([(u - q * .5, 0), (u + q * .5, 0), (w / 2 + q * .4, h), (w / 2 - q * .4, h)]); half = g.union(g2)
            D['W'] = ([half, mir(half, w / 2)], w)
            w = N(660); y = h * .4; g = P([(0, h), (q * 1.06, h), (w / 2 + v * .5, y), (w / 2 - v * .5, y)])
            D['Y'] = ([g, mir(g, w / 2), S((w / 2, 0), (w / 2, y + 4))], w)
            w = N(620); L, R, T, B = met(h, w); m = h * .42
            D['R'] = ([S((L, 0), (L, T), (R - c, T), (R, T - c), (R, m), (L, m), keep=(1,)), P([(w * .44, m), (w * .44 + q * 1.08, m), (w + 4, 0), (w + 4 - q * 1.12, 0)])], w)
            D['Ya'] = ([mir(unary_union(D['R'][0]), w / 2)], w)
        for n, (sh, wd) in D.items():
            put(n + sub, sh, wd)
    F.k = 1.0
    caps(CAP, put)
    F.k = 0.93
    caps(XH, put, '.sc')

    # ------------------------------------------------ small letters
    h, a, d = XH, ASC, DESC; c = F.c * .86; N = lambda w: round(w * F.nw)
    w = N(510); L, R, T, B = met(h, w); TA = a - F.H * F.k / 2; DB = d + F.H * F.k / 2; v = F.V * F.k; hz = F.H * F.k; q = v * 1.12
    m = h * .55
    put('a', [S((24, T), (R - c, T), (R, T - c), (R, 0)), S((R, B), (L + c * .7, B), (L, B + c * .7), (L, m), (R, m))], w)
    put('b', [S((L, a), (L, B), (R, B), (R, T - c), (R - c, T), (L, T), keep=(1,))], w)
    put('c', [S((w - 24, T), (L, T), (L, B + c), (L + c, B), (w - 24, B), s0=sl * .8, s1=sl * .8)], w - 24)
    put('d', [S((R, a), (R, B), (L + c, B), (L, B + c), (L, T), (R, T), keep=(1,))], w)
    m = h * .48
    put('e', [S((L, m), (R, m), (R, T - c), (R - c, T), (L, T), (L, B + c), (L + c, B), (w - 14, B), s1=sl * .8, keep=(1,))], w)
    f = N(350); x = N(80) + v / 2
    put('f', [S((f, TA), (x + c, TA), (x, TA - c), (x, 0), s0=sl * .8), S((0, T), (f - 14, T), s1=sl * .8)], f, l=F.side * .4, r=F.side * .3)
    put('g', [S((R, T), (L, T), (L, B + c), (L + c, B), (R, B)), S((R, h), (R, DB), (24, DB), s1=sl * .8)], w)
    put('h', [S((L, 0), (L, a)), S((L, T), (R - c, T), (R, T - c), (R, 0))], w)
    dy = a - v * .54
    put('i', [S((v / 2, 0), (v / 2, h)), dot(v / 2, dy + 6)], v)
    put('dotlessi', [S((v / 2, 0), (v / 2, h))], v)
    put('j', [S((v / 2 + 60, h), (v / 2 + 60, DB), (-30, DB), s1=sl * .8), dot(v / 2 + 60, dy + 6)], v + 60, l=F.side * .3)
    k = L + N(110); wk = N(490)
    put('k', [S((L, 0), (L, a)), bar(L, k + 20, h * .5, 'l'), S((k, h * .5 - 26), (wk - v / 2 + 6, h + 50)).intersection(box(0, 0, 900, h)), S((k, h * .5 + 26), (wk - v / 2 + 6, -50)).intersection(box(0, 0, 900, h))], wk + 6, r=F.side * .6)
    put('l', [S((L, a), (L, B), (v + N(78), B), s1=-sl * .5)], v + N(78), r=F.side * .5)
    wm = N(790); Rm = wm - v / 2
    put('m', [S((L, 0), (L, T), (Rm - c, T), (Rm, T - c), (Rm, 0), keep=(1,)), S((wm / 2, T), (wm / 2, 0))], wm)
    put('n', [S((L, 0), (L, T), (R - c, T), (R, T - c), (R, 0), keep=(1,))], w)
    put('o', [S((L, T), (R - c, T), (R, T - c), (R, B), (L + c, B), (L, B + c), closed=True)], w)
    put('p', [S((L, d), (L, T), (R - c, T), (R, T - c), (R, B), (L, B), keep=(1,))], w)
    put('q', [S((R, d), (R, T), (L, T), (L, B + c), (L + c, B), (R, B), keep=(1,))], w)
    put('r', [S((L, 0), (L, T), (N(360), T), s1=sl * .8, keep=(1,))], N(360), r=F.side * .62)
    ws = N(480); Rs = ws - v / 2; m = h * .5
    put('s', [S((ws - 8, T), (L + c * .8, T), (L, T - c * .8), (L, m), (Rs, m), (Rs, B + c * .8), (Rs - c * .8, B), (0, B), s0=sl * .7, s1=sl * .7)], ws)
    x = N(70) + v / 2; wt = N(360)
    put('t', [S((x, a - 60), (x, B + c * .8), (x + c * .8, B), (wt, B), s1=-sl * .6), S((0, T), (wt - 14, T), s1=sl * .8)], wt, l=F.side * .4, r=F.side * .4)
    put('u', [S((L, h), (L, B + c), (L + c, B), (R, B)), S((R, 0), (R, h))], w)

    def vee(w, x):
        a = Polygon([(x, h), (x + q, h), (x + w / 2 + q * .5, 0), (x + w / 2 - q * .5, 0)]); return a.union(sscale(a, -1, 1, origin=(x + w / 2, 0)))
    put('v', [vee(N(530), 0)], N(530), l=F.side * .45, r=F.side * .45)
    put('w', [S((L, h), (L, B + c), (L + c, B), (Rm, B), (Rm, h)), S((wm / 2, B), (wm / 2, h * .86))], wm)
    if F.oct:
        ww = N(790); u = ww / 4; P = Polygon; g = P([(0, h), (q, h), (u + q * .5, 0), (u - q * .5, 0)]).union(P([(u - q * .5, 0), (u + q * .5, 0), (ww / 2 + q * .4, h), (ww / 2 - q * .4, h)]))
        put('w', [g, sscale(g, -1, 1, origin=(ww / 2, 0))], ww, l=F.side * .45, r=F.side * .45)
    wx = N(520); a1 = Polygon([(0, h), (q * 1.14, h), (wx, 0), (wx - q * 1.14, 0)])
    put('x', [a1, sscale(a1, -1, 1, origin=(wx / 2, 0))], wx, l=F.side * .5, r=F.side * .5)
    put('y', [S((L, h), (L, B + c), (L + c, B), (R, B)), S((R, h), (R, DB), (24, DB), s1=sl * .8)], w)
    wz = N(470); e = q * 1.2
    put('z', [S((0, T), (wz, T)), S((0, B), (wz, B), s1=-sl * .6), Polygon([(wz - e, h - hz), (wz, h - hz), (e, hz), (0, hz)])], wz, l=F.side * .8, r=F.side * .8)

    # ------------------------------------------------ figures, all one width
    F.k = 0.97; h = CAP; w = N(560); L, R, T, B = met(h, w); c = F.c; v = F.V * F.k; hz = F.H * F.k; M = h * .5; q = v * 1.12
    dg = {'zero': [S((L, T), (R - c, T), (R, T - c), (R, B), (L + c, B), (L, B + c), closed=True)] + ([Polygon([(w * .5 - 30, h * .40), (w * .5 + 30, h * .47), (w * .5 + 30, h * .60), (w * .5 - 30, h * .53)])] if w - 2 * v > 150 else []),
          'one': [S((w * .14, T), (w * .56, T), (w * .56, 0), s0=0, keep=(1,))],
          'two': [S((0, T), (R - c, T), (R, T - c), (R, M), (L + c, M), (L, M - c), (L, B), (w, B), s1=-sl, keep=(6,))],
          'three': [S((0, T), (R - c, T), (R, T - c), (R, B), (0, B), s1=sl), bar(w * .26, R, M, None, s0=sl)],
          'four': [S((L, h), (L, h * .32), (w + 10, h * .32), keep=(1,)), S((R - 20, h * .7), (R - 20, 0))],
          'five': [S((w - 10, T), (L, T), (L, M + 12), (R - c, M + 12), (R, M + 12 - c), (R, B), (0, B), s0=sl, s1=sl, keep=(1, 2))],
          'six': [S((w - 20, T), (L, T), (L, B + c), (L + c, B), (R, B), (R, M + 12 - c), (R - c, M + 12), (L, M + 12), s0=sl)],
          'seven': [S((0, T), (w, T)), Polygon([(w - q * 1.05, h - hz), (w, h - hz), (w * .5 + q * .1, 0), (w * .5 - q * .95, 0)])],
          'eight': [S((L + c, T), (R - c, T), (R, T - c), (R, M), (L, M), (L, T - c), closed=True), S((L, M), (R, M), (R, B + c), (R - c, B), (L + c, B), (L, B + c), closed=True)],
          'nine': [S((R, M - 12), (L, M - 12), (L, T), (R - c, T), (R, T - c), (R, B), (20, B), s1=sl)]}
    for n, sh in dg.items():
        put(n, sh, w, l=F.side * .95, r=F.side * .95)

    # ------------------------------------------------ marks
    F.k = 1.0; v = F.V; hz = F.H; r = v * .56; sd = F.side
    put('period', [dot(r, r)], 2 * r)
    comma = lambda x, y: Polygon([(x - r, y + r), (x + r, y + r), (x + r, y - r * .6), (x - r * .1, y - r * 2.3), (x - r, y - r * 2.3), (x - r * .1, y - r)])
    put('comma', [comma(r, r)], 2 * r)
    put('colon', [dot(r, r), dot(r, XH - r)], 2 * r)
    put('semicolon', [comma(r, r), dot(r, XH - r)], 2 * r)
    put('ellipsis', [dot(r, r), dot(r * 4, r), dot(r * 7, r)], 8 * r)
    put('periodcentered', [dot(r, 290)], 2 * r)
    put('bullet', [dot(r * 1.4, 290, r * 1.4)], 2.8 * r)
    ex = Polygon([(0, CAP), (v * 1.05, CAP), (v * .86, 220), (v * .19, 220)])
    put('exclam', [ex, dot(v * .52, r)], v * 1.05)
    put('exclamdown', [sscale(unary_union([ex, dot(v * .52, r)]), 1, -1, origin=(0, 265))], v * 1.05)
    w = N(500); L, R, T, B = met(CAP, w); c = F.c
    qm = [S((0, T), (R - c, T), (R, T - c), (R, 350), (w * .5, 350), (w * .5, 215)), dot(w * .5, r)]
    put('question', qm, w)
    put('questiondown', [sscale(unary_union(qm), -1, -1, origin=(w / 2, 265))], w)
    tick = lambda x, y=CAP: Polygon([(x, y), (x + r * 1.5, y), (x + r * 1.5, y - r * 1.4), (x + r * .55, y - r * 3), (x, y - r * 3)])
    ltick = lambda x: sscale(tick(x), -1, -1, origin=(x + r * .75, CAP - r * 1.5))
    for n, sh in (('quoteright', [tick(0)]), ('quoteleft', [ltick(0)]), ('quotedblright', [tick(0), tick(r * 2.3)]), ('quotedblleft', [ltick(0), ltick(r * 2.3)]),
                  ('quotesinglbase', [tick(0, r * 2)]), ('quotedblbase', [tick(0, r * 2), tick(r * 2.3, r * 2)])):
        put(n, sh, r * 1.5 if 'dbl' not in n else r * 3.8, l=sd * .8, r=sd * .8)
    put('quotesingle', [box(0, CAP - 210, v * .8, CAP)], v * .8)
    put('quotedbl', [box(0, CAP - 210, v * .8, CAP), box(v * 1.3, CAP - 210, v * 2.1, CAP)], v * 2.1)
    for n, wd in (('hyphen', 260), ('endash', 420), ('emdash', 760), ('minus', 460), ('underscore', 560)):
        y = -110 if n == 'underscore' else 285
        put(n, [S((0, y), (wd, y), s0=sl * .6 if n != 'minus' else 0, s1=sl * .6 if n != 'minus' else 0)], wd)
    X = 460; y = 285
    put('plus', [S((0, y), (X, y)), S((X / 2, y - X / 2), (X / 2, y + X / 2), m=hz / v)], X)
    put('equal', [S((0, y + 105), (X, y + 105)), S((0, y - 105), (X, y - 105))], X)
    t = hz * .72; cr = Polygon([(-t / 2, -230), (t / 2, -230), (t / 2, 230), (-t / 2, 230)])
    from shapely.affinity import rotate
    put('multiply', [translate(rotate(cr, 45, origin=(0, 0)), X / 2, y), translate(rotate(cr, -45, origin=(0, 0)), X / 2, y)], X)
    put('divide', [S((0, y), (X, y)), dot(X / 2, y + 180, r * .8), dot(X / 2, y - 180, r * .8)], X)
    put('asterisk', [translate(rotate(sscale(cr, .8, .8, origin=(0, 0)), an, origin=(0, 0)), 200, 510) for an in (0, 60, -60)], 400)
    g = hz * .95
    ang = Polygon([(0, y), (330, y + 250), (330, y + 250 - g * 1.2), (g * 1.4, y), (330, y - 250 + g * 1.2), (330, y - 250)])
    put('less', [ang], 330); put('greater', [sscale(ang, -1, 1, origin=(165, 0))], 330)
    gl = sscale(ang, .72, .72, origin=(0, y))
    put('guilsinglleft', [gl], 238); put('guillemotleft', [gl, translate(gl, 200, 0)], 438)
    put('guilsinglright', [sscale(gl, -1, 1, origin=(119, 0))], 238); put('guillemotright', [sscale(unary_union([gl, translate(gl, 200, 0)]), -1, 1, origin=(219, 0))], 438)
    put('slash', [Polygon([(0, -90), (v, -90), (400, 790), (400 - v, 790)])], 400, l=sd * .4, r=sd * .4)
    put('backslash', [Polygon([(400, -90), (400 - v, -90), (0, 790), (v, 790)])], 400, l=sd * .4, r=sd * .4)
    put('bar', [box(0, -150, v * .7, 800)], v * .7)
    lo, hi = -110, 790; z = hz / 2; W = 230
    pr = S((W, hi - z), (v / 2 + 90, hi - z), (v / 2, hi - z - 90), (v / 2, lo + z + 90), (v / 2 + 90, lo + z), (W, lo + z))
    br = S((W, hi - z), (v / 2, hi - z), (v / 2, lo + z), (W, lo + z))
    cb = unary_union([S((W + 50, hi - z), (v / 2 + 70, hi - z), (v / 2 + 70, lo + z), (W + 50, lo + z)), S((0, 340), (v / 2 + 70, 340))])
    for n, m2, s in (('parenleft', 'parenright', pr), ('bracketleft', 'bracketright', br), ('braceleft', 'braceright', cb)):
        wd = W + (50 if s is cb else 0)
        put(n, [s], wd, r=sd * .5); put(m2, [sscale(s, -1, 1, origin=(wd / 2, 0))], wd, l=sd * .5)
    w = N(700); L, R, T, B = met(CAP, w)
    amp = [S((w * .72, 470), (w * .72, T - c * .6), (w * .72 - c * .6, T), (L + 40, T), (L + 40, CAP * .54), (L + 40 + 60, CAP * .5), (w - 10, 0 - 60)).intersection(box(0, 0, 900, CAP)), S((L + 100, CAP * .5), (L + c * .7, CAP * .5), (L, CAP * .5 - c * .7), (L, B), (w * .56, B), (w * .82, 330))]
    put('ampersand', amp, w)
    w = 860; Fk = F.k; F.k = .72; L, R, T, B = met(CAP, w); T, B = CAP - 10, -90
    put('at', [S((w * .8, B), (L + 90, B), (L, B + 90), (L, T), (R - 90, T), (R, T - 90), (R, 130), (w * .68, 130), (w * .68, 470)), S((w * .68, 470), (w * .32, 470), (w * .32, 130), (w * .68, 130))], w); F.k = Fk
    F.k = .78; w = 600
    put('numbersign', [S((0, 230), (w - 20, 230)), S((20, 470), (w, 470)), Polygon([(110, 0), (110 + v * .8, 0), (260, CAP), (260 - v * .8, CAP)]), Polygon([(350, 0), (350 + v * .8, 0), (500, CAP), (500 - v * .8, CAP)])], w)
    c3 = 60; o = lambda x, y: S((x + v * .39, y + 270 - hz * .39), (x + 250 - v * .39 - c3, y + 270 - hz * .39), (x + 250 - v * .39, y + 270 - hz * .39 - c3), (x + 250 - v * .39, y + hz * .39), (x + v * .39 + c3, y + hz * .39), (x + v * .39, y + hz * .39 + c3), closed=True)
    put('percent', [o(0, 430), o(430, 0), Polygon([(130, 0), (130 + v * .8, 0), (550, CAP), (550 - v * .8, CAP)])], 680)
    put('degree', [o(0, 430)], 250)
    F.k = 1.0
    w = N(560)
    put('dollar', [translate(unary_union([G['S'][0]]), -sd, 0), box(N(600) / 2 - v * .35, CAP - 10, N(600) / 2 + v * .35, CAP + 90), box(N(600) / 2 - v * .35, -90, N(600) / 2 + v * .35, 10)], N(600))
    euro = [translate(G['C'][0], -sd + 70, 0), S((0, 410), (440, 410), m=.8, s1=sl), S((0, 285), (400, 285), m=.8, s1=sl)]
    put('Euro', euro, N(600) + 70)
    w = N(560); L, R, T, B = met(CAP, w)
    put('sterling', [S((w - 10, T), (L + 70 + c, T), (L + 70, T - c), (L + 70, B)), S((0, B), (w, B), s1=-sl), S((0, 330), (w * .74, 330), s1=sl)], w)
    put('yen', [translate(G['Y'][0], -sd, 0), S((60, 150), (N(620) - 60, 150), m=.8)], N(620))
    F.k = .62; w = 800; L, R, T, B = met(CAP, w)
    ring = S((L, T), (R - 130, T), (R, T - 130), (R, B), (L + 130, B), (L, B + 130), closed=True)
    put('copyright', [ring, S((560, 480), (280, 480), (280, 220), (560, 220))], w)
    put('registered', [ring, S((280, 170), (280, 500), (540, 500), (540, 330), (280, 330)), S((430, 330), (560, 170))], w)
    F.k = 1.0
    put('section', [S((420, CAP - z), (v / 2, CAP - z), (v / 2, 470), (430 - v / 2, 470), (430 - v / 2, 270)), S((0, z), (430 - v / 2, z), (430 - v / 2, 250), (v / 2, 250), (v / 2, 470))], 430)
    til = Polygon([(0, 220), (0, 220 + g), (150, 350 + g * .4), (310, 270 + g * .4), (460, 370 + g * .4), (460, 370 - g * .6), (310, 270 - g * .6), (150, 350 - g * .6)])
    put('asciitilde', [til], 460)
    put('asciicircum', [Polygon([(0, 440), (g * 1.2, 440), (210, 640), (420 - g * 1.2, 440), (420, 440), (260, CAP), (160, CAP)])], 420)
    # arrows
    W = 640; y = 290; e = 230
    hd = Polygon([(W, y), (W - e, y + e), (W - e - g * 1.25, y + e), (W - g * 1.25, y), (W - e - g * 1.25, y - e), (W - e, y - e)])
    ar = unary_union([hd, S((0, y), (W - g * .8, y))])
    put('arrowright', [ar], W); put('arrowleft', [sscale(ar, -1, 1, origin=(W / 2, y))], W)
    up = translate(rotate(ar, 90, origin=(W / 2, y)), -W / 2 + 230 + 8, 40)
    put('arrowup', [up], 476); put('arrowdown', [sscale(up, 1, -1, origin=(0, 330))], 476)
    ne = translate(unary_union([Polygon([(100, 560), (560, 560), (560, 100), (560 - hz, 100), (560 - hz, 560 - hz), (100, 560 - hz)]), Polygon([(0, 70), (70, 0), (540, 470), (470, 540)])]), 0, 30)
    put('arrowne', [ne], 560)
    put('triright', [Polygon([(0, 40), (0, 600), (420, 320)])], 420); put('tridown', [Polygon([(0, 480), (520, 480), (260, 120)])], 520)
    put('check', [Polygon([(0, 300), (90, 390), (220, 250), (520, 600), (610, 510), (220, 70)])], 610)

    # ------------------------------------------------ the characters on the section signs, on a thousand-unit square: read, picture or map, take apart, make, move, people
    base.k = 1.0; b = Cut('han', *((92, 80) if F.V > 100 else (66, 58)), 0, 0, 0, 0); s = b.st
    han = {
        '读': [s((110, 800), (215, 690)), s((40, 545), (190, 545), (190, 110), (300, 215)), s((640, 850), (640, 610)), s((400, 755), (880, 755)), s((350, 610), (905, 610), (905, 500)), s((450, 520), (530, 445)), s((400, 420), (480, 350)), s((650, 520), (650, 270), (580, 150), (350, -10)), s((340, 270), (950, 270)), s((700, 190), (900, 0))],
        '图': [s((100, 800), (900, 800), (900, -10), (100, -10), closed=True), s((430, 720), (380, 610), (230, 480)), s((370, 625), (680, 625), (600, 500), (450, 390), (215, 290)), s((330, 530), (520, 390), (780, 290)), s((420, 300), (590, 235)), s((330, 175), (650, 65))],
        '析': [s((250, 850), (250, -50)), s((40, 640), (460, 640)), s((240, 600), (170, 400), (45, 230)), s((270, 460), (430, 310)), s((900, 830), (740, 770), (560, 745)), s((560, 790), (560, 330), (520, 130), (420, -40)), s((560, 500), (960, 500)), s((790, 500), (790, -50))],
        '造': [s((120, 800), (220, 690)), s((40, 490), (200, 490), (200, 150), (90, 20)), s((180, 120), (300, 30), (480, 10), (960, 10)), s((490, 830), (440, 700), (350, 600)), s((450, 715), (890, 715)), s((660, 850), (660, 530)), s((340, 530), (950, 530)), s((440, 400), (850, 400), (850, 130), (440, 130), closed=True)],
        '动': [s((80, 740), (450, 740)), s((40, 510), (490, 510)), s((250, 500), (190, 330), (90, 130), (440, 180)), s((350, 330), (470, 90)), s((520, 610), (910, 610), (890, 130), (850, 20), (740, 10)), s((690, 840), (680, 500), (620, 230), (480, -30))],
        '人': [s((500, 830), (480, 560), (380, 280), (60, -20)), s((490, 520), (610, 280), (940, -20))]}
    for ch, sh in han.items():
        G['u%04X' % ord(ch)] = (translate(unary_union(sh), 20, -20), 1040)
    return G


# which drawing each character uses
CYR = dict(zip('АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ', 'A Bcyr B Ge De E Zhe Ze Ii K El M H O Pe P C T Ucyr Ef X Tse Che Sha Shcha Hard Yery Soft Ee Yu Ya'.split()))
LOW = {'а': 'a', 'е': 'e', 'о': 'o', 'р': 'p', 'с': 'c', 'у': 'y', 'х': 'x'}
PUNCT = {'.': 'period', ',': 'comma', ':': 'colon', ';': 'semicolon', '…': 'ellipsis', '·': 'periodcentered', '•': 'bullet', '!': 'exclam', '¡': 'exclamdown', '?': 'question', '¿': 'questiondown', '’': 'quoteright', '‘': 'quoteleft',
         '”': 'quotedblright', '“': 'quotedblleft', '‚': 'quotesinglbase', '„': 'quotedblbase', "'": 'quotesingle', '"': 'quotedbl', '-': 'hyphen', '\u2010': 'hyphen', '\u2011': 'hyphen', '–': 'endash', '—': 'emdash', '−': 'minus', '_': 'underscore', '+': 'plus', '=': 'equal', '×': 'multiply', '÷': 'divide',
         '*': 'asterisk', '<': 'less', '>': 'greater', '‹': 'guilsinglleft', '«': 'guillemotleft', '›': 'guilsinglright', '»': 'guillemotright', '/': 'slash', '\\': 'backslash', '|': 'bar', '(': 'parenleft', ')': 'parenright', '[': 'bracketleft', ']': 'bracketright',
         '{': 'braceleft', '}': 'braceright', '&': 'ampersand', '@': 'at', '#': 'numbersign', '%': 'percent', '°': 'degree', '$': 'dollar', '€': 'Euro', '£': 'sterling', '¥': 'yen', '©': 'copyright', '®': 'registered', '§': 'section', '~': 'asciitilde', '^': 'asciicircum',
         '→': 'arrowright', '←': 'arrowleft', '↑': 'arrowup', '↓': 'arrowdown', '↗': 'arrowne', '▶': 'triright', '►': 'triright', '▾': 'tridown', '▼': 'tridown', '✓': 'check', 'ı': 'dotlessi'}
DIG = dict(zip('0123456789', 'zero one two three four five six seven eight nine'.split()))


def accents(F, G):
    """Accented letters from the plain ones, with marks drawn in the same cut metal."""
    v, z = F.V * .8, F.H * .82; r = v * .5; s = v * .62
    P = lambda pts: Polygon(pts).buffer(0)
    top = {'\u0300': [P([(-130, 150), (-130 + s * 1.5, 150), (70, 0), (70 - s * 1.1, 0)])], '\u0301': [P([(130, 150), (130 - s * 1.5, 150), (-70, 0), (-70 + s * 1.1, 0)])],
           '\u0302': [P([(-150, 0), (-45, 145), (45, 145), (150, 0), (150 - s * 1.3, 0), (0, 85), (-150 + s * 1.3, 0)])], '\u030c': [P([(-150, 145), (-45, 0), (45, 0), (150, 145), (150 - s * 1.3, 145), (0, 60), (-150 + s * 1.3, 145)])],
           '\u0308': [box(-140, 10, -140 + 2 * r, 10 + 2 * r), box(140 - 2 * r, 10, 140, 10 + 2 * r)], '\u0307': [box(-r, 10, r, 10 + 2 * r)], '\u0304': [box(-150, 25, 150, 25 + z)],
           '\u0303': [P([(-160, 15), (-160, 15 + z), (-60, 130), (60, 60 + z * .6), (160, 140), (160, 140 - z), (60, 50 - z * .2), (-60, 130 - z)])], '\u0306': [P([(-140, 140), (-140 + s, 140), (-60, 70), (60, 70), (140 - s, 140), (140, 140), (90, 0), (-90, 0)])],
           '\u030a': [box(-95, 0, 95, 180).difference(box(-95 + z * .62, z * .62, 95 - z * .62, 180 - z * .62))], '\u030b': [P([(20, 150), (20 - s * 1.3, 150), (-140, 0), (-140 + s, 0)]), P([(190, 150), (190 - s * 1.3, 150), (30, 0), (30 + s, 0)])]}
    low = {'\u0327': [P([(-30, 20), (40, 20), (40, -60), (90, -60), (90, -200), (-90, -200), (-90, -200 + z * .8), (10, -200 + z * .8), (10, -130), (-30, -130)])], '\u0328': [P([(-10, 20), (60, 20), (10, -110), (10, -200 + z * .8), (100, -200 + z * .8), (100, -200), (-70, -200), (-70, -110)])]}
    out = {}
    for cp in list(range(0xC0, 0x180)) + [0x218, 0x219, 0x21A, 0x21B, 0x401, 0x451, 0x419, 0x439, 0x1E9E]:
        ch = chr(cp); d = unicodedata.normalize('NFD', ch)
        if len(d) != 2:
            continue
        b, m = d; g = name_of(b)
        if m == '\u0326':
            m = '\u0327'
        if g not in G:
            continue
        if b == 'i':
            g = 'dotlessi'
        shp, adv = G[g]
        x0, y0, x1, y1 = shp.bounds; cx = (x0 + x1) / 2
        if b == 'j':
            continue
        if m == '\u030c' and b in 'dtlL':        # the Czech hook, set beside the stem
            n = P([(0, 0), (v * .9, 0), (v * .9, -90), (v * .4, -210), (0, -210)]); nx = x1 + 24 if b in 'dl' else x1 - 30
            out[ch] = (shp.union(translate(n, nx, 760)), adv + (110 if b in 'dl' else 0)); continue
        if m in top:
            base_y = 52 + (CAP if b.isupper() else (ASC if b in 'hl' else XH))
            out[ch] = (shp.union(translate(unary_union(top[m]), cx, base_y)), adv)
        elif m in low:
            out[ch] = (shp.union(translate(unary_union(low[m]), x1 - 90 if m == '\u0328' else cx, 0)), adv)
    sl = lambda w: P([(-w, -60), (-w, -60 + z * .95), (w, 60 + z * .95), (w, 60)])
    shp, adv = G['L']; out['Ł'] = (shp.union(translate(sl(150), shp.bounds[0] + F.V / 2 + 20, 330)), adv)
    shp, adv = G['l']; out['ł'] = (shp.union(translate(sl(125), shp.bounds[0] + F.V / 2, 340)), adv)
    for k, g, h in (('Ø', 'O', CAP), ('ø', 'o', XH)):
        shp, adv = G[g]; x0, _, x1, _ = shp.bounds; t = z * .8; out[k] = (shp.union(P([(x0 - 20, -40), (x0 - 20 + t, -40), (x1 + 20, h + 40), (x1 + 20 - t, h + 40)])), adv)
    for k, g, yy in (('Đ', 'D', 330), ('Ð', 'D', 330), ('đ', 'd', 590), ('ħ', 'h', 590)):
        shp, adv = G[g]; x = shp.bounds[0] if g != 'd' else shp.bounds[2] - 200; out[k] = (shp.union(box(x - 70, yy, x + 260, yy + z)), adv)
    for k, a, b in (('Æ', 'A', 'E'), ('Œ', 'O', 'E')):
        A, E = G[a], G[b]; dx = A[0].bounds[2] - F.V - E[0].bounds[0]; out[k] = (A[0].union(translate(E[0], dx, 0)), E[1] + dx)
    for k, a in (('æ', 'a'), ('œ', 'o')):
        A, E = G[a], G['e']; dx = A[0].bounds[2] - F.V * .93 - E[0].bounds[0]; out[k] = (A[0].union(translate(E[0], dx, 0)), E[1] + dx)
    F.k = .93; v2, z2 = F.V * F.k, F.H * F.k; w = 540; L, R = v2 / 2, w - v2 / 2; T = ASC - z2 / 2; c = F.c * .8
    u = R - 40; m = 400; out['ß'] = (translate(F.st((L, 0), (L, T), (u - c, T), (u, T - c), (u, m)).union(F.st((w * .42, m), (R - c, m), (R, m - c), (R, z2 / 2), (w * .42, z2 / 2))), F.side, 0), w + 2 * F.side); F.k = 1
    return out


def name_of(ch):
    if ch in PUNCT:
        return PUNCT[ch]
    if ch in DIG:
        return DIG[ch]
    if ch in CYR:
        return CYR[ch]
    if ch in LOW:
        return LOW[ch]
    if ch.upper() in CYR and ch != ch.upper():
        return CYR[ch.upper()] + '.sc'
    return ch


def build(F, family, style, weight):
    G = draw(F, F); acc = accents(F, G)
    cmap, glyphs, order = {}, {'.notdef': (Polygon([(60, 0), (440, 0), (440, 700), (60, 700)]).difference(box(120, 60, 380, 640)), 500), 'space': (Polygon(), round(250 + F.side * .4))}, ['.notdef', 'space']
    if F.tear:          # one tear through every letter and figure at the same height, and what is under it pushed along
        def torn(sh):
            up, lo = sh.intersection(box(-500, 172, 3000, 1500)), sh.intersection(box(-500, -600, 3000, 154)); return up.union(translate(lo, F.tear, 0))
        marks = set(PUNCT.values()) - {'ampersand', 'at', 'dollar', 'Euro', 'sterling'}
        G = {n: ((torn(sh), a) if n not in marks and not n.startswith('u') or n in ('u', 'u.sc') else (sh, a)) for n, (sh, a) in G.items()}; acc = {n: (torn(sh), a) for n, (sh, a) in acc.items()}
    gname = lambda n: n if n.replace('.', '').isalnum() and n.isascii() else 'uni%04X' % ord(n)

    def add(n, sh):
        if n not in glyphs:
            glyphs[n] = sh; order.append(n)
    chars = [chr(c) for c in range(0x21, 0x7F)] + list(PUNCT) + list(CYR) + [c.lower() for c in CYR] + ['І', 'і']
    for ch in chars:
        g = {'І': 'I', 'і': 'i'}.get(ch) or name_of(ch)
        if g in G:
            add(gname(g), G[g]); cmap[ord(ch)] = gname(g)
        elif ch not in '`':
            print('missing', ch, g)
    for ch, sh in acc.items():
        add(gname(ch), sh); cmap[ord(ch)] = gname(ch)
    for ch in '读图析造动人':
        n = 'u%04X' % ord(ch); add(n, G[n]); cmap[ord(ch)] = n
    cmap[0x20] = cmap[0xA0] = cmap[0x2009] = cmap[0x202F] = 'space'; cmap[0x60] = 'quoteleft'
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap)
    tt, hm = {}, {}
    for n in order:
        shp, adv = glyphs[n]; pen = TTGlyphPen(None)
        polys = [] if shp.is_empty else list(shp.geoms) if hasattr(shp, 'geoms') else [shp]
        for p in polys:
            if p.geom_type != 'Polygon' or p.area < 60:
                continue
            p = p.simplify(0.8)
            for ring, cw in [(p.exterior, True)] + [(r, False) for r in p.interiors]:
                pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]; pts = [q for i, q in enumerate(pts) if q != pts[i - 1]]
                if len(pts) < 3:
                    continue
                ar = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
                if (ar < 0) != cw:
                    pts.reverse()
                pen.moveTo(pts[0]); [pen.lineTo(q) for q in pts[1:]]; pen.closePath()
        tt[n] = pen.glyph(); hm[n] = (round(adv), 0)
    fb.setupGlyf(tt); g = fb.font['glyf']
    fb.setupHorizontalMetrics({n: (hm[n][0], g[n].xMin if hasattr(g[n], 'xMin') else 0) for n in order})
    fb.setupHorizontalHeader(ascent=920, descent=-250)
    fb.setupNameTable({'familyName': family, 'styleName': style, 'uniqueFontIdentifier': f'{family} {style} 1.0', 'fullName': f'{family} {style}', 'psName': f'{family.replace(" ", "")}-{style}', 'version': 'Version 1.000',
                       'copyright': 'Drawn for the Technical Invariance Authority, 2026. Free to use, change and share.'})
    fb.setupOS2(sTypoAscender=920, sTypoDescender=-250, sTypoLineGap=0, usWinAscent=1000, usWinDescent=260, sxHeight=XH, sCapHeight=CAP, usWeightClass=weight, fsType=0); fb.setupPost()
    K = {('T', 'P', 'F', 'Ge', 'V', 'Y'): (('a', 'c', 'e', 'o', 'g', 'q', 's', 'd', 'u', 'r', 'n', 'm', 'p', 'z', 'x', 'v', 'w', 'y'), -40), ('T', 'F', 'P', 'V', 'Y', 'Ge', 'r', 'f', 'v', 'y'): (('period', 'comma', 'ellipsis'), -70),
         ('L',): (('T', 'V', 'Y', 'quoteright', 'quotedblright'), -80), ('A',): (('V', 'T', 'Y'), -20), ('T', 'V'): (('A',), -34), ('r', 'f'): (('a', 'o', 'e', 'd', 'g', 'c', 'q'), -8)}
    fea = 'languagesystem DFLT dflt; languagesystem latn dflt; languagesystem cyrl dflt; feature kern {\n' + ''.join(f'  enum pos [{" ".join(a)}] [{" ".join(b)}] {k};\n' for (a, (b, k)) in K.items()) + '} kern;'
    pairs = {}
    for a, (b, k) in K.items():
        for x in a:
            for y in b:
                pairs.setdefault((x, y), k)
    fea = 'languagesystem DFLT dflt; languagesystem latn dflt; languagesystem cyrl dflt; feature kern {\n' + ''.join(f'  pos {x} {y} {k};\n' for (x, y), k in pairs.items()) + '} kern;'
    addOpenTypeFeaturesFromString(fb.font, fea)
    p = OUT / f'TIASektor-{style}'
    fb.save(f'{p}.ttf'); fb.font.flavor = 'woff2'; fb.font.save(f'{p}.woff2')
    print(p.name, len(order), 'glyphs', Path(f'{p}.woff2').stat().st_size, 'bytes')


if __name__ == '__main__':
    build(Cut('Wide', V=150, H=118, c=112, slit=0, side=40, slant=0, narrow=1.06, oct=112), 'TIA Sektor', 'Wide', 800)
