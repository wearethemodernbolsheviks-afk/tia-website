"""Base maps for the uprising pages: land and sea, lakes, rivers and built-up areas around the places in each story.
No political borders, since today's would be wrong for 1871-1920. From Natural Earth 10m (public domain).
Run by hand: python3 tools/build_uprising_maps.py <folder with the Natural Earth geojson files>
Writes content/uprising_maps.json, which build_archive.py draws under each map."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NE = Path(sys.argv[1])
ups = json.loads((ROOT / 'content' / 'uprisings.json').read_text(encoding='utf-8'))


def box_for(u):
    """The places' extent, widened generously so the drawn map always fills the frame."""
    pl = u['places'].values()
    la = [p[1] for p in pl]; lo = [p[2] for p in pl]
    dla = max(max(la) - min(la), 0.04); dlo = max(max(lo) - min(lo), 0.06)
    return min(lo) - dlo * 0.9, min(la) - dla * 1.4, max(lo) + dlo * 0.9, max(la) + dla * 1.4


def clip_poly(ring, b):
    """Sutherland-Hodgman against the box."""
    x0, y0, x1, y1 = b
    def cut(pts, inside, inter):
        out = []
        for i, p in enumerate(pts):
            q = pts[i - 1]
            if inside(p):
                if not inside(q):
                    out.append(inter(q, p))
                out.append(p)
            elif inside(q):
                out.append(inter(q, p))
        return out
    def ix(xc):
        return lambda a, c: (xc, a[1] + (c[1] - a[1]) * (xc - a[0]) / ((c[0] - a[0]) or 1e-12))
    def iy(yc):
        return lambda a, c: (a[0] + (c[0] - a[0]) * (yc - a[1]) / ((c[1] - a[1]) or 1e-12), yc)
    pts = [tuple(p[:2]) for p in ring]
    for inside, inter in [(lambda p: p[0] >= x0, ix(x0)), (lambda p: p[0] <= x1, ix(x1)), (lambda p: p[1] >= y0, iy(y0)), (lambda p: p[1] <= y1, iy(y1))]:
        if not pts:
            break
        pts = cut(pts, inside, inter)
    return pts


def clip_line(line, b):
    """Keep the runs of a line that fall inside the box (plus one point either side, so rivers run off the edge)."""
    x0, y0, x1, y1 = b
    ins = [x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for p in line]
    runs, cur = [], []
    for i, p in enumerate(line):
        near = ins[i] or (i > 0 and ins[i - 1]) or (i + 1 < len(line) and ins[i + 1])
        if near:
            cur.append(tuple(p[:2]))
        elif cur:
            runs.append(cur); cur = []
    if cur:
        runs.append(cur)
    return [r for r in runs if len(r) > 1]


def rings(geom):
    if geom['type'] == 'Polygon':
        return geom['coordinates']
    if geom['type'] == 'MultiPolygon':
        return [r for poly in geom['coordinates'] for r in poly]
    return []


def lines(geom):
    if geom['type'] == 'LineString':
        return [geom['coordinates']]
    if geom['type'] == 'MultiLineString':
        return geom['coordinates']
    return []


def bb(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def hits(a, b):
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


def simplify(pts, tol):
    """Douglas-Peucker."""
    if len(pts) < 3:
        return pts
    if pts[0] == pts[-1] or ((pts[0][0] - pts[-1][0]) ** 2 + (pts[0][1] - pts[-1][1]) ** 2) < tol * tol:
        # a closed ring: split it at the point farthest from the start and simplify both halves
        far = max(range(len(pts)), key=lambda k: (pts[k][0] - pts[0][0]) ** 2 + (pts[k][1] - pts[0][1]) ** 2)
        if 0 < far < len(pts) - 1:
            return simplify(pts[:far + 1], tol)[:-1] + simplify(pts[far:], tol)
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        ax, ay = pts[i]; bx, by = pts[j]
        dx, dy = bx - ax, by - ay; L = (dx * dx + dy * dy) ** 0.5 or 1e-12
        far, fi = -1, -1
        for k in range(i + 1, j):
            d = abs(dy * (pts[k][0] - ax) - dx * (pts[k][1] - ay)) / L
            if d > far:
                far, fi = d, k
        if far > tol:
            keep[fi] = True; stack += [(i, fi), (fi, j)]
    return [p for p, k in zip(pts, keep) if k]


def area(pts):
    return abs(sum(pts[i - 1][0] * p[1] - p[0] * pts[i - 1][1] for i, p in enumerate(pts))) / 2


def load(n):
    return json.loads((NE / f'ne_10m_{n}.geojson').read_text(encoding='utf-8'))['features']


# the Neva through central Petrograd, traced by hand (lon, lat), approximate
TRACED = {'october-1917': [
    ('Neva', [[30.44, 59.925], [30.415, 59.94], [30.405, 59.952], [30.38, 59.955], [30.36, 59.952], [30.345, 59.951], [30.33, 59.948], [30.318, 59.944], [30.305, 59.941],
              [30.297, 59.937], [30.288, 59.933], [30.27, 59.929], [30.25, 59.924], [30.2, 59.918]]),
    ('Malaya Neva', [[30.305, 59.941], [30.3, 59.946], [30.292, 59.951], [30.278, 59.955], [30.25, 59.958], [30.2, 59.96]]),
    ('Bolshaya Nevka', [[30.338, 59.949], [30.335, 59.955], [30.33, 59.962], [30.31, 59.97], [30.28, 59.975], [30.2, 59.98]])]}

layers = {'land': load('admin_0_countries'), 'lakes': load('lakes'), 'urban': load('urban_areas'),
          'rivers': load('rivers_lake_centerlines') + load('rivers_europe')}
out = {}
for u in ups:
    b = box_for(u)
    span = max(b[2] - b[0], b[3] - b[1]); tol = span / 700; amin = (span / 120) ** 2
    nd = 4 if span < 1 else 3
    m = {}
    for name in ('land', 'lakes', 'urban'):
        polys = []
        for f in layers[name]:
            for r in rings(f['geometry']):
                if len(r) > 2 and hits(bb(r), b):
                    c = simplify(clip_poly(r, b), tol)
                    if len(c) > 2 and (name == 'land' or area(c) >= amin):
                        polys.append([[round(x, nd), round(y, nd)] for x, y in c])
        m[name] = polys
    rv, seen = [], set()
    for f in layers['rivers']:
        nm = f['properties'].get('name') or ''
        for ln in lines(f['geometry']):
            if hits(bb(ln), b):
                for run in clip_line(ln, b):
                    run = simplify(run, tol)
                    if span > 1 and sum(((run[i][0] - run[i - 1][0]) ** 2 + (run[i][1] - run[i - 1][1]) ** 2) ** 0.5 for i in range(1, len(run))) < span / 9:
                        continue
                    key = (round(run[0][0], 3), round(run[0][1], 3), len(run))
                    if key not in seen:
                        seen.add(key)
                        rv.append({'n': nm, 'p': [[round(x, nd), round(y, nd)] for x, y in run]})
    if u['slug'] in TRACED:   # Natural Earth's line is too coarse at this scale: use a hand-traced course instead
        rv = [{'n': n, 'p': p} for n, p in TRACED[u['slug']]]
    m['rivers'] = rv
    out[u['slug']] = m
    print(u['slug'], {k: len(v) for k, v in m.items()})
(ROOT / 'content' / 'uprising_maps.json').write_text(json.dumps(out, separators=(',', ':')), encoding='utf-8')
