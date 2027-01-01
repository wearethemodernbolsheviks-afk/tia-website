"""A map of the world in dots for /spectre/strikes/ and /spectre/chokepoints/: a hexagonal grid on the Equal Earth projection, each dot with its country.
Borders: assets/borders/world-2010.json. Writes assets/dotworld.json {names, a: aspect (height for a width of 1), d: [x*10000, y*10000, name index, ...]}"""
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'tools'))
from build_world_strikes import SHORT, ALIAS
A1, A2, A3, A4, M = 1.340264, -.081106, .000893, .003796, math.sqrt(3) / 2
def proj(lo, la):
    t = math.asin(M * math.sin(math.radians(la))); u = t * t; v = u * u * u
    return math.radians(lo) * math.cos(t) / (M * (A1 + 3 * A2 * u + v * (7 * A3 + 9 * A4 * u))), t * (A1 + A2 * u + v * (A3 + A4 * u))
W, T, B = proj(180, 0)[0], proj(0, 78)[1], proj(0, -56)[1]   # no Antarctica
def xy(lo, la): x, y = proj(lo, la); return (x + W) / (2 * W), (T - y) / (2 * W)
def main():
    S = 8; im = Image.new('I', (360 * S, 180 * S), 0); d = ImageDraw.Draw(im); names = []
    for f in json.loads((ROOT / 'assets/borders/world-2010.json').read_text())['f']:
        ps = json.loads(f['p']) if isinstance(f['p'], str) else f['p']; n = f.get('n') or f.get('name'); n = SHORT.get(n, n)
        if n in ('Antarctica',): continue
        if n not in names: names.append(n)
        for poly in ps:
            for k, ring in enumerate(poly): pts = [((ring[i] / 100 + 180) * S, (90 - ring[i + 1] / 100) * S) for i in range(0, len(ring) - 1, 2)]; len(pts) > 2 and d.polygon(pts, fill=names.index(n) + 1 if k == 0 else 0)
    px = im.load(); N = 190; st = 1 / N; asp = (T - B) / (2 * W); out = []; r = 0; y = st / 2
    while y < asp:
        x = st / 2 if r % 2 else 0
        while x < 1:
            Y = T - y * 2 * W; t = Y / A1
            for _ in range(12): u = t * t; v = u * u * u; t -= (t * (A1 + A2 * u + v * (A3 + A4 * u)) - Y) / (A1 + 3 * A2 * u + v * (7 * A3 + 9 * A4 * u))
            u = t * t; v = u * u * u; la = math.degrees(math.asin(max(-1, min(1, math.sin(t) / M)))); lo = math.degrees((x * 2 * W - W) * M * (A1 + 3 * A2 * u + v * (7 * A3 + 9 * A4 * u)) / math.cos(t))
            if abs(lo) < 180:
                c = px[min(360 * S - 1, int((lo + 180) * S)), min(180 * S - 1, int((90 - la) * S))]
                if c: out += [round(x * 1e4), round(y * 1e4), c - 1]
            x += st
        y += st * M; r += 1
    (ROOT / 'assets/dotworld.json').write_text(json.dumps({'names': names, 'a': round(asp, 4), 'd': out}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print(len(out) // 3, 'dots', len(names), asp)
if __name__ == '__main__': main()
