"""Turns four plates into the density maps the strokes are cut from. A map is 480 by 270 bytes: 0 is bare ground, 255 is as many strokes as we've got."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
A = Path(__file__).resolve().parents[3] / 'assets'; OUT = Path(__file__).parent; W, H = 480, 270


def smooth(a, r): return np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(r)), float) / 255


def fit(a, m, box, eq=True, gamma=1.0, floor=.12, top=.95):
    """shade inside the mask, spread to the full range, laid into the box on a bare sheet"""
    v = a[m > .5]; lo, hi = np.percentile(v, 3), np.percentile(v, 97); d = 1 - np.clip((a - lo) / (hi - lo), 0, 1); d = (floor + (top - floor) * d ** gamma) * m
    x, y, w, h = box; out = np.zeros((H, W)); im = np.asarray(Image.fromarray(np.float32(d)).resize((w, h), Image.LANCZOS))
    X0, Y0 = max(x, 0), max(y, 0); X1, Y1 = min(x + w, W), min(y + h, H); out[Y0:Y1, X0:X1] = im[Y0 - y:Y1 - y, X0 - x:X1 - x]; return np.clip(out, 0, 1)


def fill(m):
    """close the holes: whatever can't be reached from the edge of the sheet belongs to the figure"""
    im = Image.fromarray(np.uint8(np.pad(m > .5, 1) * 255)).convert('L').copy(); ImageDraw.floodfill(im, (0, 0), 128); return (np.asarray(im)[1:-1, 1:-1] != 128).astype(float)


def biggest(m):
    """only the largest piece"""
    im = Image.fromarray(np.uint8(m > .5) * 255).resize((m.shape[1] // 4, m.shape[0] // 4), 0).copy(); best = (0, None); a = np.array(im)
    while (a == 255).any():
        y, x = np.argwhere(a == 255)[0]; im = Image.fromarray(a).copy(); ImageDraw.floodfill(im, (int(x), int(y)), 77); a = np.array(im); n = (a == 77).sum()
        if n > best[0]: best = (n, a == 77)
        a[a == 77] = 0
    return np.asarray(Image.fromarray(np.uint8(best[1]) * 255).resize((m.shape[1], m.shape[0]), Image.BILINEAR), float) / 255 * m


def save(n, d): Image.fromarray(np.uint8(d * 255)).save(OUT / f'{n}.png'); (OUT / f'{n}.map').write_bytes(np.uint8(d * 255).tobytes())


def main():
    p = Image.open(A / 'bgp/p_nine_days.webp').convert('RGB'); k = np.asarray(p, float) / 255; r, g, b = k[..., 0], k[..., 1], k[..., 2]; H0, W0 = r.shape
    m = ((r > .3) & (r > b * 1.15)).astype(float); m[int(H0 * .915):] = 0; m = biggest(fill((smooth(m, 4) > .45).astype(float))); ys, xs = np.where(m > .5)
    s = np.s_[ys.min():ys.max(), xs.min():xs.max()]; mm = smooth(m, 1)[s]; a = (r * 1.0 + g * 1.2)[s]; q = mm.shape; hh = 266; w = int(hh * q[1] / q[0]); save('moon', fit(smooth(a / a.max(), 1.6), mm, (W - w - 30, 2, w, hh), gamma=.8, floor=.3, top=1))
    p = Image.open(A / 'bgp/p_mon_marx_chemnitz.webp').convert('RGB'); k = np.asarray(p, float) / 255; H0, W0 = k.shape[:2]
    c = k[int(H0 * .155):int(H0 * .49), int(W0 * .245):int(W0 * .575)]; lum = c.mean(2); m = (lum < .52).astype(float); m = (smooth(m, 4) > .5).astype(float); hh = 262; w = int(hh * c.shape[1] / c.shape[0])
    save('head', fit(smooth(lum, 1), smooth(m, 2), (W - w - 16, 8, w, hh), gamma=.95, floor=.16, top=1))
    p = ImageOps.autocontrast(Image.open(A / 'bgp/p_mon_worker_kolkhoz.webp').convert('L')); a = np.asarray(p, float) / 255; H0, W0 = a.shape; m = (a < .47).astype(float); m[:, :int(W0 * .27)] = 0; m[:, int(W0 * .87):] = 0
    m = biggest((smooth(m, 2) > .45).astype(float)); hh = 296; w = int(hh * W0 / H0); save('two', fit(smooth(a, 1), smooth(m, 1.5), (W - w + 26, -4, w, hh), gamma=.9, floor=.2, top=1))
    p = Image.open(A / 'bgp/p_mon_lenin_head.webp').convert('RGB'); k = np.asarray(p, float) / 255; H0, W0 = k.shape[:2]; c = k[int(H0 * .02):int(H0 * .8), :int(W0 * .6)]; lum = c[..., 0] * .7 + c[..., 1]; m = biggest(fill((smooth((c[..., 0] > .42).astype(float), 3) > .5).astype(float)))
    hh = 300; w = int(hh * c.shape[1] / c.shape[0]); d = fit(smooth(lum / lum.max(), 1.6), smooth(m, 1.5), (0, 0, w, hh), gamma=1.1, floor=.16, top=1)[:, ::-1]; save('face', d)


main()
