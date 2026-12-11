"""Real country shapes keyed by ISO code, for the strike monitor and the chokepoints map (which used to draw hexagons),
and the land mask for the Earth in Futures. Shapes from assets/borders/world-2010.json (the borders atlas's 2010 map);
each shape gets the ISO code of the hexworld cells that fall inside it. Writes assets/worldiso.json:
{"ISO3": [[ring as lon*100, lat*100, ...], ...]} and assets/futures/land.png.  Run: python3 tools/build_worldiso.py"""
import json, math
from collections import Counter
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796


def inv(x, y):
    th = y / A1
    for _ in range(20):
        f = A1*th + A2*th**3 + A3*th**7 + A4*th**9 - y; fp = A1 + 3*A2*th**2 + 7*A3*th**6 + 9*A4*th**8; th -= f / fp
    return (math.degrees(x * 3 * (9*A4*th**8 + 7*A3*th**6 + 3*A2*th**2 + A1) / (2 * math.sqrt(3) * math.cos(th))),
            math.degrees(math.asin(2 * math.sin(th) / math.sqrt(3))))


hw = json.loads((ROOT / 'assets/hexworld.json').read_text())
cells = np.array([inv(x, y) for x, y, _ in hw['c']]); isos = [c[2].upper() for c in hw['c']]
world = json.loads((ROOT / 'assets/borders/world-2010.json').read_text())
out, land_rings = {}, []
for f in world['f']:
    polys = json.loads(f['p']) if isinstance(f['p'], str) else f['p']
    votes = Counter()
    for poly in polys:
        for ring in poly:
            pts = np.array(ring, dtype=float).reshape(-1, 2) / 100
            if len(pts) < 3:
                continue
            land_rings.append(pts)
            inside = MPath(pts).contains_points(cells)
            votes.update(isos[i] for i in np.nonzero(inside)[0])
    if not votes:
        continue
    iso = votes.most_common(1)[0][0]
    for poly in polys:
        out.setdefault(iso, []).extend([r for r in poly if len(r) >= 6])
# countries the 2010 map lacks (India among them): take them from the Natural Earth shapes the atlas already keeps
ne = json.loads((ROOT / 'content/ne_atlas_countries.json').read_text())
for iso, polys in ne.items():
    if iso not in out:
        out[iso] = [[v for pt in ring for v in (round(pt[0] * 100), round(pt[1] * 100))] for poly in polys for ring in poly if len(ring) >= 3]
(ROOT / 'assets/worldiso.json').write_text(json.dumps(out, separators=(',', ':')), encoding='utf-8')
print(len(out), 'countries,', sum(len(v) for v in out.values()), 'rings; cells covered:', len(set(isos) & set(out)), 'of', len(set(isos)))

# the land mask for the Earth: every ring filled (even-odd, so lakes stay open), Antarctica added below 60 S if missing
W, H = 4096, 2048
img = Image.new('L', (W, H), 0); g = ImageDraw.Draw(img)
for pts in land_rings:
    g.polygon([((lo + 180) / 360 * W, (90 - la) / 180 * H) for lo, la in pts], fill=255)
arr = np.array(img)
if arr[int(H * 0.92):].mean() < 60:   # no Antarctica in the 2010 map: draw its outline roughly
    yy = np.arange(H)[:, None]; xx = np.arange(W)[None, :]
    lat = 90 - (yy + .5) / H * 180; lon = (xx + .5) / W * 360 - 180
    rag = 70 - 4*np.sin(np.radians(lon)*3) - 2.5*np.sin(np.radians(lon)*7 + 1) - 6*np.exp(-((lon + 60)/18)**2)
    arr = np.maximum(arr, np.where(lat < -rag, 255, 0).astype(np.uint8))
img = Image.fromarray(arr).resize((2048, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
img.save(ROOT / 'assets/futures/land.png')
