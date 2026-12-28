"""The site's default sharing card (1200x630): Invariance Text type, the hex bust of Marx, the globe emblem."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, RED, IV, MUTED = 1200, 630, (255, 42, 42), (237, 230, 220), (171, 160, 151)
MG = str(ROOT / 'assets' / 'fonts' / 'Monogrid.ttf')
def mg(s): return ImageFont.truetype(MG, s)

im = Image.new('RGB', (W, H), (0, 0, 0))
d = ImageDraw.Draw(im)
# faint grid
for x in range(0, W, 30): d.line([(x, 0), (x, H)], fill=(14, 14, 14))
for y in range(0, H, 30): d.line([(0, y), (W, y)], fill=(14, 14, 14))
# bust, right
b = Image.open(ROOT / 'assets' / 'marx_hex.webp').convert('RGBA')
bh = 600; b = b.resize((round(b.width * bh / b.height), bh), Image.LANCZOS)
im.paste(b, (W - b.width + 20, H - bh + 30), b)
# wordmark
g = Image.open(ROOT / 'assets' / 'emblem_globe.webp').convert('RGBA')
g = g.resize((round(g.width * 34 / g.height), 34), Image.LANCZOS)
im.paste(g, (56, 50), g)
d.text((56 + g.width + 16, 67), 'TECHNICAL INVARIANCE AUTHORITY', font=mg(22), fill=IV, anchor='lm')
# headline
f = mg(76)
y = 150
for line, col in [('AN OPEN', IV), ('ARCHIVE OF', IV), ('WORLD', RED), ('MARXISM', RED)]:
    d.text((52, y), line, font=f, fill=col, stroke_width=2, stroke_fill=col); y += 84
# rule + footer line
d.line([(56, 516), (640, 516)], fill=RED, width=3)
d.polygon([(56, 506), (70, 516), (56, 516)], fill=RED)
d.text((56, 548), 'READ / LISTEN / DOWNLOAD / OFFLINE APP', font=mg(20), fill=MUTED, anchor='lm')
d.text((56, 582), 'INVARIANCETECH.INFO', font=mg(20), fill=RED, anchor='lm')
# cut corners
d.polygon([(0, 0), (34, 0), (0, 34)], fill=RED)
d.polygon([(W, H), (W - 34, H), (W, H - 34)], fill=RED)
im.save(ROOT / 'assets' / 'og_tia_v2.png', optimize=True)
