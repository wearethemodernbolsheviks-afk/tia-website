"""The atlas globe's ground: one dot for every patch of land, evenly spread over the sphere, with who held it and when.
   Writes assets/globe/land.json (the dots and the 33 territories) and assets/globe/p-<power>.json (ten powers through fifteen years).
   Shapes: Natural Earth (public domain) and the borders data already in assets/borders/. Run by hand when those change."""
import json, math
from pathlib import Path
import numpy as np
from shapely import STRtree, points
from shapely.geometry import Polygon
from shapely.ops import unary_union
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / 'assets/globe'; N = 88000

def feats(year):
    d = json.load(open(ROOT / f'assets/borders/world-{year}.json')); out = []
    for f in d['f']:
        for poly in f['p']:
            rings = [[(r[i] / 100, r[i + 1] / 100) for i in range(0, len(r), 2)] for r in poly]
            rings = [r for r in rings if len(r) > 3]
            if rings:
                g = Polygon(rings[0], rings[1:])
                out.append((g if g.is_valid else g.buffer(0), f))
    return out

def xyz(lon, lat): lo, la = np.radians(lon), np.radians(lat); return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)

def delta(ix):   # a sorted list of dots, as gaps
    out, last = [], -1
    for i in sorted(ix): out.append(int(i - last)); last = i
    return out

def main():
    OUT.mkdir(exist_ok=True)
    k = np.arange(N) + .5; lat = np.degrees(np.arcsin(1 - 2 * k / N)); lon = (np.degrees(k * math.pi * (1 + 5 ** .5)) + 180) % 360 - 180
    base = feats(2010); tree = STRtree([g for g, _ in base]); P = points(lon, lat)
    hit = np.unique(tree.query(P, predicate='intersects')[0]); hit = hit[lat[hit] > -60]; lon, lat, P = lon[hit], lat[hit], P[hit]
    # neighbours on the ground sit next to each other in the file, so it packs small
    cell = np.lexsort((lon, np.floor(lat / 4))); lon, lat, P = lon[cell], lat[cell], P[cell]; n = len(lon); print(n, 'dots of land')
    V = xyz(lon, lat); terr = []
    for r in json.load(open(ROOT / 'assets/atlas_regions.json')):
        parts = []
        for q in r['parts']:
            Q = xyz(*np.array(q['p']).T); best = np.concatenate([(V[i:i + 2000] @ Q.T).max(1) for i in range(0, n, 2000)])
            ix = np.nonzero(best > math.cos(math.radians(.5)))[0]
            if not len(ix): ix = np.argsort(-best)[:1]
            parts.append([q['y0'], q['y1'], delta(ix)])
        terr.append({'id': r['id'], 'n': r['n'], 'd': r['d'], 'y0': r['y0'], 'y1': r['y1'], 'lon': r['lon'], 'lat': r['lat'], 'f': 1 if r['c'] == '#9AD0EC' else 0, 'p': parts})
    json.dump({'n': n, 'lon': np.round(lon * 100).astype(int).tolist(), 'lat': np.round(lat * 100).astype(int).tolist(), 'terr': terr}, open(OUT / 'land.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    m = json.load(open(ROOT / 'assets/borders/polities.json')); role = {p['key']: [] for p in m['polities']}; names = {}
    for y in m['years']:
        F = feats(y); t = STRtree([g for g, _ in F]); a, b = t.query(P, predicate='intersects'); own = np.full(n, -1); own[a] = b
        miss = np.nonzero(own < 0)[0]
        if len(miss): i, j = t.query_nearest(P[miss], max_distance=1.2, return_distance=False, all_matches=False); own[miss[i]] = j
        R = {k: np.array([f['r'].get(k, 0) for _, f in F] + [0]) for k in role}
        for k2 in role: role[k2].append(R[k2][own])
    for k2, rows in role.items():
        enc = []
        for r in rows:   # runs of the same answer: value, how many
            cut = np.nonzero(np.diff(r))[0] + 1; s = np.concatenate([[0], cut]); e = np.concatenate([cut, [n]]); enc.append([int(x) for a_, b_ in zip(s, e) for x in (r[a_], b_ - a_)])
        json.dump(enc, open(OUT / f'p-{k2}.json', 'w'), separators=(',', ':'))
main()
