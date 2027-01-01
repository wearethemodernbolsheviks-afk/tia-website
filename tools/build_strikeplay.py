"""assets/strikes/play.json for /spectre/strikes/, from world.json (tools/build_world_strikes.py) and the dotted map (tools/build_dotmap.py).
c: [name, x, y, union %, union year, first year, [thousands on strike a year, null where nothing was reported]]; m: [months since 1990, x, y, size, country, place, met with force]"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'tools'))
from build_dotmap import xy
def main():
    w = json.loads((ROOT / 'assets/strikes/world.json').read_text(encoding='utf-8')); u = {r[0]: r for r in w['union']}; C = []
    for c in w['countries'].values():
        s = {int(y): v[0] for y, v in c['s'].items() if v[0]}
        if not s: continue
        a, b = min(s), max(s); x, y = xy(c['lo'], c['la']); r = u.get(c['n']); C.append([c['n'], round(x, 4), round(y, 4), r and r[2], r and r[1], a, [s.get(k) for k in range(a, b + 1)]])
    M = [[t - 23880, round(xy(lo, la)[0], 4), round(xy(lo, la)[1], 4), n, k, p, int(bool(f & 0b1101110))] for t, lo, la, n, f, k, p in w['mm']]
    (ROOT / 'assets/strikes/play.json').write_text(json.dumps({'c': C, 'm': M}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print(len(C), 'countries', len(M), 'protests')
if __name__ == '__main__': main()
