"""Hexagon versions of the pictures the site shows as cards: each picture redrawn as a mosaic of hexagons,
every cell filled with the average colour under it, on black. Run by hand after adding or changing a picture:
    python3 tools/hexify_images.py
Writes assets/games/hex/thumb_*.webp and assets/hex/thumb_*.webp next to the originals (which stay for sharing cards)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
JOBS = [(ROOT / 'assets' / 'games', 'thumb_*.webp', ROOT / 'assets' / 'games' / 'hex'),
        (ROOT / 'assets', 'thumb_*.jpg', ROOT / 'assets' / 'hex')]


def hexify(src, cells_across=72, out_w=960):
    im = src.convert('RGB')
    W = out_w; H = round(im.height * W / im.width)
    im = im.resize((W, H), Image.LANCZOS)
    blur = im.filter(ImageFilter.BoxBlur(3))      # the colour under each cell, averaged
    R = W / cells_across / math.sqrt(3)
    w = math.sqrt(3) * R
    out = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(out)
    row, y = 0, 0.0
    while y < H + R:
        x = (w / 2 if row % 2 else 0)
        while x < W + w:
            c = blur.getpixel((max(0, min(W - 1, int(x))), max(0, min(H - 1, int(y)))))
            d.polygon([(x + (R - 0.7) * math.cos(math.radians(60 * i + 30)), y + (R - 0.7) * math.sin(math.radians(60 * i + 30))) for i in range(6)], fill=c)
            x += w
        y += 1.5 * R; row += 1
    return out


n = 0
for folder, pat, dest in JOBS:
    dest.mkdir(exist_ok=True)
    for f in sorted(folder.glob(pat)):
        out = dest / (f.stem + '.webp')
        if out.exists() and out.stat().st_mtime >= f.stat().st_mtime:
            continue
        hexify(Image.open(f)).save(out, 'WEBP', quality=82, method=6)
        n += 1
print(n, 'pictures hexified')
