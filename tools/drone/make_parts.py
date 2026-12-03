"""TIA-3: printable parts for a 3.5-inch camera quadcopter under 250 g.

Every part is a flat outline extruded to a thickness, so it prints flat with no supports, and the
plates can also be cut from carbon fibre sheet using the SVG or DXF outline. Outlines are built
from signed distance functions (circles, rounded boxes, capsules), traced at 0.05 mm and checked
for a closed, watertight mesh before they are written.

Run:  python3 tools/drone/make_parts.py    ->  assets/drone/*.stl, *.svg, *.dxf, parts.json
"""
import json, math, struct
from pathlib import Path
import numpy as np
from skimage import measure
from scipy.spatial import Delaunay
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets' / 'drone'
RES = 0.05  # mm per pixel when tracing

# ------------------------------------------------------------- shapes as signed distance (negative inside)
def circle(cx, cy, r):
    return lambda X, Y: np.hypot(X - cx, Y - cy) - r
def rbox(cx, cy, w, h, r):
    def f(X, Y):
        qx = np.abs(X - cx) - (w / 2 - r); qy = np.abs(Y - cy) - (h / 2 - r)
        return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    return f
def capsule(x1, y1, x2, y2, r):
    def f(X, Y):
        px, py, bx, by = X - x1, Y - y1, x2 - x1, y2 - y1
        t = np.clip((px * bx + py * by) / (bx * bx + by * by), 0, 1)
        return np.hypot(px - bx * t, py - by * t) - r
    return f
def slot(cx, cy, length, width, angle=0):
    a = math.radians(angle); dx, dy = math.cos(a) * (length - width) / 2, math.sin(a) * (length - width) / 2
    return capsule(cx - dx, cy - dy, cx + dx, cy + dy, width / 2)
def union(*fs): return lambda X, Y: np.minimum.reduce([f(X, Y) for f in fs])
def minus(a, *bs): return lambda X, Y: np.maximum.reduce([a(X, Y)] + [-b(X, Y) for b in bs])
def smooth_union(k, *fs):  # rounded fillets where shapes meet
    def f(X, Y):
        d = fs[0](X, Y)
        for g in fs[1:]:
            e = g(X, Y); h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1); d = e * (1 - h) + d * h - k * h * (1 - h)
        return d
    return f

# ------------------------------------------------------------- design numbers (mm)
WB = 155.0                      # motor-to-motor diagonal (wheelbase), for 3.5-inch props (89 mm)
MC = WB / 2 / math.sqrt(2)      # motor centre offset in x and y: 53.03
M2 = 2.2                        # clearance hole for M2 screws
MOTOR_PAT = 9.0                 # 1404-class motors: 4 x M2 on a 9 mm square
BODY_W, BODY_L = 32.0, 70.0     # centre body
STANDOFF = [(-12.0, 16.0), (12.0, 16.0), (-12.0, -25.0), (12.0, -25.0)]   # M2 standoffs between the plates
CAM_Y = 26.0                    # camera pivot, along the body
STACK = 20.0                    # flight controller / AIO mounting, 20 x 20 M2 (25.5 x 25.5 slots also cut)
STANDOFF_H = 20.0
CAM_W = 19.0                    # micro camera width
MOTORS = [(sx * MC, sy * MC) for sx, sy in [(1, 1), (-1, 1), (-1, -1), (1, -1)]]

def motor_holes(cx, cy):
    a = math.atan2(cy, cx)
    hs = []
    for k in range(4):  # holes on the diagonals of the 9 mm square, square turned to sit along the arm
        t = a + math.pi / 4 + k * math.pi / 2; r = MOTOR_PAT / math.sqrt(2)
        hs.append(circle(cx + r * math.cos(t), cy + r * math.sin(t), M2 / 2))
    hs.append(circle(cx, cy, 2.9))   # clearance for the motor's shaft clip
    return hs

def bottom_plate():
    arms = [capsule(0, 0, x, y, 6.5) for x, y in MOTORS]
    pads = [circle(x, y, 9.0) for x, y in MOTORS]
    body = rbox(0, 0, BODY_W, BODY_L, 6)
    shape = smooth_union(4, body, *arms, *pads)
    holes = []
    for x, y in MOTORS:
        holes += motor_holes(x, y)
        holes.append(circle(x * 0.72, y * 0.72, M2 / 2))            # foot / guard screw on each arm
        holes.append(slot(x * 0.45, y * 0.45, 9, 3.5, math.degrees(math.atan2(y, x))))  # lightening slot, zip-tie for ESC wires
    holes += [circle(x, y, M2 / 2) for x, y in STANDOFF]
    holes += [circle(sx * STACK / 2, sy * STACK / 2, M2 / 2) for sx in (-1, 1) for sy in (-1, 1)]
    holes += [circle(sx * 12.75, sy * 12.75, M2 / 2) for sx in (-1, 1) for sy in (-1, 1)]      # 25.5 x 25.5 AIO boards
    holes += [slot(sx * (CAM_W / 2 + 1.0), CAM_Y, 8.2, 2.2, 90) for sx in (-1, 1)]                # camera side plate tabs
    holes += [slot(0, -29.5, 12, 3.2)]                                                           # power lead / strap
    return minus(shape, *holes), (-70, -70, 70, 70)

def top_plate():
    body = rbox(0, -2, BODY_W, BODY_L + 4, 9)   # big front corners keep the plate outside the propeller discs
    holes = [circle(x, y, M2 / 2) for x, y in STANDOFF]
    holes += [slot(sx * 9.0, -6, 18, 3.2, 90) for sx in (-1, 1)]     # battery strap slots
    holes += [slot(sx * (CAM_W / 2 + 1.0), CAM_Y, 8.2, 2.2, 90) for sx in (-1, 1)]
    holes += [rbox(0, -6, 9, 22, 3)]                                   # window: wiring and less weight
    holes += [circle(sx * 6, -34, M2 / 2) for sx in (-1, 1)]          # GPS tray bolts
    return minus(body, *holes), (-22, -45, 22, 42)

def camera_plate():
    # side plate for a 19 mm micro camera; tabs top and bottom slot into the plates
    h = STANDOFF_H
    body = rbox(0, h / 2, 16, h, 3)
    tab_b = rbox(0, -2.0, 7.8, 4.4, 0.6)       # through the 4 mm bottom plate
    tab_t = rbox(0, h + 1.0, 7.8, 2.4, 0.6)    # through the 2 mm top plate
    shape = union(body, tab_b, tab_t)
    holes = [circle(1.5, h / 2, M2 / 2)]       # camera pivot screw (tilt it, then tighten)
    return minus(shape, *holes), (-12, -6, 12, 25)

def gps_tray():
    plate = rbox(0, 0, 24, 30, 4)
    holes = [circle(sx * 6, 11, M2 / 2) for sx in (-1, 1)]   # bolts to the top plate's rear holes
    holes += [slot(0, -8, 14, 2.6)]                           # zip tie for the GPS lead
    return minus(plate, *holes), (-15, -18, 15, 18)

def foot():
    return minus(circle(0, 0, 4.5), circle(0, 0, M2 / 2)), (-6, -6, 6, 6)

def prop_guard():
    # a bumper ring around one propeller, bolted under the arm with the foot screw and a motor screw
    R = 44.5 + 2.5    # 89 mm prop + clearance
    ring = minus(circle(0, 0, R + 2.6), circle(0, 0, R))
    a = math.radians(225)   # points back towards the body
    arm_r = MC * math.sqrt(2) * (1 - 0.72)   # distance from motor to the foot screw: ~21 mm
    bridge = capsule(0, 0, math.cos(a) * (R + 1), math.sin(a) * (R + 1), 4.2)
    shape = union(ring, bridge, circle(0, 0, 7))
    holes = [circle(math.cos(a) * arm_r, math.sin(a) * arm_r, M2 / 2), circle(0, 0, 3.2)]
    t = a + math.pi / 4; r = MOTOR_PAT / math.sqrt(2)
    holes.append(circle(r * math.cos(t), r * math.sin(t), M2 / 2))
    return minus(shape, *holes), (-52, -52, 52, 52)

PARTS = [
    # key, name, function, thickness, material, count, what it is
    ('bottom-plate', 'Bottom plate (frame)', bottom_plate, 4.0, 'PA-CF or PETG, 4 walls, 60% infill; or 3 mm carbon fibre from the DXF', 1, 'The frame: four arms and the body. Motors, the flight controller stack and the camera plates mount to it.'),
    ('top-plate', 'Top plate', top_plate, 2.0, 'PA-CF or PETG; or 1.5–2 mm carbon fibre', 1, 'Closes the stack, carries the battery strap and the GPS tray.'),
    ('camera-plate', 'Camera side plate', camera_plate, 2.0, 'PETG or PA-CF', 2, 'Two side plates hold a 19 mm micro camera between them and set its tilt.'),
    ('gps-tray', 'GPS tray', gps_tray, 2.0, 'PETG or TPU', 1, 'Holds the GPS and compass module at the back, away from the video transmitter.'),
    ('foot', 'Landing foot', foot, 6.0, 'TPU 95A', 4, 'Soft feet under each arm.'),
    ('prop-guard', 'Propeller guard', prop_guard, 3.0, 'TPU 95A', 4, 'Optional bumper rings for flying near buildings and trees. About 5 g each: weigh before flying.'),
]

# ------------------------------------------------------------- tracing and meshing
def trace(f, box):
    x0, y0, x1, y1 = box
    xs = np.arange(x0, x1 + RES, RES); ys = np.arange(y0, y1 + RES, RES)
    X, Y = np.meshgrid(xs, ys)
    D = f(X, Y)
    D = np.pad(D, 1, constant_values=1.0)   # make sure every contour closes
    cs = measure.find_contours(D, 0.0)
    polys = []
    for c in cs:
        p = np.column_stack([x0 + (c[:, 1] - 1) * RES, y0 + (c[:, 0] - 1) * RES])
        p = measure.approximate_polygon(p, tolerance=0.012)
        if np.allclose(p[0], p[-1]): p = p[:-1]
        if len(p) < 3: continue
        # resample so no edge is longer than 0.6 mm: Delaunay then keeps the outline's edges
        q = []
        for i in range(len(p)):
            a, b = p[i], p[(i + 1) % len(p)]
            n = max(1, int(math.ceil(np.hypot(*(b - a)) / 0.6)))
            for k in range(n): q.append(a + (b - a) * k / n)
        polys.append(np.array(q))
    return polys, D[1:-1, 1:-1]

def area(p): return 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])

def recover(polys):
    # split any outline edge the triangulation dropped, until every edge of every outline is kept
    for _ in range(12):
        pts = np.vstack(polys); tri = Delaunay(pts)
        have = set()
        for t in tri.simplices:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): have.add((min(a, b), max(a, b)))
        off, out, missing = 0, [], 0
        for p in polys:
            m = len(p); q = []
            for i in range(m):
                a, b = off + i, off + (i + 1) % m
                q.append(p[i])
                if (min(a, b), max(a, b)) not in have: q.append((p[i] + p[(i + 1) % m]) / 2); missing += 1
            out.append(np.array(q)); off += m
        if not missing: return polys, pts, tri
        polys = out
    raise RuntimeError('outline edges could not be recovered')

def mesh(polys, thick):
    polys, pts, tri = recover(polys)
    cent = pts[tri.simplices].mean(axis=1)
    inside = np.zeros(len(cent), bool)
    # even-odd rule over all contours = solid minus holes
    for p in polys: inside ^= MPath(p).contains_points(cent)
    T = tri.simplices[inside]
    # orient caps counter-clockwise when seen from above; drop flat slivers made by points in a line on the outline
    a = pts[T]; cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])
    keep = np.abs(cr) > 1e-9; T, cr = T[keep], cr[keep]
    T[cr < 0] = T[cr < 0][:, [0, 2, 1]]
    n = len(pts)
    V = np.vstack([np.column_stack([pts, np.zeros(n)]), np.column_stack([pts, np.full(n, thick)])])
    F = [T[:, [0, 2, 1]], T + n]   # bottom faces down, top faces up
    # walls: outer outline counter-clockwise, holes clockwise, so walls face out
    off = 0
    depth = []
    for i, p in enumerate(polys):  # nesting depth decides outer (even) or hole (odd)
        d = sum(MPath(q).contains_point(p[0]) for j, q in enumerate(polys) if j != i)
        depth.append(d)
    for p, d in zip(polys, depth):
        m = len(p); idx = np.arange(off, off + m); nx = np.roll(idx, -1)
        ccw = area(p) > 0
        want_ccw = d % 2 == 0
        if ccw != want_ccw: idx, nx = nx, idx
        F.append(np.column_stack([idx, nx, nx + n])); F.append(np.column_stack([idx, nx + n, idx + n]))
        off += m
    return V, np.vstack(F), polys

def check(V, F):
    edges = {}
    for t in F:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edges[(a, b)] = edges.get((a, b), 0) + 1
    bad = sum(1 for (a, b), c in edges.items() if c != 1 or edges.get((b, a), 0) != 1)
    tv = V[F]; vol = np.sum(np.einsum('ij,ij->i', tv[:, 0], np.cross(tv[:, 1], tv[:, 2]))) / 6
    return bad, vol

def write_stl(path, V, F, name):
    tv = V[F]; nrm = np.cross(tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0]); ln = np.linalg.norm(nrm, axis=1, keepdims=True); nrm = nrm / np.where(ln == 0, 1, ln)
    with open(path, 'wb') as fh:
        fh.write(name.encode()[:80].ljust(80, b' ')); fh.write(struct.pack('<I', len(F)))
        rec = np.zeros(len(F), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
        rec['n'] = nrm; rec['v'] = tv; fh.write(rec.tobytes())

def write_svg(path, polys, box, name):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    d = ''.join('M' + ' L'.join(f'{px - x0:.3f},{y1 - py:.3f}' for px, py in p) + ' Z ' for p in polys)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" viewBox="0 0 {w:.3f} {h:.3f}">\n<title>{name}, TIA-3, 1:1 in millimetres</title>\n<path d="{d.strip()}" fill="none" stroke="#000" stroke-width="0.1" fill-rule="evenodd"/>\n</svg>\n')

def write_dxf(path, polys):
    L = ['0', 'SECTION', '2', 'HEADER', '9', '$INSUNITS', '70', '4', '0', 'ENDSEC', '0', 'SECTION', '2', 'ENTITIES']
    for p in polys:
        L += ['0', 'POLYLINE', '8', 'CUT', '66', '1', '70', '1']
        for px, py in p: L += ['0', 'VERTEX', '8', 'CUT', '10', f'{px:.4f}', '20', f'{py:.4f}']
        L += ['0', 'SEQEND']
    L += ['0', 'ENDSEC', '0', 'EOF']
    path.write_text('\n'.join(L) + '\n')

PROP_R = 44.5   # 3.5-inch propeller radius (89 mm)
def clearance():
    """Everything that stands up through the propeller plane must sit outside every propeller disc."""
    things = [(x, y, 2.5, 'standoff') for x, y in STANDOFF]                          # 5 mm standoffs
    cx = CAM_W / 2 + 1.0
    for sx in (-1, 1):
        things += [(sx * (cx + 1.0), CAM_Y + 8, 0, 'camera plate corner'), (sx * CAM_W / 2, CAM_Y + 12, 0, 'camera lens')]
    tp = 9 - 9 / math.sqrt(2)   # the top plate's front corner, rounded with a 9 mm radius
    things += [(sx * (BODY_W / 2 - tp), (BODY_L + 4) / 2 - 2 - tp, 0, 'top plate corner') for sx in (-1, 1)]
    worst = min((math.hypot(x - mx, y - my) - r - PROP_R, what) for x, y, r, what in things for mx, my in MOTORS)
    assert worst[0] >= 2.5, f'propeller would strike the {worst[1]}: {worst[0]:.1f} mm'
    return worst

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    w = clearance(); print(f'closest to a propeller tip: {w[1]}, {w[0]:.1f} mm clear')
    info = []
    for key, name, fn, thick, mat, count, desc in PARTS:
        f, box = fn()
        polys, D = trace(f, box)
        V, F, polys = mesh(polys, thick)
        bad, vol = check(V, F)
        assert bad == 0, f'{key}: {bad} open or doubled edges'
        area_mm2 = float((D < 0).sum() * RES * RES)
        assert abs(vol - area_mm2 * thick) / (area_mm2 * thick) < 0.01, (key, vol, area_mm2 * thick)
        write_stl(OUT / f'{key}.stl', V, F, f'TIA-3 {name}')
        flat = key in ('bottom-plate', 'top-plate', 'camera-plate', 'gps-tray')
        if flat:
            write_svg(OUT / f'{key}.svg', polys, box, name); write_dxf(OUT / f'{key}.dxf', polys)
        dens = 1.0 if 'TPU' in mat.split(';')[0] else 1.2  # TPU ~1.2 solid but printed ~ 1.0; PA-CF/PETG ~1.25 solid -> ~1.2 at 4 walls / 60%
        g = vol / 1000 * dens
        xs, ys = V[:, 0], V[:, 1]
        info.append({'key': key, 'name': name, 'thick': thick, 'mat': mat, 'count': count, 'desc': desc, 'tris': int(len(F)),
                     'size': [round(float(xs.max() - xs.min()), 1), round(float(ys.max() - ys.min()), 1), thick],
                     'grams': round(g, 1), 'carbon_g': round(vol / 1000 * 1.6 * (3 / 4 if key == 'bottom-plate' else 1), 1) if flat and key in ('bottom-plate', 'top-plate') else None, 'cut': flat})
        print(f'{key:13s} {len(F):6d} triangles  {xs.max() - xs.min():6.1f} x {ys.max() - ys.min():6.1f} x {thick} mm  {g:5.1f} g  watertight')
    meta = {'clearance_mm': round(w[0], 1), 'cam_y': CAM_Y, 'prop_r': PROP_R, 'wheelbase': WB, 'motor_offset': round(MC, 2), 'standoff_h': STANDOFF_H, 'standoffs': STANDOFF, 'motors': [[round(x, 2), round(y, 2)] for x, y in MOTORS], 'cam_x': CAM_W / 2 + 1.0, 'parts': info}
    # where each part sits in the assembled drone (mm; z up, front is +y). Parts are flat in x/y with thickness in z.
    cx = CAM_W / 2 + 1.0
    asm = [{'key': 'bottom-plate', 'm': [1, 0, 0, 0, 1, 0, 0, 0, 1], 't': [0, 0, 0]},
           {'key': 'top-plate', 'm': [1, 0, 0, 0, 1, 0, 0, 0, 1], 't': [0, 0, 4 + STANDOFF_H]},
           {'key': 'gps-tray', 'm': [1, 0, 0, 0, 1, 0, 0, 0, 1], 't': [0, -45, 6 + STANDOFF_H]}]
    for sx in (-1, 1):   # camera plates stand on edge: part x -> drone y, part y -> drone z, thickness -> drone x
        asm.append({'key': 'camera-plate', 'm': [0, 0, 1, 1, 0, 0, 0, 1, 0], 't': [sx * cx - 1, CAM_Y, 4]})
    for x, y in MOTORS:
        asm.append({'key': 'foot', 'm': [1, 0, 0, 0, 1, 0, 0, 0, 1], 't': [round(x * 0.72, 2), round(y * 0.72, 2), -9], 'opt': 'feet'})
        th = math.atan2(y, x) - math.pi / 4; c, s_ = math.cos(th), math.sin(th)
        asm.append({'key': 'prop-guard', 'm': [round(c, 5), round(-s_, 5), 0, round(s_, 5), round(c, 5), 0, 0, 0, 1], 't': [round(x, 2), round(y, 2), -3], 'opt': 'guards'})
    meta['assembly'] = asm
    # bought parts, shown as simple shapes: [kind, x, y, z, size...]
    meta['bought'] = [['standoff', x, y, 4, 2.5, STANDOFF_H] for x, y in STANDOFF] + \
        [['motor', x, y, 4, 9, 14] for x, y in MOTORS] + [['prop', x, y, 18.5, PROP_R] for x, y in MOTORS] + \
        [['box', 0, 0, 7, 30, 30, 7, 'Flight controller and ESC (AIO)'], ['box', 0, CAM_Y + 1, 5, 19, 19, 19, 'Camera'],
         ['box', 0, -6, 6 + STANDOFF_H, 31, 60, 24, 'Battery, 4S 650 mAh'], ['box', 0, -45, 8 + STANDOFF_H, 18, 18, 6, 'GPS and compass']]
    (OUT / 'parts.json').write_text(json.dumps(meta, indent=1))

if __name__ == '__main__':
    main()
