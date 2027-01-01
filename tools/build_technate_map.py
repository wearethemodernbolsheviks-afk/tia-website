"""The map for /technate/: relief, city lights and land in the three channels of one picture (assets/technate/earth.jpg).
Relief and lights are NASA's (public domain), as packed in the npm package three-globe; the coast is Natural Earth (public domain), from world-atlas.
`python3 tools/build_technate_map.py <folder of three-globe/example/img> <land-50m.json>`"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H = 1600, 800
img, land = Path(sys.argv[1]), Path(sys.argv[2])
open_ = lambda n: Image.open(img / n).convert('L').resize((W, H), Image.LANCZOS)
topo, night = open_('earth-topology.png'), open_('earth-night.jpg')
t = json.loads(land.read_text()); (sx, sy), (ox, oy) = t['transform']['scale'], t['transform']['translate']
arcs = []
for a in t['arcs']:
    x = y = 0; r = []
    for d in a: x += d[0]; y += d[1]; r.append((x * sx + ox, y * sy + oy))
    arcs.append(r)
def ring(ix):
    r = []
    for i in ix: a = arcs[i] if i >= 0 else arcs[~i][::-1]; r += a[1:] if r else a
    if min(y for _, y in r) < -85: return r
    o = [r[0]]
    for x, y in r[1:]:
        while x - o[-1][0] > 180: x -= 360
        while x - o[-1][0] < -180: x += 360
        o.append((x, y))
    return o
m = Image.new('L', (W * 2, H * 2), 0); dr = ImageDraw.Draw(m)
for g in t['objects']['land']['geometries']:
    for p in (g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]):
        for k, h in enumerate(p):
            for off in (-360, 0, 360): dr.polygon([((x + off + 180) / 360 * W * 2, (90 - y) / 180 * H * 2) for x, y in ring(h)], fill=0 if k else 255)
m = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6))
n = np.clip((np.asarray(night).astype(float) - 46) * 2.2, 0, 255) * (np.asarray(m) / 255)
Image.merge('RGB', (topo.filter(ImageFilter.GaussianBlur(1)), Image.fromarray(n.astype('uint8')).filter(ImageFilter.GaussianBlur(.7)), m)).save(Path(__file__).resolve().parents[1] / 'assets/technate/earth.jpg', quality=84, subsampling=0)
