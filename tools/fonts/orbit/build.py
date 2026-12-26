import os, sys, math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from orbit import G, PLAIN, Pen, CAP
OUT = 'out'; os.makedirs(OUT + '/web', exist_ok=True); FAM = 'Invariance Orbit'
order, cmap, draw, seen = ['.notdef'], {}, {'.notdef': lambda p: (setattr(p, 'adv', 600), p.S((90, 40), (510, 40), (510, 660), (90, 660), closed=True))}, {}
for c in sorted(G, key=ord):
    f = G[c]
    if id(f) not in seen: n = UV2AGL.get(ord(c)) or 'uni%04X' % ord(c); seen[id(f)] = n; draw[n] = f; order.append(n)
    cmap[ord(c)] = seen[id(f)]
for k, f in PLAIN.items(): draw[k + '.ss01'] = f; order.append(k + '.ss01')
def outline(n, wt):
    p = Pen(wt); draw[n](p)
    if p.c: p.move(17, 0); p.adv += 34        # set a little open
    return p
def glyph(p):
    pen = TTGlyphPen(None)
    for r in p.c:
        r = [((round(x), round(y)), o) for x, y, o in r]; pen.moveTo(r[0][0]); off = []
        for q, o in r[1:]:
            if not o: off.append(q); continue
            pen.qCurveTo(*off, q) if off else pen.lineTo(q); off = []
        if off: pen.qCurveTo(*off, r[0][0])
        pen.closePath()
    g = pen.glyph(dropImpliedOnCurves=False)
    if p.c: g.flags[0] |= 0x40
    return g
# ---- spacing between pairs: measured on the regular weight, the white between two letters is brought to the same amount
def flat(p):
    out = []
    for r in p.c:
        pts = []; n = len(r)
        for i, (x, y, o) in enumerate(r):
            if o: pts.append((x, y))
            else:
                a, b = r[i - 1], r[(i + 1) % n]; pts += [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * x + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * y + t * t * b[1]) for t in (.25, .5, .75)]
        out.append(pts)
    return out
YS = range(10, 700, 20)
def profile(n):
    p = outline(n, 400); L, R = [], []
    for y in YS:
        xs = []
        for r in flat(p):
            for i in range(len(r)):
                a, b = r[i - 1], r[i]
                if (a[1] <= y) != (b[1] <= y): xs.append(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
        L.append(min(xs) if xs else 999); R.append(p.adv - max(xs) if xs else 999)
    return L, R
def kerning():
    base = 'ABCDEFGHIJKLMNOPQRSTUVWXYZАБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯΓΔΘΛΞΠΣΦΨΩ0123456789'; ns = list(dict.fromkeys(cmap[ord(c)] for c in base if ord(c) in cmap)); pr = {n: profile(n) for n in ns}; out = []
    def white(a, b): g = [min(x, 170) + min(y, 170) for x, y in zip(pr[a][1], pr[b][0])]; return sum(g) / len(g), min(x + y for x, y in zip(pr[a][1], pr[b][0]))
    want = white(cmap[ord('H')], cmap[ord('H')])[0] * .96
    for a in ns:
        for b in ns:
            av, mn = white(a, b); k = max(-(mn - 118), min(24, (want - av) * .82), -210)
            if k <= -12 or k >= 12: out.append((a, b, round(k)))
    for a in ns:      # full stops and commas tuck under open letters
        t = pr[a][1]; low = min(t[:8])
        if low > 150: out += [(a, cmap[ord(c)], -round(min(150, low - 90))) for c in '.,']
    # accented letters follow the letter they are made from
    import unicodedata as UD
    kids = {}
    for c, n in cmap.items():
        d = UD.normalize('NFD', chr(c))
        if len(d) == 2 and ord(d[0]) in cmap and cmap[ord(d[0])] != n: kids.setdefault(cmap[ord(d[0])], set()).add(n)
    groups = lambda n: '[' + ' '.join([n, *sorted(kids.get(n, ()))]) + ']'
    return 'feature kern {\n' + '\n'.join(f'  enum pos {groups(a)} {groups(b)} {k};' if (a in kids or b in kids) else f'  pos {a} {b} {k};' for a, b, k in out) + '\n} kern;\n', len(out)
KERN, NK = kerning()
FEA = 'languagesystem DFLT dflt; languagesystem latn dflt; languagesystem cyrl dflt; languagesystem grek dflt;\nfeature ss01 { featureNames { name "Plain O and A"; }; sub O by O.ss01; sub A by A.ss01; } ss01;\n' + KERN
def font(wt, style, ribbi=True, merge=True, path=None):
    ps = {n: outline(n, wt) for n in order}; fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf({n: glyph(p) for n, p in ps.items()}); gl = fb.font['glyf']
    fb.setupHorizontalMetrics({n: (round(p.adv), getattr(gl[n], 'xMin', 0) or 0) for n, p in ps.items()}); fb.setupHorizontalHeader(ascent=850, descent=-350, lineGap=0)
    psn = f'InvarianceOrbit-{style}'; nm = dict(copyright='Copyright 2026 Technical Invariance Authority', familyName=FAM if ribbi else f'{FAM} {style}', styleName=style if ribbi else 'Regular', uniqueFontIdentifier=f'1.000;TIA;{psn}', fullName=f'{FAM} {style}', version='Version 1.000', psName=psn, manufacturer='Technical Invariance Authority', designer='Technical Invariance Authority', vendorURL='https://invariancetech.info')
    if not ribbi: nm |= dict(typographicFamily=FAM, typographicSubfamily=style)
    fb.setupNameTable(nm, mac=False); hi = max(getattr(gl[n], 'yMax', 0) or 0 for n in order); lo = min(getattr(gl[n], 'yMin', 0) or 0 for n in order); bold = style == 'Bold'
    fb.setupOS2(version=4, sTypoAscender=850, sTypoDescender=-350, sTypoLineGap=0, usWinAscent=max(850, hi), usWinDescent=max(350, -lo), sxHeight=CAP, sCapHeight=CAP, usWeightClass=wt, achVendID='TIA ', fsType=0, fsSelection=(0x20 if bold else 0x40) | 0x80)
    o = fb.font['OS/2']; o.recalcUnicodeRanges(fb.font); o.recalcCodePageRanges(fb.font); o.recalcAvgCharWidth(fb.font); fb.setupPost(underlinePosition=-120, underlineThickness=60); fb.font['head'].macStyle = int(bold)
    ga = newTable('gasp'); ga.gaspRange = {0xFFFF: 0x000A}; ga.version = 1; fb.font['gasp'] = ga
    if merge: removeOverlaps(fb.font)
    addOpenTypeFeaturesFromString(fb.font, FEA)
    if path: fb.font.save(path)
    return fb.font
if __name__ == '__main__':
    from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
    from fontTools import varLib; from fontTools.otlLib.builder import buildStatTable
    WT = [('Thin', 100), ('Light', 300), ('Regular', 400), ('Medium', 500), ('Bold', 700), ('Black', 900)]
    for s, w in WT: font(w, s, s in ('Regular', 'Bold'), True, f'{OUT}/InvarianceOrbit-{s}.ttf')
    ds = DesignSpaceDocument(); a = AxisDescriptor(); a.name, a.tag, a.minimum, a.default, a.maximum = 'Weight', 'wght', 100, 400, 900; ds.addAxis(a)
    for s, w in (('Thin', 100), ('Regular', 400), ('Black', 900)): d = SourceDescriptor(); d.font = font(w, 'Regular', merge=False); d.location = {'Weight': w}; d.name = s; d.familyName = FAM; d.styleName = s; ds.addSource(d)
    for s, w in WT: i = InstanceDescriptor(); i.familyName, i.styleName, i.location, i.postScriptFontName = FAM, s, {'Weight': w}, f'InvarianceOrbit-{s}'; ds.addInstance(i)
    v, _, _ = varLib.build(ds); buildStatTable(v, [dict(tag='wght', name='Weight', values=[dict(value=w, name=s, flags=2 if w == 400 else 0) for s, w in WT])]); v['name'].setName('InvarianceOrbit', 25, 3, 1, 0x409)
    for n in order:
        q = v['glyf'][n]
        if q.numberOfContours > 0: q.flags[0] |= 0x40
    v.save(f'{OUT}/InvarianceOrbit-Variable.ttf')
    for f in sorted(os.listdir(OUT)):
        if f.endswith('.ttf'): t = TTFont(f'{OUT}/{f}'); t.flavor = 'woff2'; t.save(f'{OUT}/web/{f[:-4]}.woff2'); print(f, os.path.getsize(f'{OUT}/web/{f[:-4]}.woff2'), len(t.getGlyphOrder()), len(t.getBestCmap()))
    print(NK, 'pairs')
