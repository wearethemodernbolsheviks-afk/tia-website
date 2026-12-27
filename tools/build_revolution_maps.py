"""Land for the maps of the revolutions: a grid of dots, one bit each, for the box around every story in content/revolutions.txt.
No borders, since today's would be wrong. From Natural Earth 10m (public domain). Run by hand: python3 tools/build_revolution_maps.py <folder with the geojson files>
Writes content/revolution_maps.json."""
import base64, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'tools'))
from revolutions_page import read_all
NE = Path(sys.argv[1]); GW, GH, S = 176, 132, 5
MIN = {'grenada-1979': .62, 'zanzibar-1964': 1.9, 'portugal-1974': 5.6, 'burkina-1983': 6.4, 'egypt-1952': 5.2, 'ireland-1916': 4.6, 'persia-1905': 13, 'iran-1978': 15, 'iraq-1958': 8.5, 'mongolia-1921': 7, 'haiti-1791': 2.6, 'england-1640': 6.4, 'guinea-bissau-1963': 4.2, 'nicaragua-1979': 3.6, 'nepal-1996': 5, 'finland-1918': 7.5, 'bolivia-1952': 10,
       'cuba-1953': 6.5, 'yugoslavia-1941': 5.6, 'ottoman-1908': 9, 'dutch-1566': 3.4, 'angola-1961': 13, 'philippines-1896': 9, 'ethiopia-1974': 11, 'algeria-1954': 7}
polys = [p for f in json.loads((NE / 'ne_10m_admin_0_countries.geojson').read_text())['features'] for p in ([f['geometry']['coordinates']] if f['geometry']['type'] == 'Polygon' else f['geometry']['coordinates'])]
lakes = [p for f in json.loads((NE / 'ne_10m_lakes.geojson').read_text())['features'] if f['geometry'] for p in ([f['geometry']['coordinates']] if f['geometry']['type'] == 'Polygon' else f['geometry']['coordinates'])]
bb = lambda r: (min(p[0] for p in r), min(p[1] for p in r), max(p[0] for p in r), max(p[1] for p in r))
riv = [(p['properties'].get('scalerank') or 9, l) for n in ('ne_10m_rivers_lake_centerlines', 'ne_10m_rivers_europe') for p in json.loads((NE / f'{n}.geojson').read_text())['features'] if p['geometry'] for l in ([p['geometry']['coordinates']] if p['geometry']['type'] == 'LineString' else p['geometry']['coordinates'])]
riv = [(bb(l), k, l) for k, l in riv]
polys, lakes = [(bb(p[0]), p) for p in polys], [(bb(p[0]), p) for p in lakes]
out = {}
for r in read_all():
    la, lo = [e['at'][0] for e in r['events']], [e['at'][1] for e in r['events']]; cy, cx = (min(la) + max(la)) / 2, (min(lo) + max(lo)) / 2; k = math.cos(math.radians(cy))
    h = max((max(la) - min(la)) * 1.42, (max(lo) - min(lo)) * k * 1.42 * GH / GW, MIN.get(r['id'], 4)); w = h * GW / GH / k; b = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    im = Image.new('L', (GW * S, GH * S), 0); d = ImageDraw.Draw(im); T = lambda ring: [((x - b[0]) / w * GW * S, (b[3] - y) / h * GH * S) for x, y, *_ in ring]
    for part, on in ((polys, 1), (lakes, 0)):
        for q, p in part:
            if q[2] < b[0] or q[0] > b[2] or q[3] < b[1] or q[1] > b[3]: continue
            d.polygon(T(p[0]), fill=on)
            for hole in p[1:]: d.polygon(T(hole), fill=1 - on)
    top = 9 if h < 7 else 7 if h < 12 else 6 if h < 17 else 4 if h < 30 else 2
    for q, z, l in riv:                                       # rivers are gaps between the dots
        if z > top or q[2] < b[0] or q[0] > b[2] or q[3] < b[1] or q[1] > b[3]: continue
        d.line(T(l), fill=0, width=5 if z <= max(3, top - 3) else 4)
    m = np.array(im).reshape(GH, S, GW, S).mean((1, 3)) > .42; out[r['id']] = dict(b=[round(v, 4) for v in b], m=base64.b64encode(np.packbits(m).tobytes()).decode()); print(r['id'], f'{h:.1f} degrees', f'{m.mean():.0%} land')
(ROOT / 'content/revolution_maps.json').write_text(json.dumps(dict(w=GW, h=GH, maps=out)))
