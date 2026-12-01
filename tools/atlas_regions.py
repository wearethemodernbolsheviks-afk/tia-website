"""Builds assets/atlas_regions.json: for each territory in content/atlas.json "regions", a fine grid of dots inside it
and the indices of the coarse land dots (assets/atlas_land.json) it covers.
Country shapes: Natural Earth 1:110m admin-0 countries (public domain), trimmed to the countries used, in content/ne_atlas_countries.json.
Run after editing the regions:  python3 tools/atlas_regions.py [path/to/ne_110m_admin_0_countries.geojson]"""
import json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / 'content/atlas.json').read_text(encoding='utf-8'))
need = sorted({p[0] for r in d['regions'] for p in r['parts']})
trim = ROOT / 'content/ne_atlas_countries.json'
if len(sys.argv) > 1:
    g = json.load(open(sys.argv[1]))
    shapes = {}
    for f in g['features']:
        a = f['properties']['ADM0_A3']
        if a in need:
            geo = f['geometry']
            shapes[a] = [[[[round(x, 3), round(y, 3)] for x, y in ring] for ring in poly]
                         for poly in (geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']])]
    trim.write_text(json.dumps(shapes, separators=(',', ':')), encoding='utf-8')
shapes = json.loads(trim.read_text(encoding='utf-8'))
missing = [c for c in need if c not in shapes]
if missing:
    print('  regions: no shape for', missing)


def inring(x, y, r):
    c = False
    j = len(r) - 1
    for i in range(len(r)):
        xi, yi = r[i]; xj, yj = r[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def inside(iso, x, y):
    return any(inring(x, y, p[0]) and not any(inring(x, y, h) for h in p[1:]) for p in shapes.get(iso, []))


def ok(clip, x, y):
    return eval(clip, {}, {'x': x, 'y': y}) if clip else True


land = json.loads((ROOT / 'assets/atlas_land.json').read_text())
iso = json.loads((ROOT / 'content/atlas_land_iso.json').read_text())
STEP = 0.7
out = []
for r in d['regions']:
    parts = []
    for p in r['parts']:
        c, y0, y1 = p[:3]
        clip = p[3] if len(p) > 3 else None
        pts = []
        for poly in shapes.get(c, []):
            xs = [q[0] for q in poly[0]]; ys = [q[1] for q in poly[0]]
            lat = math.floor(min(ys) / STEP) * STEP
            while lat <= max(ys):
                dx = STEP / max(0.25, math.cos(math.radians(lat)))
                off = (round(lat / STEP) % 2) * dx / 2
                lon = math.floor(min(xs) / dx) * dx + off
                while lon <= max(xs):
                    if inring(lon, lat, poly[0]) and not any(inring(lon, lat, h) for h in poly[1:]) and ok(clip, lon, lat):
                        pts.append([round(lon, 2), round(lat, 2)])
                    lon += dx
                lat += STEP
        if not pts:   # too small for the grid: one dot at the middle of its largest shape
            poly = max(shapes.get(c, [[[[0, 0]]]]), key=lambda q: len(q[0]))
            pts = [[round(sum(q[0] for q in poly[0]) / len(poly[0]), 2), round(sum(q[1] for q in poly[0]) / len(poly[0]), 2)]]
        base = [i for i, (x, y) in enumerate(land) if iso[i] == c and ok(clip, x, y)]
        parts.append({'y0': y0, 'y1': y1, 'p': pts, 'b': base})
    lab = max(parts, key=lambda q: len(q['p']))['p']
    cx = sum(q[0] for q in lab) / len(lab); cy = sum(q[1] for q in lab) / len(lab)
    out.append({'id': r['id'], 'n': r['n'], 'c': r['c'], 'd': r['d'], 'y0': min(q['y0'] for q in parts), 'y1': max(q['y1'] for q in parts),
                'lon': round(cx, 2), 'lat': round(cy, 2), 'parts': parts})
(ROOT / 'assets/atlas_regions.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print('  regions:', len(out), 'territories,', sum(len(q['p']) for r in out for q in r['parts']), 'dots')
