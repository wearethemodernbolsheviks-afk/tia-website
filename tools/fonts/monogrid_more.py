"""The rest of Monogrid: accents, dashes, curly quotes, arrows, fractions and the like, drawn on the same grid as the letters
(cells of 100, five across, seven above the line and two below), and added to assets/fonts/Monogrid.ttf and .woff.

A cell is '#' (solid), '.' (empty), or half solid: '7' top left, '9' top right, '3' bottom right, '1' bottom left.

    python3 tools/fonts/monogrid_more.py"""
import unicodedata
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from shapely.affinity import rotate, scale, translate
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

OUT = Path(__file__).resolve().parent.parent.parent / 'assets' / 'fonts'
U, X0, ADV = 100, 25, 550
CORNERS = {'#': 'abcd', '7': 'abd', '9': 'abc', '3': 'bcd', '1': 'acd'}      # a top left, b top right, c bottom right, d bottom left


def grid(rows, top=700):
    out = []
    for r, row in enumerate(rows):
        for c, k in enumerate(row):
            if k in CORNERS:
                x, y = X0 + c * U, top - r * U
                p = {'a': (x, y), 'b': (x + U, y), 'c': (x + U, y - U), 'd': (x, y - U)}
                out.append(Polygon([p[q] for q in CORNERS[k]]))
    return unary_union(out)


def main():
    f = TTFont(OUT / 'Monogrid.ttf'); cm = f.getBestCmap(); gs = f.getGlyphSet(); glyf, hmtx = f['glyf'], f['hmtx']

    def shape(ch):
        pen = DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(pen); g, cur = Polygon(), []
        for op, a in pen.value:
            if op == 'moveTo':
                cur = [a[0]]
            elif op == 'lineTo':
                cur.append(a[0])
            elif op in ('closePath', 'endPath') and len(cur) > 2:
                g = g.symmetric_difference(Polygon(cur).buffer(0))
        return g
    P = Polygon; new = {}
    MARK = {'\u0301': ['..37.'], '\u0300': ['.91..'], '\u0302': ['.3#1.'], '\u030c': ['.9#7.'], '\u0308': ['.#.#.'], '\u0307': ['..#..'], '\u0304': ['.###.'], '\u0303': ['3###7'], '\u0306': ['9###7'], '\u030b': ['37.37']}
    BELOW = {'\u0327': ['..#1.', '.9#7.'], '\u0328': ['..3..', '..9#.'], '\u0326': ['..#..', '..7..']}
    ring = box(175, 0, 375, 180).difference(box(235, 60, 315, 120))
    dotless = {'i': grid(['', '', '.9#..', '..#..', '..#..', '..#..', '.3#1.']), 'j': None}
    base = dict((c, shape(c)) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-/?!<>')
    for cp in list(range(0xC0, 0x180)) + [0x218, 0x219, 0x21A, 0x21B]:
        ch = chr(cp); d = unicodedata.normalize('NFD', ch)
        if len(d) != 2 or d[0] not in base or (d[0] == 'j'):
            continue
        b, m = d; g = dotless['i'] if b == 'i' else base[b]; up = b.isupper(); tall = b in 'bdfhklt'
        if m in MARK:
            if m == '\u030c' and b in 'dtlL':
                new[ch] = (g.union(translate(P([(0, 700), (70, 700), (70, 620), (0, 540)]), 490 if b in 'dl' else 440, 0)), ADV); continue
            new[ch] = (g.union(grid(MARK[m], 900 if up or tall else 700)), ADV)
        elif m == '\u030a':
            new[ch] = (g.union(translate(ring, 0, 740 if up else 545)), ADV)
        elif m in BELOW:
            new[ch] = (g.union(grid(BELOW[m], 0)), ADV)
    put = lambda ch, g, w=ADV: new.__setitem__(ch, (g if not isinstance(g, list) else grid(g), w))
    put('ı', dotless['i'])
    put('ß', ['3##1.', '#..#.', '#..7.', '#.##1', '#...#', '#...#', '#.##7']); put('ẞ', ['3###1', '#...#', '#..37', '#.##1', '#...#', '#...#', '#.##7'])
    for ch, a, b in ('æ', 'a', 'e'), ('œ', 'o', 'e'), ('Æ', 'A', 'E'), ('Œ', 'O', 'E'):
        put(ch, base[a].union(translate(base[b], 400, 0)), 950)
    slash = lambda h: P([(0, -50), (110, -50), (ADV, h + 50), (ADV - 110, h + 50)])
    put('ø', base['o'].union(slash(500).intersection(box(0, -60, 550, 560)))); put('Ø', base['O'].union(slash(700)))
    put('ł', base['l'].union(P([(75, 270), (75, 370), (425, 500), (425, 400)]))); put('Ł', base['L'].union(P([(-20, 250), (-20, 350), (330, 480), (330, 380)])))
    put('đ', base['d'].union(box(275, 560, 570, 640))); put('Đ', base['D'].union(box(-20, 310, 275, 400))); put('Ð', base['D'].union(box(-20, 310, 275, 400))); put('ð', ['.91#.', '..9#1', '3###1', '#...#', '#...#', '#...#', '9###7']); put('þ', ['#....', '#....', '####1', '#...#', '#...#', '#...#', '####7', '#....', '#....']); put('Þ', ['#....', '####1', '#...#', '#...#', '####7', '#....', '#....'])
    # dashes, quotes, dots
    for ch in '\u2010\u2011\u00ad':
        put(ch, base['-'])
    put('–', box(50, 300, 500, 400)); put('—', box(0, 300, 550, 400), 550); put('―', box(0, 300, 550, 400)); put('−', ['', '', '', '#####'])
    put('’', ['..#..', '..7..']); put('‘', ['..3..', '..#..']); put('”', ['.#.#.', '.7.7.']); put('“', ['.3.3.', '.#.#.']); put('‚', [''] * 6 + ['..#..', '..7..']); put('„', [''] * 6 + ['.#.#.', '.7.7.'])
    put('′', ['..#..', '..7..']); put('″', ['.#.#.', '.7.7.']); put('´', ['..37.']); put('`', ['.91..']); put('¨', ['.#.#.']); put('¸', [''] * 7 + ['..#1.', '.9#7.'])
    put('·', ['', '', '', '..#..']); put('•', ['', '', '.3#1.', '.###.', '.9#7.']); put('…', [''] * 6 + ['#.#.#']); put('|', ['..#..'] * 9); put('¦', ['..#..'] * 4 + [''] + ['..#..'] * 4)
    put('~', ['', '', '', '3#1.3', '7.9#7']); put('^', ['.3#1.', '37.91']); put('°', box(175, 480, 375, 700).difference(box(245, 550, 305, 630)))
    ch1 = lambda x, s=1: P([(x, 300), (x + 150, 480), (x + 270, 480), (x + 120, 300), (x + 270, 120), (x + 150, 120)])
    fl = lambda g: scale(g, -1, 1, origin=(ADV / 2, 0))
    put('‹', ch1(140)); put('«', ch1(40).union(ch1(235))); put('›', fl(ch1(140))); put('»', fl(ch1(40).union(ch1(235))))
    put('£', ['.3##1', '.#..9', '.#...', '####.', '.#...', '.#...', '#####']); put('€', ['..###', '.37..', '####.', '.#...', '####.', '.91..', '..###']); put('¥', ['#...#', '#...#', '91.37', '#####', '..#..', '#####', '..#..']); put('¢', ['..#..', '3###1', '#.#.9', '#.#..', '#.#.3', '9###7', '..#..'])
    put('§', ['3###1', '#....', '9###1', '#...#', '9###1', '....#', '9###7']); put('¶', ['3####', '##.##'.replace('##.##', '###.#'), '9##.#', '..#.#', '..#.#', '..#.#', '..#.#']); put('†', ['..#..', '..#..', '#####', '..#..', '..#..', '..#..', '..#..']); put('‡', ['..#..', '#####', '..#..', '..#..', '..#..', '#####', '..#..'])
    put('¿', rotate(base['?'], 180, origin=(275, 250))); put('¡', rotate(base['!'], 180, origin=(275, 250)))
    # arithmetic
    bar = P([(-45, -230), (45, -230), (45, 230), (-45, 230)]); X = unary_union([rotate(bar, 45, origin=(0, 0)), rotate(bar, -45, origin=(0, 0))])
    put('×', translate(X, 275, 330)); put('÷', ['', '..#..', '', '#####', '', '..#..']); put('≈', unary_union([grid(['', '', '3#1.3', '7.9#7']), grid(['', '', '', '', '', '3#1.3', '7.9#7'], 750)])); put('±', ['', '..#..', '..#..', '#####', '..#..', '..#..', '#####'])
    eq = grid(['', '', '#####', '', '#####']); put('≠', eq.union(P([(130, 80), (230, 80), (420, 620), (320, 620)]))); put('≤', translate(base['<'], 0, 80).union(box(25, -20, 525, 70))); put('≥', translate(base['>'], 0, 80).union(box(25, -20, 525, 70)))
    put('√', P([(0, 330), (110, 330), (200, 130), (330, 700), (550, 700), (550, 610), (410, 610), (260, 0), (150, 0), (50, 230), (0, 230)]))
    small = lambda c, x, y: translate(scale(base[c], .5, .5, origin=(0, 0)), x, y)
    for i, (a, b) in enumerate(zip('0123456789', '₀₁₂₃₄₅₆₇₈₉')):
        put(b, small(a, 140, -120))
    for a, b in zip('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'):
        put(b, small(a, 140, 350))
    fr = P([(180, 0), (260, 0), (590, 700), (510, 700)])
    for ch, a, b in ('½', '1', '2'), ('¼', '1', '4'), ('¾', '3', '4'), ('⅓', '1', '3'), ('⅔', '2', '3'), ('⅛', '1', '8'):
        put(ch, unary_union([small(a, -10, 350), fr, small(b, 480, 0)]), 770)
    # arrows and signs
    head = P([(550, 350), (330, 570), (330, 450), (400, 380), (400, 320), (330, 250), (330, 130)]); shaft = box(25, 300, 450, 400); right = unary_union([shaft, P([(550, 350), (310, 590), (240, 520), (410, 350), (240, 180), (310, 110)])])
    put('→', right); put('←', fl(right)); up = rotate(right, 90, origin=(287, 350)); put('↑', translate(up, -12, 0)); put('↓', scale(translate(up, -12, 0), 1, -1, origin=(0, 350)))
    ne = unary_union([P([(125, 600), (525, 600), (525, 200), (425, 200), (425, 500), (125, 500)]), P([(25, 170), (95, 100), (490, 495), (420, 565)])]); put('↗', ne); put('↘', scale(ne, 1, -1, origin=(0, 350))); put('↙', rotate(ne, 180, origin=(275, 350))); put('↖', fl(ne)); put('↔', right.union(fl(right)))
    tri = P([(60, 60), (60, 640), (490, 350)]); put('▶', tri); put('►', tri); put('◀', fl(tri)); put('◄', fl(tri)); d = P([(25, 520), (525, 520), (275, 180)]); put('▼', d); put('▾', d); put('▲', scale(d, 1, -1, origin=(0, 350))); put('▴', scale(d, 1, -1, origin=(0, 350)))
    put('■', box(75, 150, 475, 550)); put('□', box(75, 150, 475, 550).difference(box(155, 230, 395, 470))); put('●', ['', '.3#1.', '3###1', '#####', '9###7', '.9#7.']); put('◆', P([(275, 620), (545, 350), (275, 80), (5, 350)])); put('✓', P([(0, 330), (75, 405), (200, 280), (475, 555), (550, 480), (200, 130)])); put('✕', translate(scale(X, 1.15, 1.15, origin=(0, 0)), 275, 350)); put('©', ['3###1', '#...#', '#.##9'[:4] + '#', '#.#.#', '#.###'[:4] + '#', '#...#', '9###7'])

    order = f.getGlyphOrder()
    for ch, (g, w) in new.items():
        pen = TTGlyphPen(None)
        for p in ([] if g.is_empty else list(g.geoms) if hasattr(g, 'geoms') else [g]):
            if p.geom_type != 'Polygon' or p.area < 20:
                continue
            for r, cw in [(p.exterior, True)] + [(r, False) for r in p.interiors]:
                pts = [(round(x), round(y)) for x, y in r.simplify(.5).coords[:-1]]
                if (sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) < 0) != cw:
                    pts.reverse()
                pen.moveTo(pts[0]); [pen.lineTo(q) for q in pts[1:]]; pen.closePath()
        n = 'uni%04X' % ord(ch)
        if n not in order:
            order.append(n)
        glyf.glyphs[n] = pen.glyph(); glyf.glyphs[n].recalcBounds(glyf); hmtx.metrics[n] = (round(w), getattr(glyf.glyphs[n], 'xMin', 0))
        for t in f['cmap'].tables:
            if t.isUnicode():
                t.cmap[ord(ch)] = n
    for t in f['cmap'].tables:
        if t.isUnicode():
            for cp in (0xA0, 0x2002, 0x2003, 0x2009, 0x200A, 0x202F):
                t.cmap[cp] = cm[0x20]
    f.setGlyphOrder(order); glyf.glyphOrder = order; f['maxp'].numGlyphs = len(order); f['OS/2'].usLastCharIndex = 0x2FFF
    if 'post' in f:
        f['post'].formatType = 3.0
    f.save(OUT / 'Monogrid.ttf'); f.flavor = 'woff'; f.save(OUT / 'Monogrid.woff')
    print(len(new), 'added', len(f.getBestCmap()), 'characters', (OUT / 'Monogrid.woff').stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
