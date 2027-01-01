"""The scientists have no portraits: each gets the thing they found, drawn here and set in the same red hexagons as the busts.
`python3 tools/science_emblems.py` writes assets/hex_<slug>.png, assets/hexl/<slug>.webp and assets/hexl/sm/<slug>.webp"""
import math, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[1]; W, H = 740, 860; S = 2
cos, sin, pi = math.cos, math.sin, math.pi
Y, X = np.mgrid[0:H, 0:W].astype(float)
class C:
    def __init__(s): s.i = Image.new('L', (W * S, H * S), 0); s.d = ImageDraw.Draw(s.i)
    def ln(s, p, v=230, w=8): s.d.line([(x * S, y * S) for x, y in p], fill=v, width=int(w * S), joint='curve')
    def el(s, x, y, rx, ry=None, v=230, w=0): ry = ry or rx; b = [(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S]; s.d.ellipse(b, outline=v, width=int(w * S)) if w else s.d.ellipse(b, fill=v)
    def po(s, p, v=230): s.d.polygon([(x * S, y * S) for x, y in p], fill=v)
    def re(s, x, y, w, h, v=230): s.d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=v)
    def ball(s, x, y, r, lx=-.5, ly=-.6, hi=255, lo=35, tex=None):
        a = np.asarray(s.i.resize((W, H), Image.LANCZOS)).astype(float).copy(); u, v = (X - x) / r, (Y - y) / r; q = 1 - u * u - v * v; m = q > 0; z = np.sqrt(np.clip(q, 0, 1)); l = np.clip(-(u * -lx + v * -ly) * -1 + z * .62, 0, 1); b = lo + (hi - lo) * np.clip(u * lx + v * ly + z * .62, 0, 1)
        if tex is not None: b = b * tex(u, v, z)
        a[m] = np.clip(b[m], 0, 255); s.i = Image.fromarray(a.astype('uint8')).resize((W * S, H * S)); s.d = ImageDraw.Draw(s.i)
    def arr(s, f): a = np.maximum(np.asarray(s.i.resize((W, H))), np.clip(f(X, Y), 0, 255)); s.i = Image.fromarray(a.astype('uint8')).resize((W * S, H * S)); s.d = ImageDraw.Draw(s.i)
def archimedes(c):
    c.ln([(60, 330), (680, 330)], 240, 14); c.po([(300, 345), (240, 470), (360, 470)], 200); c.ln([(130, 330), (130, 430)], 150, 5); c.ln([(610, 330), (610, 420)], 150, 5); c.ball(130, 520, 92); c.re(535, 420, 150, 200, 120); c.re(535, 420, 50, 200, 230); c.re(585, 420, 45, 200, 180)
def bacon(c):
    for k in range(9): r = 60 + k * 34; c.el(370, 430, r * .55, r, 250 - k * 20, 9)
    c.el(370, 430, 26, 40, 255)
def galilei(c):
    c.ball(370, 430, 170, tex=lambda u, v, z: .72 + .28 * np.sin(v * 17 + np.sin(u * 5) * .7)); [c.ball(x, y, r) for x, y, r in ((40, 455, 20), (135, 440, 15), (610, 418, 26), (700, 405, 17))]
def harvey(c):
    def f(x, y):
        u, v = (x - 370) / 250, -(y - 440) / 250; h = (u * u + v * v - .9) ** 3 - u * u * v ** 3; return np.where(h < 0, 70 + 170 * np.clip(.75 - u * .5 + v * .4 + .25 * np.sin(9 * u + 6 * np.sin(v * 3)), 0, 1), 0)
    c.arr(f); [c.ln(p, 240, w) for p, w in (([(340, 260), (330, 180), (350, 90)], 44), ([(420, 260), (470, 190), (540, 150)], 34), ([(300, 270), (230, 200), (200, 130)], 28))]
def hooke(c):
    R = random.Random(3)
    for r in range(9):
        for q in range(8): x = 70 + q * 86 + (43 if r % 2 else 0); y = 130 + r * 75; 0 if (x - 370) ** 2 + (y - 430) ** 2 > 330 ** 2 else c.po([(x + 46 * cos(pi / 3 * k + .5) * R.uniform(.82, 1), y + 42 * sin(pi / 3 * k + .5) * R.uniform(.82, 1)) for k in range(6)], R.randint(110, 250))
    c.el(370, 430, 345, v=230, w=12)
def huygens(c):
    c.arr(lambda x, y: (128 + 125 * np.cos(np.hypot(x - 210, y - 430) * .19) * .5 + 125 * np.cos(np.hypot(x - 530, y - 430) * .19) * .5) * (np.hypot(x - 370, y - 430) < 340))
def newton(c):
    c.po([(370, 210), (560, 560), (180, 560)], 120); c.ln([(370, 210), (560, 560), (180, 560), (370, 210)], 250, 10); c.ln([(0, 500), (272, 400)], 255, 14); [c.po([(468, 392 + k * 6), (740, 400 + k * 46), (740, 440 + k * 46), (468, 397 + k * 6)], 250 - k * 27) for k in range(7)]
def hutton(c):
    for k in range(12): c.po([(40, 470 + k * 30)] + [(x, 470 + k * 30 + 16 * sin(x * .012 + k * .5)) for x in range(40, 701, 20)] + [(x, 498 + k * 30 + 16 * sin(x * .012 + k * .5)) for x in range(700, 39, -20)], 90 + (k * 53) % 160)
    for k in range(9): x = 90 + k * 64; c.po([(x, 460), (x + 90, 130 + k * 12), (x + 128, 130 + k * 12), (x + 38, 460)], 80 + (k * 71) % 170)
def lavoisier(c):
    c.ln([(370, 130), (370, 720)], 240, 16); c.ln([(110, 240), (630, 240)], 250, 14); c.el(370, 240, 24, v=255); [(c.ln([(x, 240), (x - 90, 500)], 170, 5), c.ln([(x, 240), (x + 90, 500)], 170, 5), c.d.pieslice([(x - 105) * 2, 440 * 2, (x + 105) * 2, 570 * 2], 0, 180, fill=220)) for x in (130, 610)]; c.re(240, 715, 260, 30, 230); c.ball(130, 455, 46); c.re(575, 420, 70, 80, 190)
def faraday(c):
    def f(x, y):
        v = (y - 120) / 330; w = 92 * np.sin(np.clip(v, 0, 1) * pi) ** .8 * (.35 + .75 * np.clip(v, 0, 1)); u = np.abs(x - 370 + 8 * np.sin(y * .02)); return np.where((v > 0) & (v < 1) & (u < w), 255 - 150 * (u / (w + 1)) ** 2 - 120 * np.exp(-((v - .86) / .1) ** 2), 0)
    c.arr(f); c.ln([(370, 410), (372, 480)], 90, 8); c.re(290, 480, 160, 290, 190); c.re(290, 480, 50, 290, 240); c.el(370, 480, 80, 20, 150)
def lyell(c):
    p = [(370, 90), (470, 230), (520, 430), (480, 650), (370, 770), (265, 640), (225, 420), (275, 220)]; c.po(p, 110); R = random.Random(5); q = [(370, 200), (430, 330), (440, 480), (380, 630), (320, 500), (310, 330)]
    for i in range(8): a, b = p[i], p[(i + 1) % 8]; j = q[i * 6 // 8]; c.po([a, b, q[((i + 1) * 6 // 8) % 6], j], R.randint(90, 250))
    c.po(q, 215); c.ln(q + q[:1], 60, 4)
def darwin(c):
    R = random.Random(11)
    def br(x, y, a, l, w, d):
        X2, Y2 = x + l * cos(a), y + l * sin(a); c.ln([(x, y), (X2, Y2)], 120 + d * 17, w)
        if d < 8 and l > 16:
            for s in ((-.42, .32) if R.random() < .85 else (-.1,)): br(X2, Y2, a + s + R.uniform(-.16, .16), l * R.uniform(.74, .87), max(3, w * .74), d + 1)
        elif d < 8: c.el(X2, Y2, 7, v=255)
    br(370, 800, -pi / 2, 150, 26, 0)
def snow(c):
    c.re(300, 210, 120, 500, 190); c.re(300, 210, 38, 500, 245); c.el(360, 205, 72, 42, 230); c.el(360, 160, 22, v=250); c.ln([(415, 330), (540, 330), (545, 400)], 220, 34); c.ln([(300, 290), (190, 250), (150, 520)], 235, 20); c.el(150, 530, 22, v=250); c.re(240, 705, 240, 50, 210); [c.el(545, 440 + k * 52, 10 + k * 2, 17 + k * 2, 255 - k * 25) for k in range(5)]
def lovelace(c):
    R = random.Random(7); c.po([(120, 90), (640, 90), (640, 790), (60, 790), (60, 160)], 205)
    for r in range(12):
        for q in range(9): 0 if R.random() < .42 else c.re(105 + q * 58, 190 + r * 48, 30, 32, 0)
def boole(c):
    c.el(260, 430, 205, v=150); c.el(480, 430, 205, v=150); a = np.hypot(X - 260, Y - 430) < 205; b = np.hypot(X - 480, Y - 430) < 205; c.arr(lambda x, y: np.where(a & b, 255, 0)); c.el(260, 430, 205, v=240, w=9); c.el(480, 430, 205, v=240, w=9); c.re(357, 350, 26, 160, 0)
def tyndall(c):
    c.re(70, 340, 600, 190, 70); c.po([(70, 395), (670, 300), (670, 570), (70, 475)], 150); R = random.Random(2); [c.el(R.randint(80, 660), R.randint(345, 525), R.choice((3, 4, 6, 9)), v=255) for _ in range(150)]; c.ln([(70, 340), (670, 340)], 240, 8); c.ln([(70, 530), (670, 530)], 240, 8); c.el(70, 435, 24, 95, 230, 8); c.el(670, 435, 24, 95, 230, 8)
def mendel(c): [c.ball(x, y, 120, tex=(lambda u, v, z: .5 + .5 * (np.sin(u * 13 + np.sin(v * 9) * 2) * np.sin(v * 11) > -.35)) if k == 3 else None) for k, (x, y) in enumerate(((215, 290), (525, 290), (215, 590), (525, 590)))]
def pasteur(c):
    c.ball(300, 570, 200, lo=60, tex=lambda u, v, z: np.where(v > .05, 1, .42)); p = [(300, 390), (300, 250), (330, 190), (420, 200), (480, 300), (540, 400), (620, 380), (650, 270)]; c.ln(p, 240, 46); c.ln(p, 60, 28)
def wallace(c):
    c.el(370, 480, 180, 250, 200); c.po([(200, 420), (540, 420), (520, 300), (220, 300)], 235); c.el(370, 215, 95, 75, 215); c.ln([(370, 420), (370, 728)], 40, 7); [c.el(370 + s * 80, 500 + k * 75, 30, 22, 70) for s in (-1, 1) for k in range(3)]
    for s in (-1, 1):
        for k, (y, e) in enumerate(((370, 260), (480, 480), (590, 690))): c.ln([(370 + s * 160, y), (370 + s * 265, y - 40 + k * 30), (370 + s * 320, e)], 220, 15)
        c.ln([(370 + s * 40, 160), (370 + s * 110, 70), (370 + s * 210, 50)], 220, 9)
def huxley(c):
    for k, (x, h) in enumerate(((70, 330), (200, 390), (335, 430), (475, 510), (610, 600))): v = 110 + k * 34; b = 750; c.el(x + 30, b - h, 40 + k * 2, 46, v); c.ln([(x + 25, b - h + 40), (x + 30 - (4 - k) * 9, b - h * .45)], v, 52 - k * 3); c.ln([(x + 30 - (4 - k) * 9, b - h * .45), (x, b)], v, 20); c.ln([(x + 30 - (4 - k) * 9, b - h * .45), (x + 62, b)], v, 20); c.ln([(x + 30, b - h + 90), (x + 74, b - h * (.3 + k * .05))], v, 16)
def poincare(c):
    x, y, z = .1, 0, 0; p = []
    for i in range(5200): dx, dy, dz = 10 * (y - x), x * (28 - z) - y, x * y - 8 / 3 * z; x += dx * .006; y += dy * .006; z += dz * .006; p.append((370 + x * 16, 760 - z * 14.5))
    c.ln(p[200:], 215, 2.4)
def planck(c): [c.re(60 + k * 78, 740 - (k + 1) * 78, 78 * (8 - k), 66, 80 + k * 22) for k in range(8)]
def arrhenius(c):
    c.ball(370, 470, 190, tex=lambda u, v, z: .6 + .4 * (np.sin(u * 5 + 2 * np.sin(v * 4)) + np.sin(v * 7 + u * 3) > .2)); [c.el(370, 470, 215 + k * 32, v=210 - k * 48, w=7) for k in range(4)]
    for k in range(5): a = -pi / 2 + (k - 2) * .5; c.ln([(370 + 200 * cos(a), 470 + 200 * sin(a)), (370 + 330 * cos(a + .1), 470 + 330 * sin(a + .1)), (370 + 205 * cos(a + .22), 470 + 205 * sin(a + .22))], 255, 7)
def curie(c):
    c.arr(lambda x, y: np.clip(330 * np.exp(-(np.hypot(x - 370, y - 430) / 120)), 0, 255)); [c.ln([(370 + 120 * cos(a), 430 + 120 * sin(a)), (370 + r * cos(a), 430 + r * sin(a))], 235, 6) for a, r in ((k * pi / 18, 330 if k % 3 == 0 else 220) for k in range(36))]
def rutherford(c):
    c.ball(370, 430, 34); [c.el(370 + 320 * cos(a) * 1, 430, 1) for a in (0,)]
    for k in range(3):
        a = k * pi / 3; c.ln([(370 + 330 * cos(t) * cos(a) - 105 * sin(t) * sin(a), 430 + 330 * cos(t) * sin(a) + 105 * sin(t) * cos(a)) for t in np.linspace(0, 2 * pi, 90)], 215, 8); t = 1 + k * 2; c.ball(370 + 330 * cos(t) * cos(a) - 105 * sin(t) * sin(a), 430 + 330 * cos(t) * sin(a) + 105 * sin(t) * cos(a), 20)
def einstein(c):
    for k in range(-9, 10):
        for o in (0, 1):
            p = []
            for t in np.linspace(-1, 1, 90): u, v = (k / 9, t) if o else (t, k / 9); d = math.hypot(u, v); q = .55 * math.exp(-(d / .34) ** 2); p.append((370 + 360 * u + 90 * v * .2, 330 + 190 * v + q * 430))
            c.ln(p, 170, 4)
    c.ball(370, 400, 78)
def eddington(c):
    c.arr(lambda x, y: np.clip(420 * np.exp(-(np.hypot(x - 370, y - 430) - 175) / 62) * (.62 + .38 * np.cos(np.arctan2(y - 430, x - 370) * 7 + 1)), 0, 255) * (np.hypot(x - 370, y - 430) > 172)); R = random.Random(4); [c.el(370 + r * cos(a), 430 + r * sin(a), R.choice((5, 7, 9)), v=255) for a, r in ((R.uniform(0, 6.28), R.uniform(300, 370)) for _ in range(16))]
def dots(i, w, h, step):
    a = np.asarray(i.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(step * .18))).astype(float) / 255; o = Image.new('RGBA', (w * 3, h * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(o); r = 0; y = step / 2
    while y < h:
        x = step / 2 + (step / 2 if r % 2 else 0)
        while x < w:
            b = a[int(y), int(x)]
            if b > .07: q = step * (.2 + .36 * min(1, b * 1.05)); k = .55 + .45 * b; d.polygon([((x + q * cos(pi / 3 * t + pi / 6)) * 3, (y + q * sin(pi / 3 * t + pi / 6)) * 3) for t in range(6)], fill=(int(255 * k), int(42 * k), int(46 * k), 255))
            x += step
        y += step * .866; r += 1
    return o.resize((w, h), Image.LANCZOS)
if __name__ == '__main__':
    sh = Image.new('RGB', (9 * 210, 3 * 246), (20, 8, 8)); n = 0; alias = {'galilei': 'galileo'}
    for name in 'archimedes bacon galilei harvey hooke huygens newton hutton lavoisier faraday lyell darwin snow lovelace boole tyndall mendel pasteur wallace huxley poincare planck arrhenius curie rutherford einstein eddington'.split():
        c = C(); globals()[name](c); slug = alias.get(name, name); im = dots(c.i, W, H, 8.6); im.save(ROOT / f'assets/hex_{slug}.png', optimize=True); im.save(ROOT / f'assets/hexl/{slug}.webp', quality=88, method=6); s = im.copy(); s.thumbnail(Image.open(ROOT / 'assets/hexl/sm/locke.webp').size); s.save(ROOT / f'assets/hexl/sm/{slug}.webp', quality=86, method=6); t = im.resize((206, 239), Image.LANCZOS); sh.paste(t, (n % 9 * 210, n // 9 * 246), t); n += 1
    sh.save('/tmp/emb.png')
