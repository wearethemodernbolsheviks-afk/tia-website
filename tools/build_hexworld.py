"""The hexagon world: a grid of hexagons over the Equal Earth projection, each tagged with the country it falls in.
The strike monitor and the chokepoints map draw the world from it. Natural Earth 10m countries (public domain).
Run by hand: python3 tools/build_hexworld.py <folder with ne_10m_admin_0_countries.geojson>
Writes assets/hexworld.json: {"r": hex radius, "c": [[x, y, "iso3"], ...]} in projected units (x from -XM to XM)."""
import json, math, sys
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parents[1]
NE = Path(sys.argv[1])
A1, A2, A3, A4, M = 1.340264, -0.081106, 0.000893, 0.003796, math.sqrt(3) / 2


def ee(lon, lat):
    l, p = math.radians(lon), math.radians(lat)
    th = math.asin(M * math.sin(p)); t2 = th * th; t6 = t2 ** 3
    return (l * math.cos(th) / (M * (A1 + 3 * A2 * t2 + t6 * (7 * A3 + 9 * A4 * t2))), th * (A1 + A2 * t2 + t6 * (A3 + A4 * t2)))


XM = ee(180, 0)[0]
Y0, Y1 = ee(0, -58)[1], ee(0, 84)[1]
COLS = 128                                   # hexagons across the world
dx = 2 * XM / COLS; r = dx / math.sqrt(3); dy = 1.5 * r

feats = json.loads((NE / 'ne_10m_admin_0_countries.geojson').read_text(encoding='utf-8'))['features']
shapes = []
for f in feats:
    pr = f['properties']
    iso = pr.get('ISO_A3') if pr.get('ISO_A3') not in (None, '-99') else pr.get('ADM0_A3')
    iso = (iso or '').lower()
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for poly in polys:
        ring = poly[0]
        pts = np.array([ee(x, max(-89.9, min(89.9, y))) for x, y in ring[::max(1, len(ring) // 1500)]])
        shapes.append((iso, MPath(pts), pts.min(0), pts.max(0), float(np.ptp(pts[:, 0]) * np.ptp(pts[:, 1]))))
shapes.sort(key=lambda s: s[4])              # small shapes first, so an enclave beats the country around it

cells, taken = [], set()
row = 0
y = Y0
while y <= Y1:
    x = -XM + (dx / 2 if row % 2 else 0)
    while x <= XM:
        for iso, path, lo, hi, _ in shapes:
            if lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and path.contains_point((x, y)):
                cells.append([round(x, 4), round(y, 4), iso]); taken.add((round(x, 4), round(y, 4)))
                break
        x += dx
    y += dy; row += 1

# every country the maps report on gets at least one cell, even an island too small for the grid
have = {c[2] for c in cells}
need = {}
W = json.loads((ROOT / 'assets' / 'strikes' / 'world.json').read_text(encoding='utf-8'))
for k, c in W['countries'].items():
    need[k] = (c['lo'], c['la'])
D = json.loads((ROOT / 'assets' / 'chokepoints' / 'data.json').read_text(encoding='utf-8'))
for k, c in D['countries'].items():
    if c[1] is not None:
        need.setdefault(k.lower(), (c[2], c[1]))
added = 0
for iso, (lo, la) in need.items():
    if iso in have:
        continue
    px, py = ee(lo, la)
    rw = round((py - Y0) / dy); cy = Y0 + rw * dy
    cx = -XM + (dx / 2 if rw % 2 else 0) + round((px - (-XM + (dx / 2 if rw % 2 else 0))) / dx) * dx
    cells.append([round(cx, 4), round(cy, 4), iso]); added += 1
(ROOT / 'assets' / 'hexworld.json').write_text(json.dumps({'r': round(r, 5), 'c': cells}, separators=(',', ':')), encoding='utf-8')
print(len(cells), 'cells,', len({c[2] for c in cells}), 'countries,', added, 'small ones added')
