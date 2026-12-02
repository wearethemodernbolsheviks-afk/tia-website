"""The Flag of the International Proletarian Republic: the pulsar map of the Pioneer plaque, simplified, in black on red.
Line directions and lengths are taken from the owner's design (lengths in flag heights, angles in degrees, y down).
Writes tools/flag/flag_ipr.svg; with an argument, also a 3 x 5 ft print file (5400 x 3240)."""
import subprocess, sys, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
H0 = 446
LINES = [(-53, 253), (-47.5, 100), (-68, 104), (-98.5, 142), (-145, 111), (-15.5, 124), (17, 211), (47.5, 88),
         (58.3, 231), (57.6, 228), (95, 144), (129, 89), (163, 95), (175.5, 157), (178, 146)]


def svg(W=1500, H=900):
    hx, hy, k, sw = W * 172 / 596, H * 0.5, H / H0, H * 0.0068
    d = [f'M{hx:.1f} {hy:.1f}H{W}']
    for a, L in LINES:
        r = math.radians(a)
        d.append(f'M{hx:.1f} {hy:.1f}L{hx + L * k * math.cos(r):.1f} {hy + L * k * math.sin(r):.1f}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" fill="#EC0A0A"/>'
            f'<path d="{"".join(d)}" stroke="#000000" stroke-width="{sw:.2f}" stroke-linecap="round" fill="none"/></svg>')


out = ROOT / 'tools' / 'flag' / 'flag_ipr.svg'
out.write_text(svg())
if len(sys.argv) > 1:
    big = out.with_name('flag_ipr_3x5.svg')
    big.write_text(svg(5400, 3240))
    subprocess.run(['rsvg-convert', '-o', sys.argv[1], str(big)], check=True)
    big.unlink()

if len(sys.argv) > 2:   # shop picture: python3 make_flag.py print.png assets/flag_ipr.webp
    from PIL import Image, ImageDraw, ImageFilter
    tmp = out.with_name('_f.png')
    subprocess.run(['rsvg-convert', '-w', '1000', '-h', '600', '-o', str(tmp), str(out)], check=True)
    f = Image.open(tmp).convert('RGBA'); tmp.unlink()
    w, h = f.size
    wave = Image.new('RGBA', (w, h + 80), (0, 0, 0, 0))
    for x in range(w):
        a = x / w
        col = f.crop((x, 0, x + 1, h))
        shade = 0.84 + 0.16 * math.cos(a * math.pi * 1.6)
        col = Image.eval(col.convert('RGB'), lambda v: int(v * shade)).convert('RGBA')
        wave.paste(col, (x, 40 + int(28 * math.sin(a * math.pi * 1.6) * a)))
    bg = Image.new('RGBA', (1200, 1200), (242, 242, 242, 255))
    sh = Image.new('RGBA', wave.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 70), (0, 0), wave); sh = sh.filter(ImageFilter.GaussianBlur(18))
    x0, y0 = 150, 260
    bg.alpha_composite(sh, (x0 + 14, y0 + 22)); bg.alpha_composite(wave, (x0, y0))
    d = ImageDraw.Draw(bg)
    d.rectangle([x0 - 24, y0 + 6, x0 - 8, 1080], fill=(176, 141, 62)); d.ellipse([x0 - 30, y0 - 14, x0 - 2, y0 + 14], fill=(196, 160, 72))
    d.rectangle([x0 - 70, 1080, x0 + 38, 1100], fill=(176, 141, 62))
    bg.convert('RGB').save(sys.argv[2], quality=88)
