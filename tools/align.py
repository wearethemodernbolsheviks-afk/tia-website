"""Paragraph alignment between a German original and an English translation, from the built reader pages.

Method: dynamic programming over the two paragraph sequences (after Gale and Church, 1993), allowing a paragraph to match one,
two or none on the other side. The cost of a match is how far the lengths disagree (in log ratio, after the overall length
ratio of the two texts) minus a bonus for shared anchors: numbers and names that survive translation unchanged.
The search runs in a band around the diagonal, so it stays fast on long books."""
import html
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def paragraphs(path, start=None, end=None):
    """[(pid, text)] for every paragraph and heading in a built reader page's <article class="text">; optionally only
    paragraphs from pid `start` up to (not including) pid `end`, to cut one work out of a collected volume."""
    t = (ROOT / path.strip('/') / 'index.html').read_text(encoding='utf-8')
    m = re.search(r'<article class="text"[^>]*>(.*?)</article>', t, re.S)
    if not m:
        return []
    out = []
    for pm in re.finditer(r'<(p|h[1-6])\b([^>]*)>(.*?)</\1>', m.group(1), re.S):
        idm = re.search(r'id="(p\d+)"', pm.group(2))
        txt = re.sub(r'<a class="pl"[^>]*>.*?</a>', '', pm.group(3), flags=re.S)
        txt = re.sub(r'(\d?)<sup[^>]*>\s*([^<]{1,40}?)\s*</sup>\s*/', lambda m: (m[1] + ' ' if m[1] else '') + m[2] + '/', txt)   # 1<sup>1</sup>/2 is a fraction, the other raised figures are notes
        txt = re.sub(r'<sup[^>]*>.*?</sup>', '', txt, flags=re.S)
        txt = html.unescape(re.sub(r'<[^>]+>', '', txt))
        txt = re.sub(r'\s+', ' ', txt).strip()
        if txt and idm:
            k = int(idm.group(1)[1:])
            if start and k < int(start[1:]):
                continue
            if end and k >= int(end[1:]):
                continue
            out.append((idm.group(1), txt))
    return out


NUM = re.compile(r'\b\d[\d.,]*\d\b|\b\d{2,}\b')
CAP = re.compile(r'\b[A-Z][a-zà-ÿ]{3,}\b')


def anchors(texts_en, texts_de):
    """Per paragraph: numbers, plus capitalised words that appear verbatim in both texts but are not ordinary German nouns
    (a word is kept only if it is rare in German, so 'Arbeit' goes and 'Ricardo' stays)."""
    from collections import Counter
    cen, cde = Counter(), Counter()
    for t in texts_en:
        cen.update(set(CAP.findall(t)))
    for t in texts_de:
        cde.update(set(CAP.findall(t)))
    names = {w for w in cen if w in cde and cde[w] <= max(40, len(texts_de) // 60) and cen[w] <= max(40, len(texts_en) // 60)}
    def a(t):
        s = {n.replace(',', '').replace('.', '') for n in NUM.findall(t)}
        s |= {w for w in CAP.findall(t) if w in names}
        return s
    return [a(t) for t in texts_en], [a(t) for t in texts_de]


def align(en, de, band=None):
    """en, de: [(pid, text)]. Returns [(en_indices, de_indices)] in reading order, every paragraph used once."""
    n, m = len(en), len(de)
    if not n or not m:
        return []
    le = [len(t) for _, t in en]
    ld = [len(t) for _, t in de]
    ratio = sum(le) / max(1, sum(ld))
    ae, ad = anchors([t for _, t in en], [t for _, t in de])
    B = band or (max(n, m) if n * m < 350000 else max(60, int(0.12 * max(n, m))))   # small works: search everywhere
    INF = float('inf')
    # cost of matching en[i0:i1] with de[j0:j1]
    def cost(i0, i1, j0, j1):
        a = sum(le[i0:i1]); b = sum(ld[j0:j1]) * ratio
        c = 2.2 * abs(math.log((a + 25) / (b + 25)))
        A = set().union(*ae[i0:i1]) if i1 > i0 else set()
        D = set().union(*ad[j0:j1]) if j1 > j0 else set()
        if A or D:
            inter = len(A & D)
            c -= 1.6 * inter / max(1, min(len(A), len(D))) if inter else 0
            if A and D and not inter:
                c += 0.6
        return c
    SKIP = 2.4
    D = {}   # (i, j) -> (cost, back)
    D[(0, 0)] = (0.0, None)
    def diag(i):
        return i * m / n
    for i in range(n + 1):
        c0 = int(diag(i)) - B; c1 = int(diag(i)) + B
        for j in range(max(0, c0), min(m, c1) + 1):
            if i == 0 and j == 0:
                continue
            best = (INF, None)
            for di, dj in ((1, 1), (1, 0), (0, 1), (2, 1), (1, 2), (2, 2)):
                pi, pj = i - di, j - dj
                if pi < 0 or pj < 0:
                    continue
                prev = D.get((pi, pj))
                if prev is None:
                    continue
                if di == 0 or dj == 0:
                    c = prev[0] + SKIP + 0.0004 * (le[pi] if di else ld[pj])
                else:
                    c = prev[0] + cost(pi, i, pj, j) + (0.25 if (di, dj) != (1, 1) else 0)
                if c < best[0]:
                    best = (c, (pi, pj))
            if best[1] is not None:
                D[(i, j)] = best
    if (n, m) not in D:
        return align(en, de, band=B * 2) if B < max(n, m) else []
    path = []
    cur = (n, m)
    while cur != (0, 0):
        prev = D[cur][1]
        path.append((list(range(prev[0], cur[0])), list(range(prev[1], cur[1]))))
        cur = prev
    path.reverse()
    return path


def quality(en, de, path):
    """Share of matched pairs whose anchors agree, among pairs that have anchors on both sides."""
    ae, ad = anchors([t for _, t in en], [t for _, t in de])
    both = agree = 0
    for I, J in path:
        if not I or not J:
            continue
        A = set().union(*(ae[i] for i in I)); Dd = set().union(*(ad[j] for j in J))
        if A and Dd:
            both += 1
            agree += bool(A & Dd)
    return agree / max(1, both), both


FOOT_EN = re.compile(r'^\[\d+[a-z]?\]|^\*\s|^\d+[a-z]?\.\s')
FOOT_DE = re.compile(r'^\(\d+[a-z]?\)|^\{\d+\}|^\*\s')


def align_work(en, de):
    """Align main text and footnotes as two streams (editions put notes in different places), then merge.
    Returns [(en_indices, de_indices)] with indices into the original lists."""
    me = [i for i, (_, t) in enumerate(en) if not FOOT_EN.match(t)]
    md = [j for j, (_, t) in enumerate(de) if not FOOT_DE.match(t)]
    fe = [i for i, (_, t) in enumerate(en) if FOOT_EN.match(t)]
    fd = [j for j, (_, t) in enumerate(de) if FOOT_DE.match(t)]
    out = []
    for E, Dd in ((me, md), (fe, fd)):
        if not E or not Dd:
            continue
        p = align([en[i] for i in E], [de[j] for j in Dd])
        out += [([E[i] for i in I], [Dd[j] for j in J]) for I, J in p]
    return out
