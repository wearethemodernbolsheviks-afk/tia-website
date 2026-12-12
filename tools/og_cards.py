"""Link-preview cards. Every page still pointing at the generic site card gets its own 1200×630 card with its title,
so a link pasted into X, YouTube, Telegram or a chat shows what it is. Cards are named by a hash of their text and only
drawn when missing. The 743 Marx-Engels-Werke pages and the side-by-side pages share one card per collection.
Run after every page is built:  python3 tools/og_cards.py
"""
import hashlib
import html
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://invariancetech.info'
GENERIC = '/assets/og_tia_v2.png'
OUT = ROOT / 'assets' / 'og' / 'p'
F = ROOT / 'assets' / 'fonts'
RED, INK, MUTE, BG = (255, 42, 42), (241, 238, 234), (138, 128, 122), (10, 10, 10)

SECTION = {'archive': 'Archive', 'uprisings': 'Anatomy of an uprising', 'spectre': 'Spectre', 'atlas': 'Atlas', 'analysis': 'Analysis', 'lab': 'Lab',
           'circle': 'Study circles', 'plan': 'Planning', 'timeline': 'Timeline', 'dispatches': 'Dispatches', 'about': 'About', 'press': 'Press',
           'librarian': 'Ask the archive', 'plates': 'Plates', 'make': 'Make history', 'shop': 'Shop', 'calculators': 'Calculators', 'arcade': 'Arcade',
           'experiments': 'Experiments', 'app': 'The app', 'share': 'Share', 'safety': 'Safety', 'strike': 'Strike map', 'unpaid': 'Unpaid labour',
           'labour': 'Labour', 'watch': 'Watch', 'toolkit': 'Toolkit', 'models': 'Models', 'futures': 'Futures'}
SHARED = {'werke': ('Marx-Engels-Werke', 'The German originals, text by text', 'Archive'),
          'compare': ('Side by side', 'The English translation beside the German original', 'Archive')}

_globe = None
_ghost = None


def ghost():
    """The globe mark large and faint, as a mask, for the right of the card."""
    global _ghost
    if _ghost is None:
        lg = Image.open(ROOT / 'assets' / 'logo_tia_full.png').convert('RGBA').crop((0, 480, 1552, 1262))
        lg = lg.resize((760, int(760 * lg.height / lg.width)), Image.LANCZOS)
        _ghost = lg.getchannel('A').point(lambda a: a * 0.16)
    return _ghost


def globe():
    global _globe
    if _globe is None:
        lg = Image.open(ROOT / 'assets' / 'logo_tia_full.png').convert('RGBA').crop((0, 480, 1552, 1262))
        _globe = lg.resize((150, int(150 * lg.height / lg.width)), Image.LANCZOS)
    return _globe


def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def draw(title, sub, kick, path):
    im = Image.new('RGB', (1200, 630), BG); d = ImageDraw.Draw(im)
    for x in range(80, 1200, 80):
        d.line((x, 0, x, 630), fill=(20, 20, 20))
    for y in range(70, 630, 80):
        d.line((0, y, 1200, y), fill=(20, 20, 20))
    big = ghost(); im.paste(Image.new('RGB', big.size, RED), (720, 250), big)
    d.rectangle((0, 0, 14, 630), fill=RED)
    mono = ImageFont.truetype(str(F / 'JetBrainsMono.woff'), 24)
    d.text((70, 58), kick.upper(), font=mono, fill=RED)
    d.line((70 + d.textlength(kick.upper(), font=mono) + 18, 72, 70 + d.textlength(kick.upper(), font=mono) + 90, 72), fill=RED, width=2)
    size, lines = 92, []
    while size >= 50:
        f = ImageFont.truetype(str(F / 'Monogrid.ttf'), size)
        lines = wrap(d, title, f, 1060)
        if len(lines) <= 3 and all(d.textlength(l, font=f) <= 1060 for l in lines):
            break
        size -= 6
    if len(lines) > 3:
        lines = lines[:3]; lines[-1] = lines[-1].rstrip(',.;:') + '...'
    y = 130
    for l in lines:
        d.text((68, y), l, font=f, fill=(255, 255, 255)); y += int(size * 1.02)
    if sub:
        sf = ImageFont.truetype(str(F / 'SourceSerif4.woff'), 34)
        sl = wrap(d, sub, sf, 1000)[:2]
        y += 18
        for l in sl:
            d.text((70, y), l, font=sf, fill=INK); y += 46
    g = globe()
    im.paste(g, (70, 630 - 60 - g.height), g)
    d.text((240, 630 - 60 - g.height // 2 - 14), 'TECHNICAL INVARIANCE AUTHORITY', font=mono, fill=INK)
    d.text((1130, 630 - 60 - g.height // 2 - 14), 'invariancetech.info', font=mono, fill=MUTE, anchor='ra')
    im.save(path, 'JPEG', quality=80, optimize=True, progressive=True)


def card_for(rel, s):
    parts = rel.split('/')
    if len(parts) >= 3 and parts[0] == 'archive' and parts[1] in SHARED:
        return SHARED[parts[1]]
    m = re.search(r'<meta property="og:title" content="([^"]+)"', s)
    t = html.unescape(m.group(1)) if m else 'Technical Invariance Authority'
    bits = [b.strip() for b in t.split(' · ')]
    bits = [b for b in bits if b not in ('TIA', 'TIA Archive', 'Technical Invariance Authority')]
    if not bits:
        return None
    kick = SECTION.get(parts[0], 'Technical Invariance Authority') if len(parts) > 1 else 'Technical Invariance Authority'
    title = bits[0]
    rest = [b for b in bits[1:] if b != kick]
    sub = ' · '.join(rest)
    def cut(x):
        return x[len(title):].lstrip(' ,:;–-') if x.lower().startswith(title.lower()) else x
    if parts[0] == 'archive' and len(parts) == 3 and not sub:
        sub = 'Works, life and influence'
    if not sub:
        md = re.search(r'<meta property="og:description" content="([^"]+)"', s)
        if md:
            dsc = cut(html.unescape(md.group(1)))
            dsc = dsc[:1].upper() + dsc[1:]
            sub = dsc if len(dsc) < 110 else dsc[:dsc.rfind(' ', 0, 105)] + '…'
    return title, sub, kick


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    made = changed = 0
    for f in ROOT.glob('**/index.html'):
        rel = str(f.relative_to(ROOT)).replace('\\', '/')
        if rel.startswith(('node_modules', 'tools', 'content', 'embed/', 'proto/')) or rel == 'index.html':
            continue
        s = f.read_text(encoding='utf-8')
        if SITE + GENERIC not in s[:30000]:
            continue
        c = card_for(rel, s)
        if not c:
            continue
        name = hashlib.sha1('|'.join(c).encode()).hexdigest()[:14] + '.jpg'
        p = OUT / name
        if not p.exists():
            draw(*c, p); made += 1
        s = s.replace(SITE + GENERIC, f'{SITE}/assets/og/p/{name}')
        f.write_text(s, encoding='utf-8'); changed += 1
    print(f'og cards: {made} drawn, {changed} pages pointed at their own card')


if __name__ == '__main__':
    build()
