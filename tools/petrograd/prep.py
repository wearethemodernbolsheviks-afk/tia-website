"""The ground of Petrograd, 1917: prep.py STREETS.json. Makes assets/petrograd/city.json.
STREETS is an Overpass file of every named street (OpenStreetMap contributors, ODbL). The blocks, canals and shores come from the streets themselves:
cut the plane along every street, and what's left between them is either water, a garden or a block of houses. Units are quarter metres; x goes east and y south from the Alexander Column."""
import json, math, re, sys
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.ops import polygonize, unary_union
from shapely.prepared import prep
LON, LAT = 30.31583, 59.93907; KX = 111320 * math.cos(math.radians(LAT)); KY = 111320
def xy(lon, lat): return ((lon - LON) * KX, (LAT - lat) * KY)
B = box(*xy(30.279, 59.9592), *xy(30.4025, 59.9245)); B = box(min(B.bounds[0], B.bounds[2]), min(B.bounds[1], B.bounds[3]), max(B.bounds[0], B.bounds[2]), max(B.bounds[1], B.bounds[3]))
d = json.load(open(sys.argv[1])); N = {e['id']: xy(e['lon'], e['lat']) for e in d['elements'] if e['type'] == 'node'}
R = lambda r: [round(c * 4) for p in list(r.coords)[:-1] for c in p]
def poly(q): return [R(q.exterior)] + [R(i) for i in q.interiors if Polygon(i).area > 150]
W = []                                     # name, bridge, line
NEW = re.compile(r'Александра Невского мост|мост Александра Невского|Смольного|Красного Текстильщика|Бонч-Бруевича|Заневск')      # laid out after 1917
for e in d['elements']:
    if e['type'] != 'way' or len(e['nodes']) < 2: continue
    t = e.get('tags', {}); n = t.get('name', ''); g = [N[i] for i in e['nodes'] if i in N]
    if len(g) < 2: continue
    l = LineString(g)
    if l.intersects(B): W.append((n, t.get('bridge') not in (None, 'no'), l.intersection(B) if not B.contains(l) else l))
WIDE = [('Невский', 17), ('Суворовский', 19), ('Литейный', 11), ('Садовая', 10), ('Большая Морская', 9), ('Малая Морская', 8), ('Адмиралтейский', 14), ('Вознесенский', 9), ('Гороховая', 9), ('Дворцовая набережная', 8), ('Шпалерная', 9), ('Лиговский', 20), ('Загородный', 11), ('Владимирский', 11), ('Кирочная', 10), ('Конногвардейский', 14), ('Миллионная', 8), ('Тверская', 10), ('Каменноостровский', 14), ('площадь', 10), ('мост', 9), ('набережная', 6.5), ('линия', 11), ('проспект', 12), ('переулок', 6)]
half = lambda n: next((w for k, w in WIDE if k in n), 7.5)
road = unary_union([l.buffer(half(n), cap_style=2, join_style=2) for n, b, l in W if not b and not NEW.search(n)] + [l.buffer(half(n) - 1, cap_style=1) for n, b, l in W if not b and not NEW.search(n)])
px = lambda x, y: (B.bounds[0] + x / 2400 * (B.bounds[2] - B.bounds[0]), B.bounds[1] + y / 2400 * (B.bounds[2] - B.bounds[0]))
MEND = [LineString([px(*a), px(*b)]) for a, b in (((2309, 620), (2307, 655)), ((1325, 368), (1400, 352)))]      # the quays dive under these two bridges nowadays
lines = unary_union([l for _, _, l in W] + MEND + [B.exterior]); F = [f for f in polygonize(lines)]; print(len(W), 'streets', len(F), 'faces')
# the big river: every face that holds one of these points
RIVER = [(30.2841, 59.9354), (30.2986, 59.9387), (30.3150, 59.9465), (30.2919, 59.9488), (30.3433, 59.9516), (30.3624, 59.9516), (30.4015, 59.9400), (30.4015, 59.9500), (30.3985, 59.9320), (30.3185, 59.9525), (30.4015, 59.9450)]
P = [Point(*xy(*p)) for p in RIVER]; neva = [f for f in F if any(f.contains(p) for p in P)]
CAN = {'реки Мойки': 9, 'канала Грибоедова': 8, 'реки Фонтанки': 17, 'Зимней канавки': 5, 'Лебяжьей канавки': 6, 'Крюкова канала': 7}; can = []
for k, w in CAN.items():      # a canal is what lies between its own two quays
    q = unary_union([l for n, b, l in W if k in n]).simplify(1); r = w * 2.6 + 8
    if q.is_empty: continue
    c = q.buffer(r).buffer(-r * .985).buffer(0); c = c.difference(q.buffer(6.2)).buffer(-1.2).buffer(1.2); can += [g for g in getattr(c, 'geoms', [c]) if g.area > 300]
water = unary_union(neva).difference(unary_union([l.buffer(6.5) for n, b, l in W if not b]))
canals = unary_union(can).difference(unary_union([l.buffer(half(n)) for n, b, l in W if not b and 'набережная' not in n]))
def area(*pts): return Polygon([xy(*p) for p in pts])
SEA = unary_union([water, canals])
GARDEN = {'mars': (30.3315, 59.9437), 'summer': (30.3362, 59.9452), 'mikh': (30.3322, 59.9402), 'taur': (30.3735, 59.9462), 'smolny garden': (30.3930, 59.9458), 'castle': (30.3380, 59.9401)}
OPEN = {'palace square': (30.3158, 59.9391), 'square 2': (30.3140, 59.9396), 'admiralty': (30.3085, 59.9377), 'alexander garden': (30.3100, 59.9365), 'senate': (30.3022, 59.9364), 'isaac': (30.3062, 59.9340), 'isaac square': (30.3082, 59.9325), 'smolny': (30.3965, 59.9464), 'smolny bank': (30.3965, 59.9505), 'kazan': (30.3245, 59.9341), 'catherine': (30.3368, 59.9335), 'winter': (30.3138, 59.9405), 'blood': (30.3288, 59.9401)}
land = B.difference(SEA); HARE = Polygon([xy(*p) for p in [(30.3098, 59.9497), (30.3118, 59.9484), (30.3150, 59.9481), (30.3196, 59.9488), (30.3222, 59.9502), (30.3208, 59.9515), (30.3170, 59.9521), (30.3128, 59.9518), (30.3106, 59.9509)]])
blocks, gardens, opens = [], [], []; pt = lambda D: [Point(*xy(*p)) for p in D.values()]; GP, OP = pt(GARDEN), pt(OPEN); S = SEA.buffer(3)
for f in F:
    if any(f.contains(p) for p in P): continue
    k = 'g' if any(f.contains(p) for p in GP) else 'o' if any(f.contains(p) for p in OP) else 'b'; g = f.difference(road).difference(S).buffer(-1.5, join_style=2).buffer(1.5, join_style=2).simplify(.8)
    for q in getattr(g, 'geoms', [g]):
        if q.area < 260 or q.is_empty: continue
        (blocks if k == 'b' else gardens if k == 'g' else opens).append(q)
for i, p in enumerate(P): print(RIVER[i], [round(f.area / 1e4) for f in F if f.contains(p)], end=' ')
# ---- the buildings everybody knows. uv is the frame of Palace Square: u along the river, v away from it
uv = lambda u, v: (.804 * u + .595 * v, -.595 * u + .804 * v)
def rect(cx, cy, w, h, ax=(1, 0)): a, b = ax; return Polygon([(cx + a * i * w / 2 - b * j * h / 2, cy + b * i * w / 2 + a * j * h / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def uvp(*pts): return Polygon([uv(*q) for q in pts])
def uvr(a, b, c, e): return uvp((a, b), (c, b), (c, e), (a, e))
U, NV = (.804, -.595), (.9715, .237); at = lambda lo, la: xy(lo, la); solid = []
def add(q, h, style, name=''):
    for g in getattr(q, 'geoms', [q]):
        if g.area > 40: solid.append([poly(g), round(h * 4), style, name, g])
sq = uvp((-200, -92), (113, -92), (113, -5), (118, -2), (102, 38), (55, 104), (30, 121), (0, 126), (-30, 121), (-52, 108), (-112, 22), (-118, -5), (-190, 22), (-245, 62), (-300, 40), (-225, -92)).union(uvp((-206, -310), (-206, -30), (-262, 42), (-330, 60), (-1400, 60), (-1400, -310)))
way = LineString([uv(-100, 310), uv(-52, 215), uv(-12, 150), uv(0, 90)]).buffer(8.5, cap_style=2)
park = [q.difference(uvr(-640, -300, -205, -92)) for q in opens if any(q.contains(Point(*xy(*c))) for c in ((30.3085, 59.9365), (30.3040, 59.9358)))]
big = unary_union([q for q in opens if q.intersects(sq)]); north = uvr(-230, -300, 330, -92)
add(big.difference(sq).difference(way).difference(north).buffer(-1).buffer(1), 23, 'staff', 'General Staff')
add(uvr(-105, -273, 105, -92).difference(uvr(-38, -222, 38, -132)).difference(uvr(-5, -140, 5, -80)), 23, 'palace', 'Winter Palace')
add(uvr(110, -273, 143, -118).difference(uvr(119, -250, 134, -140)), 17, 'plain', 'Small Hermitage'); add(uvr(150, -273, 262, -130).difference(uvr(180, -240, 230, -165)), 21, 'plain', 'Hermitage'); add(big.intersection(uvr(282, -300, 345, -200)), 18, 'plain', 'Hermitage Theatre')
add(uvr(-630, -262, -225, -100).difference(uvr(-598, -270, -257, -138)), 19, 'admiralty', 'Admiralty'); add(uvr(-585, -262, -270, -176), 20, 'plain', '')
ix, iy = at(30.3062, 59.9341); add(rect(ix, iy, 92, 78, U), 38, 'isaac', "St Isaac's")
kx, ky = at(30.3245, 59.9342); add(rect(kx, ky + 12, 72, 34, NV).union(rect(kx, ky + 12, 34, 60, NV)), 26, 'plain', 'Kazan Cathedral')
mx, my = -330, 915; MA = (.87, -.49); add(rect(mx, my, 118, 44, MA), 20, 'plain', 'Mariinsky Palace')
sx, sy = at(30.3957, 59.9463); add(rect(sx, sy, 38, 222).union(rect(sx + 26, sy - 92, 44, 36)).union(rect(sx + 26, sy + 92, 44, 36)), 19, 'smolny', 'Smolny')
cx, cy = at(30.3957, 59.9487); add(rect(cx, cy, 52, 40).union(rect(cx, cy, 40, 52)), 30, 'plain', 'Smolny Cathedral'); add(rect(cx, cy, 190, 190).difference(rect(cx, cy, 166, 166)).difference(rect(cx - 90, cy, 40, 60)), 12, 'plain', '')
tx, ty = at(30.3757, 59.9478); add(rect(tx, ty, 70, 34).union(rect(tx - 88, ty - 14, 40, 60)).union(rect(tx + 88, ty - 14, 40, 60)).union(rect(tx, ty, 210, 12)), 14, 'plain', 'Tauride Palace')
ex, ey = at(30.3047, 59.9437); EA = (.80, -.6); add(rect(ex, ey, 62, 84, EA), 20, 'plain', 'Exchange')
qx, qy = at(30.3045, 59.9414); add(rect(qx, qy, 96, 17, (.86, -.51)), 17, 'plain', 'Kunstkamera')
nx, ny = at(30.3620, 59.9300); add(rect(nx, ny, 26, 108, (.92, .39)), 17, 'plain', 'Nikolaevsky Station')
bx, by = at(30.3289, 59.9401); add(rect(bx, by, 40, 26, (.98, -.2)), 24, 'plain', 'Church on the Blood')
gardens += [h for q in park for h in getattr(q, 'geoms', [q]) if h.area > 400]
taken = unary_union([x[4] for x in solid]).buffer(7); keep = []
for q in blocks:
    g = q.difference(taken) if q.intersects(taken) else q
    keep += [h for h in getattr(g, 'geoms', [g]) if h.area > 260]
span = unary_union([l.buffer(14) for n, b, l in W if b and l.length > 40]); keep = [q for q in keep if q.intersection(span).area < .5 * q.area]
blocks = keep; opens = [h for q in opens for g in [q.difference(taken)] for h in getattr(g, 'geoms', [g]) if h.area > 200]
print([(x[3], round(x[4].area)) for x in solid])
print(len(blocks), 'blocks', len(gardens), 'gardens', len(opens), 'open')
def geoms(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 60]
bridges = [[n, round(half(n) * 4), [round(c * 4) for p in l.coords for c in p]] for n, b, l in W if b and not NEW.search(n) and l.geom_type == 'LineString' and l.length > 12]
names = {}
for n, b, l in W:
    if n and l.geom_type == 'LineString': names.setdefault(n, []).append(l)
from shapely.ops import linemerge
st = []
for n, ls in names.items():
    m = linemerge(ls) if len(ls) > 1 else ls[0]
    for l in getattr(m, 'geoms', [m]):
        if l.length > 60: st.append([n, half(n), [round(c * 4) for p in l.simplify(1).coords for c in p]])
import mapbox_earcut, numpy as np
def tri(q):      # corners and triangles of a polygon with holes
    rs = [list(r.coords)[:-1] for r in [q.exterior, *q.interiors]]; v = np.array([c for r in rs for c in r], np.float64); e = np.cumsum([len(r) for r in rs]).astype(np.uint32)
    return [[round(c * 4) for c in v.ravel()], mapbox_earcut.triangulate_float64(v, e).tolist()]
wet = unary_union([water.simplify(1).difference(HARE), canals.simplify(.6)]); dry = [tri(q) for q in geoms(B.difference(wet))]; top = [[k, tri(q)] for x in solid for k, q in [(x[1], x[4])]]
grass = [tri(q) for q in gardens]
out = {'land': dry, 'top': top, 'grass': grass, 'box': [round(v * 4) for v in B.bounds], 'water': [poly(q) for q in geoms(water.simplify(1).difference(HARE))], 'canals': [poly(q) for q in geoms(canals.simplify(.6))], 'blocks': [poly(q) for q in blocks], 'gardens': [poly(q) for q in gardens], 'open': [poly(q) for q in opens], 'solid': [x[:4] for x in solid], 'hare': R(HARE.exterior), 'bridges': bridges, 'streets': st}
O = Path(__file__).resolve().parents[2] / 'assets/petrograd'; O.mkdir(exist_ok=True); (O / 'city.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
print((O / 'city.json').stat().st_size, 'bytes', len(bridges), 'bridges', len(st), 'lines')
