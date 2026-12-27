"""The coastlines under the 3D straits on /atlas/infrastructure/. Cuts eight windows out of Natural Earth's 1:10m land (public domain, as land-10m.json from the world-atlas package).
Run by hand when a window changes:  pip install shapely && python3 tools/infra_straits.py path/to/land-10m.json
Writes assets/infra/straits.json. The site build only reads that file, so it doesn't need shapely."""
import json, math, sys
from pathlib import Path
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
ROOT = Path(__file__).resolve().parents[1]
# id: window (west, south, east, north), ship lane or canal through it, and names [lon, lat, text]
WIN = {
    'hormuz': ((54.2, 24.7, 58.4, 27.7), [[54.2, 25.75], [55.0, 26.05], [55.9, 26.35], [56.45, 26.6], [56.85, 26.3], [57.0, 25.7], [57.5, 25.1], [58.4, 24.75]], [[56.6, 27.5, 'Iran'], [55.6, 25.1, 'UAE'], [57.0, 24.95, 'Gulf of Oman'], [56.3, 25.95, 'Oman'], [54.75, 25.6, 'The Gulf']]),
    'malacca': ((94.6, -1.6, 105.6, 8.2), [[94.6, 6.3], [97.2, 5.8], [99.3, 4.2], [101.0, 2.75], [102.4, 1.85], [103.4, 1.15], [104.2, 1.3], [105.6, 3.2]], [[102.4, 4.4, 'Malaysia'], [99.6, 1.7, 'Sumatra'], [104.6, 1.75, 'Singapore']]),
    'suez': ((30.9, 28.7, 34.1, 32.0), [[32.3, 32.0], [32.33, 31.25], [32.32, 30.85], [32.31, 30.58], [32.4, 30.36], [32.55, 30.2], [32.57, 29.93], [32.55, 29.5], [32.85, 28.95], [33.05, 28.7]], [[31.4, 30.2, 'Egypt'], [33.6, 30.2, 'Sinai'], [32.8, 31.7, 'Mediterranean'], [33.1, 29.2, 'Gulf of Suez']]),
    'mandeb': ((41.4, 10.9, 45.6, 14.6), [[41.7, 14.6], [42.6, 13.6], [43.2, 12.85], [43.45, 12.45], [44.1, 12.1], [45.6, 12.0]], [[44.4, 13.7, 'Yemen'], [42.4, 11.6, 'Djibouti'], [41.9, 13.2, 'Eritrea'], [44.9, 11.6, 'Gulf of Aden']]),
    'panama': ((-80.7, 8.2, -78.7, 9.9), [[-79.93, 9.9], [-79.92, 9.37], [-79.93, 9.27], [-79.8, 9.19], [-79.66, 9.1], [-79.57, 8.97], [-79.52, 8.8], [-79.5, 8.2]], [[-80.2, 8.75, 'Panama'], [-79.4, 9.75, 'Caribbean'], [-79.1, 8.6, 'Pacific']]),
    'turkish': ((25.2, 39.5, 30.4, 41.9), [[30.4, 41.75], [29.5, 41.4], [29.12, 41.2], [29.02, 41.03], [28.6, 40.85], [27.6, 40.65], [26.9, 40.42], [26.45, 40.2], [26.2, 40.03], [25.2, 39.75]], [[29.0, 41.1, 'Istanbul'], [28.2, 40.68, 'Sea of Marmara'], [29.0, 39.9, 'Turkey'], [30.0, 41.6, 'Black Sea']]),
    'danish': ((8.0, 53.9, 14.9, 58.6), [[8.0, 58.2], [10.3, 57.95], [11.1, 57.1], [11.2, 56.2], [10.95, 55.6], [11.0, 55.0], [11.4, 54.5], [12.6, 54.65], [14.9, 55.0]], [[9.2, 56.2, 'Denmark'], [13.6, 56.6, 'Sweden'], [11.0, 53.98, 'Germany'], [11.7, 57.0, 'Kattegat']]),
    'cape': ((15.5, -36.6, 22.5, -31.6), [[22.5, -35.6], [20.0, -35.7], [18.2, -35.1], [17.2, -34.2], [15.5, -32.4]], [[20.2, -32.8, 'South Africa'], [18.6, -33.9, 'Cape Town'], [16.6, -35.8, 'Atlantic']]),
}


def rings(topo):
    s, t = topo['transform']['scale'], topo['transform']['translate']; arcs = []
    for a in topo['arcs']:
        x = y = 0; o = []
        for dx, dy in a: x += dx; y += dy; o.append((x * s[0] + t[0], y * s[1] + t[1]))
        arcs.append(o)
    def ring(ix):
        o = []
        for i in ix: p = arcs[i] if i >= 0 else arcs[~i][::-1]; o += p[1:] if o else p
        return o
    for g in topo['objects']['land']['geometries']:
        for poly in (g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]): yield Polygon(ring(poly[0]), [ring(h) for h in poly[1:]])


def main(src):
    land = list(rings(json.loads(Path(src).read_text()))); out = {}
    for k, ((w, s, e, n), lane, names) in WIN.items():
        c = math.cos(math.radians((s + n) / 2)); W = 240; sc = W / ((e - w) * c); mx, my = (w + e) / 2, (s + n) / 2
        put = lambda x, y: [round((x - mx) * c * sc, 1), round(-(y - my) * sc, 1)]
        got = unary_union([p.buffer(0).intersection(box(w, s, e, n)) for p in land if p.intersects(box(w, s, e, n))])
        polys = []
        for p in (got.geoms if hasattr(got, 'geoms') else [got]):
            p = p.simplify((e - w) / 700)
            if p.geom_type != 'Polygon' or p.area * c * sc * sc < 2: continue
            polys.append([[put(*q) for q in r.coords[:-1]] for r in [p.exterior, *[h for h in p.interiors if Polygon(h).area * c * sc * sc > 6]]])
        out[k] = dict(w=W, d=round((n - s) * sc, 1), km=round(100 / 111.32 * sc, 2), land=polys, lane=[put(*q) for q in lane], names=[put(x, y) + [t] for x, y, t in names])
        print(k, len(polys), 'pieces', sum(len(r) for p in polys for r in p), 'points')
    (ROOT / 'assets/infra/straits.json').write_text(json.dumps(out, separators=(',', ':'), ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__': main(sys.argv[1])
