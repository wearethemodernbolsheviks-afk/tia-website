"""The Art Deco look of invariancetech.info: pure black, bright red type, Rajdhani, a double frame,
stepped corners, triple rules, and one colour for each Marxist tendency, group, collection and game.

Imported by build_archive.py. Standard library only.
"""
import math
import re

BG, RED, DIM, LINE, FAINT, SLAB, PANEL = '#000000', '#FF2A2A', '#D9605A', '#5C0D0D', '#3A0808', '#1C0303', '#0B0101'
IVORY = '#F3EDE5'          # written one step off #F2ECE4 so the old-palette remap below never touches it

FONTS = '<link rel="stylesheet" href="/assets/fonts/fonts.css?v=1">'
FONT = "Archivo, 'Helvetica Neue', Arial, sans-serif"

# ---------------------------------------------------------------- the colour code
TEND_C = {'founders': '#FF2A2A', 'second': '#F2C14E', 'bolsheviks': '#FF6B3D', 'spartacists': '#FF4FA3',
          'western': '#B48CFF', 'council': '#34CFB0', 'left': '#4DA3FF', 'mg': IVORY, 'precursor': '#C9824A'}
TEND_ORDER = [('founders', 'Founders'), ('second', 'Second International'), ('bolsheviks', 'Bolsheviks'),
              ('spartacists', 'Spartacists'), ('western', 'Western Marxism'), ('council', 'Council communism'),
              ('left', 'Communist left'), ('mg', 'Marxistische Gruppe')]
SPECTRUM = [TEND_C[k] for k, _ in TEND_ORDER]
GROUP_C = {'philosophers': '#B48CFF', 'bourgeois-revolutions': '#FF8C42', 'economists': '#4DA3FF', 'utopians': '#34CFB0',
           'anarchists': '#B5ADA8', 'revisionists': '#F2C14E', 'orthodox-centre': IVORY, 'stalinist-line': '#C9824A',
           'chinese-line': '#FF6FB5', 'national-liberation': '#4CC96B'}
COL_C = {'the-programme': IVORY, 'marx-and-engels': '#FF2A2A', 'second-international': '#F2C14E',
         'lenin-and-october': '#FF6B3D', 'the-german-left': '#FF4FA3', 'the-communist-left': '#4DA3FF', 'beyond-europe': '#4CC96B', 'collected-works': '#E8C27A'}
GAME_C = {'plan1': '#4CC96B', 'behind-jupiter': '#4DA3FF', 'wither': '#B48CFF'}
NAV = [('I', 'Archive', '/archive/', RED), ('II', 'Atlas', '/atlas/', '#F2C14E'), ('III', 'Analysis', '/analysis/', '#FF6B3D'),
       ('IV', 'Dispatches', '/dispatches/', '#34CFB0'), ('V', 'About', '/about/', '#EDE6DC')]
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']


def spectrum_bg():
    return 'linear-gradient(90deg, ' + ', '.join(f'{c} {k * 12.5}% {(k + 1) * 12.5}%' for k, c in enumerate(SPECTRUM)) + ')'


def col_swatch(slug):
    return spectrum_bg() if slug == 'the-programme' else COL_C.get(slug, RED)


# ---------------------------------------------------------------- ornaments
def corner_svg(cls):
    return (f'<svg class="dk-c {cls}" aria-hidden="true" viewBox="0 0 90 90">'
            f'<path d="M0 0H34V6H6V34H0Z" fill="{RED}"/>'
            f'<path d="M13 90V31H22V22H31V13H90" fill="none" stroke="{RED}" stroke-width="1.5"/>'
            f'<rect x="36" y="36" width="9" height="9" transform="rotate(45 40.5 40.5)" fill="{RED}"/></svg>')


def fan_svg(w=150, r=62, step=10, c=RED):
    cx, cy = w / 2, r + 2
    rays = []
    for i, a in enumerate(range(180, 361, step)):
        rr = r if i % 2 == 0 else r * 0.72
        rays.append(f'M{cx:.1f} {cy:.1f}L{cx + rr * math.cos(math.radians(a)):.1f} {cy + rr * math.sin(math.radians(a)):.1f}')
    return (f'<svg aria-hidden="true" width="{w}" height="{cy + 1:.0f}" viewBox="0 0 {w} {cy + 1:.0f}">'
            f'<path d="{" ".join(rays)}" stroke="{c}" stroke-width="1.5"/>'
            f'<path d="M{cx - r - 8:.1f} {cy:.1f}A{r + 8} {r + 8} 0 0 1 {cx + r + 8:.1f} {cy:.1f}" fill="none" stroke="{c}" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="9" fill="{c}"/></svg>')


def arches_svg():
    """Eight arches in the tendency colours, a black half-disc and red rays behind the hero bust, on a stepped plinth."""
    cx, cy = 450, 560
    out = ['<svg class="dk-arch" aria-hidden="true" viewBox="0 0 900 592" preserveAspectRatio="xMidYMax meet">']
    for i, c in enumerate(SPECTRUM):
        r = 440 - i * 12
        out.append(f'<path d="M{cx - r} {cy}A{r} {r} 0 0 1 {cx + r} {cy}" fill="none" stroke="{c}" stroke-width="5"/>')
    out.append(f'<path d="M{cx - 346} {cy}A346 346 0 0 1 {cx + 346} {cy}Z" fill="{BG}"/>')
    rays = []
    for i, a in enumerate(range(186, 355, 6)):
        r0, r1 = 120, (338 if i % 2 == 0 else 280)
        rays.append(f'M{cx + r0 * math.cos(math.radians(a)):.1f} {cy + r0 * math.sin(math.radians(a)):.1f}'
                    f'L{cx + r1 * math.cos(math.radians(a)):.1f} {cy + r1 * math.sin(math.radians(a)):.1f}')
    out.append(f'<path d="{" ".join(rays)}" stroke="{RED}" stroke-opacity="0.45" stroke-width="2"/>')
    out.append(f'<rect x="70" y="564" width="760" height="6" fill="{RED}"/><rect x="40" y="574" width="820" height="6" fill="{RED}"/>'
               f'<rect x="10" y="584" width="880" height="6" fill="{RED}"/></svg>')
    return ''.join(out)


def dm(c=None, s=None):
    st = []
    if c:
        st.append(f'--c: {c}')
    if s:
        st.append(f'--s: {s}px')
    return f'<i class="dm" aria-hidden="true"{" style=\"" + "; ".join(st) + "\"" if st else ""}></i>'


def strip(button=False):
    spans = ''.join(f'<span style="background: {c}"></span>' for c in SPECTRUM)
    if button:
        return (f'<button type="button" class="dk-strip" aria-expanded="false" aria-controls="dk-key" '
                f'title="What the colours mean">{spans}<b class="sr">What the colours mean</b></button>')
    return f'<div class="dk-strip" aria-hidden="true">{spans}</div>'


def key_panel(groups=None):
    t = ''.join(f'<li style="--c: {TEND_C[k]}">{dm()}{n}</li>' for k, n in TEND_ORDER)
    g = ''.join(f'<li style="--c: {GROUP_C[s]}">{dm()}{n}</li>' for s, n in (groups or []))
    return (f'<div id="dk-key" class="dk-key" hidden><div class="dk-key-in">'
            f'<p class="lb">The colours</p><p>Each Marxist tendency has its own colour, on its cards, plinths, chips and timeline bars.</p>'
            f'<ul>{t}</ul>' + (f'<p class="lb" style="margin-top: 14px">Other thinkers, by group</p><ul>{g}</ul>' if g else '') +
            '<button type="button" class="dk-key-x" aria-label="Close">×</button></div></div>')


THREAD = [('Read', '/archive/', '#FF2A2A'), ('Analyse', '/analysis/', '#FF6B3D'), ('Act', '/dispatches/', '#34CFB0')]


def hexagon_svg(colour, filled=True, label=''):
    pts = '10,1 19,6 19,16 10,21 1,16 1,6'
    t = f'<text x="10" y="14.2" text-anchor="middle" font-size="7.5" font-weight="700" fill="#000000">{label}</text>' if label and filled else ''
    return f'<svg viewBox="0 0 20 22" aria-hidden="true"><polygon points="{pts}" fill="{colour if filled else "none"}" stroke="{colour}" stroke-width="1.6"/>{t}</svg>'


def thread(active=None):
    """The site's one thread as three hexagons: read the theory, see capital now, act on it. active: 0, 1, 2 or None."""
    parts = []
    for i, (name, url, c) in enumerate(THREAD):
        cur = ' aria-current="page"' if i == active else ''
        parts.append(f'<a href="{url}"{cur}>{hexagon_svg(c, active is None or i == active, ["I", "II", "III"][i])}{name}</a>')
    return '<nav class="th3" aria-label="Read, analyse, act">' + '<i></i>'.join(parts) + '</nav>'


def spaced(text, src=''):
    """A short line set word by word across the full width; the words light up in turn when it scrolls into view."""
    words = ''.join(f'<span style="transition-delay: {i * 110}ms">{w}</span>' for i, w in enumerate(text.split()))
    s = f'<span class="src" style="transition-delay: {len(text.split()) * 110}ms">→ {src}</span>' if src else ''
    return f'<p class="wsp" data-wsp>{words}{s}</p>'


def hex_loader(text=''):
    return f'<div class="hx-load" role="status"><i></i><i></i><i></i>{f"<span>{text}</span>" if text else ""}</div>'


def sec_head(num, title, line='', accent=RED, link=None, h='h2', hid=''):
    ln = f'<p class="dk-sh-l">{line}</p>' if line else ''
    lk = f'<a class="dk-sh-a" href="{link[1]}">{link[0]} →</a>' if link else ''
    i = f' id="{hid}"' if hid else ''
    n = ROMAN.index(num) + 1 if num in ROMAN else num
    no = f'{n:02d}' if isinstance(n, int) else n
    return (f'<div class="dk-sh" style="--c: {accent}"><span class="no" aria-hidden="true">{no}</span><{h}{i}>{title}</{h}>{ln}{lk}</div>')


GROUPS_FOR_KEY = [('philosophers', 'Philosophers'), ('bourgeois-revolutions', 'Bourgeois revolutions'), ('economists', 'Economists'),
                  ('utopians', 'Early socialists'), ('anarchists', 'Anarchists'), ('revisionists', 'Revisionists'),
                  ('orthodox-centre', 'Orthodox centre'), ('stalinist-line', 'Stalinist line'), ('chinese-line', 'Chinese line'),
                  ('national-liberation', 'National liberation')]


def header(active=None):
    def link(num, name, href, c):
        cur = ' aria-current="page"' if name == active else ''
        return f'<a href="{href}"{cur} style="--c: {c}">{dm()}<span class="n" aria-hidden="true">{num}</span>{name}</a>'
    left = ''.join(link(*n) for n in NAV[:3])
    right = ''.join(link(*n) for n in NAV[3:])
    search = ('<button type="button" class="dk-find" data-find aria-haspopup="dialog">'
              '<svg aria-hidden="true" viewBox="0 0 24 24" width="16" height="16"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2"/></svg>'
              '<span>Search</span><kbd>/</kbd></button>')
    cur_app = ' aria-current="page"' if active == 'App' else ''
    app = (f'<a class="dk-get" href="/app/" data-app-link{cur_app}>'
           '<svg aria-hidden="true" viewBox="0 0 24 24" width="16" height="16"><rect x="6" y="2.5" width="12" height="19" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10.5 18h3" stroke="currentColor" stroke-width="2"/></svg>'
           '<span>Get the app</span></a>')
    return f"""<header class="dk-head">
  <nav aria-label="Main" class="dk-nav">
    <div class="dk-nl" id="dk-menu-l">{left}<span class="tri" aria-hidden="true"></span></div>
    <a class="dk-logo" href="/"><img src="/assets/emblem_globe.webp" alt="" width="54" height="28"><span>Technical Invariance Authority</span></a>
    <div class="dk-nr" id="dk-menu-r"><span class="tri" aria-hidden="true"></span>{right}{search}{app}</div>
    <div class="dk-mob"><button type="button" class="dk-find dk-find-m" data-find aria-label="Search"><svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2"/></svg></button><button type="button" class="dk-burger" aria-expanded="false" aria-controls="dk-menu-l dk-menu-r" aria-label="Menu"><i></i><i></i><i></i></button></div>
  </nav>
</header>
<div class="dk-bar" aria-hidden="true" inert><a href="/" class="dk-bar-l" tabindex="-1"><img src="/assets/emblem_globe.webp" alt="" width="40" height="21"><span>TIA</span></a><nav>{''.join(f'<a href="{h}" tabindex="-1" style="--c: {c}"{" class=on" if n == active else ""}>{n}</a>' for _, n, h, c in NAV)}<button type="button" class="dk-find" data-find tabindex="-1"><span>Search</span><kbd>/</kbd></button></nav></div>
<div class="dk-pal" id="dk-pal" role="dialog" aria-modal="true" aria-label="Search everything" hidden><div class="dk-pal-in">
  <div class="dk-pal-q"><svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2"/></svg><input type="search" placeholder="Search authors, works, events, territories" aria-label="Search everything" autocomplete="off" spellcheck="false"><kbd>Esc</kbd></div>
  <ul class="dk-pal-r" role="listbox" aria-label="Results"></ul>
  <p class="dk-pal-f"><span>↑ ↓ to move · Enter to open</span><a data-full href="/archive/">Search inside the full texts →</a></p>
</div></div>"""


def footer():
    return """<footer class="dk-foot">
  <div class="dk-foot-in">
    <p class="dk-foot-n"><img src="/assets/emblem_globe.webp" alt="" width="54" height="28"><span>Technical Invariance Authority</span></p>
    <p class="dk-foot-s">An archive of world Marxism, numbers on capitalism today, and our own writing and films.</p>
    <nav aria-label="Site" class="dk-foot-nav dk-foot-cols"><div><b data-n="I" style="--hc: #FF2A2A">Read the theory</b><a href="/archive/">Archive</a><a href="/archive/galaxy/">The galaxy</a><a href="/timeline/">Timeline</a><a href="/atlas/">Atlas</a><a href="/uprisings/">Uprisings</a><a href="/app/">The app</a></div><div><b data-n="II" style="--hc: #FF6B3D">See capital now</b><a href="/analysis/">Analysis</a><a href="/spectre/capital/">The map of capital</a><a href="/spectre/chokepoints/">Chokepoints</a><a href="/spectre/strikes/">Class struggle monitor</a><a href="/plan/">Planning engine</a><a href="/calculators/">Calculators</a><a href="/spectre/">Spectre</a></div><div><b data-n="III" style="--hc: #34CFB0">Act on it</b><a href="/dispatches/">Dispatches and films</a><a href="/safety/">Protest safety</a><a href="/make/">Make a poster</a><a href="/shop/">Shop</a></div><div><b>TIA</b><a href="/about/">About</a><a href="#do-settings" data-settings>Display and language</a><a href="https://www.youtube.com/@Invariance_Tech" rel="noopener">YouTube ↗</a><a href="https://x.com/Invariance_Tech" rel="noopener">X ↗</a><a href="https://technicalinvariance.substack.com" rel="noopener">Substack ↗</a><a href="/lab/" style="opacity: 0.7">Lab</a></div></nav>
  </div>
</footer>"""


FRAME = (f'<div class="dk-frame" aria-hidden="true">{corner_svg("tl")}{corner_svg("tr")}{corner_svg("bl")}{corner_svg("br")}'
         '<i class="fd l"></i><i class="fd r"></i><i class="fd t"></i><i class="fd b"></i></div>')


# ---------------------------------------------------------------- the stylesheet
CSS = r"""@font-face { font-family: "Inter"; src: url("/assets/fonts/Inter.woff") format("woff"); font-weight: 100 900; font-display: swap; }
@font-face { font-family: "Monogrid"; src: url("/assets/fonts/Monogrid.woff?v=2") format("woff"), url("/assets/fonts/Monogrid.ttf?v=2") format("truetype"); font-weight: 100 900; font-display: swap; }

:root { --bg: #000000; --red: #FF2A2A; --dim: #D9605A; --line: #5C0D0D; --faint: #3A0808; --slab: #1C0303; --panel: #0B0101; --ivory: #F2ECE4;
  --font: Rajdhani, 'Arial Narrow', 'Roboto Condensed', sans-serif; --step: polygon(0 8px, 8px 8px, 8px 0, calc(100% - 8px) 0, calc(100% - 8px) 8px, 100% 8px, 100% calc(100% - 8px), calc(100% - 8px) calc(100% - 8px), calc(100% - 8px) 100%, 8px 100%, 8px calc(100% - 8px), 0 calc(100% - 8px)); }
html { background: #000000; -webkit-text-size-adjust: 100%; }
body { margin: 0; background: #000000; background-image: linear-gradient(rgba(255, 255, 255, 0.045) 1px, transparent 1px), linear-gradient(90deg, rgba(255, 255, 255, 0.045) 1px, transparent 1px), linear-gradient(rgba(255, 255, 255, 0.018) 1px, transparent 1px), linear-gradient(90deg, rgba(255, 255, 255, 0.018) 1px, transparent 1px); background-size: 120px 120px, 120px 120px, 24px 24px, 24px 24px; background-attachment: fixed; color: var(--red); font-family: var(--font); font-weight: 500; font-size: 19px; line-height: 1.5; font-synthesis: none; }
a { color: inherit; text-decoration: none; }
a:hover { color: #FFFFFF; }
:focus-visible { outline: 2px solid var(--ivory); outline-offset: 3px; }
img { display: block; max-width: 100%; height: auto; }
button, input, select { font-family: var(--font); }
.sr { position: absolute !important; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
.skip { position: absolute; left: -9999px; top: 24px; z-index: 120; padding: 10px 16px; background: var(--red); color: #000; font-weight: 700; }
.skip:focus { left: 28px; }
.lb, .mn { font-family: var(--font); font-weight: 600; letter-spacing: 0.22em; text-transform: uppercase; }
.lb { font-size: 14px; }
.dm { flex: none; display: inline-block; width: var(--s, 9px); height: var(--s, 9px); background: var(--c, var(--red)); transform: rotate(45deg); }
.tri { flex: 1; min-width: 20px; height: 9px; background: linear-gradient(var(--c, var(--red)), var(--c, var(--red))) 0 0/100% 1px no-repeat, linear-gradient(var(--c, var(--red)), var(--c, var(--red))) 0 4px/100% 1px no-repeat, linear-gradient(var(--c, var(--red)), var(--c, var(--red))) 0 8px/100% 1px no-repeat; }

/* the frame round every page */
.dk-page { position: relative; min-height: 100vh; padding: 22px 24px 0; box-sizing: border-box; }
.dk-frame { position: fixed; inset: 8px; z-index: 90; pointer-events: none; border: 2px solid var(--red); box-shadow: 0 0 0 9px #000000, inset 0 0 0 5px #000000; }
.dk-frame::after { content: ""; position: absolute; inset: 4px; border: 1px solid var(--red); }
.dk-c { position: absolute; width: 90px; height: 90px; }
.dk-c.tl { top: -2px; left: -2px; } .dk-c.tr { top: -2px; right: -2px; transform: scaleX(-1); }
.dk-c.bl { bottom: -2px; left: -2px; transform: scaleY(-1); } .dk-c.br { bottom: -2px; right: -2px; transform: scale(-1, -1); }
.fd { position: absolute; width: 12px; height: 12px; background: var(--red); box-shadow: 0 0 0 4px #000000; }
.fd.l { left: -7px; top: 50%; transform: translateY(-50%) rotate(45deg); } .fd.r { right: -7px; top: 50%; transform: translateY(-50%) rotate(45deg); }
.fd.t { top: -7px; left: 50%; transform: translateX(-50%) rotate(45deg); } .fd.b { bottom: -7px; left: 50%; transform: translateX(-50%) rotate(45deg); }
@media (max-width: 700px) { .dk-frame { inset: 4px; box-shadow: 0 0 0 5px #000000, inset 0 0 0 5px #000000; } .dk-c { width: 48px; height: 48px; } .fd.l, .fd.r { display: none; } .dk-page { padding: 16px 14px 0; } }
@media print { .dk-frame { display: none; } }

/* header */
.dk-head { position: relative; z-index: 20; max-width: 1360px; margin: 0 auto; padding: 18px 24px 0; }
.dk-nav { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); align-items: center; gap: 22px; font-weight: 600; font-size: 15px; letter-spacing: 0.18em; text-transform: uppercase; }
.dk-nl, .dk-nr { display: flex; align-items: center; gap: 22px; }
.dk-nav > div a { display: inline-flex; align-items: center; gap: 10px; padding: 10px 0; white-space: nowrap; }
.dk-nav > div a .dm { --s: 8px; }
.dk-nav > div a .n { opacity: 0.6; }
.dk-nav > div a[aria-current] { box-shadow: inset 0 -2px 0 var(--c); }
.dk-logo { display: flex; flex-direction: column; align-items: center; gap: 8px; text-align: center; }
.dk-logo img { width: 58px; height: auto; }
.dk-logo span { font-weight: 700; font-size: 13px; letter-spacing: 0.32em; }
.dk-strip { display: flex; gap: 4px; width: 100%; height: 5px; margin: 20px 0 0; padding: 0; border: 0; background: none; cursor: pointer; }
.dk-strip span { flex: 1; }
button.dk-strip { height: 17px; padding: 6px 0; box-sizing: border-box; }
button.dk-strip:hover span, button.dk-strip[aria-expanded="true"] span { transform: scaleY(1.6); }
.dk-key { position: absolute; left: 24px; right: 24px; top: 100%; z-index: 60; }
.dk-key-in { position: relative; max-width: 760px; margin: 10px auto 0; padding: 22px 26px 24px; background: var(--panel); border: 1px solid var(--line); box-shadow: 0 20px 60px #000; font-size: 17px; }
.dk-key ul { list-style: none; margin: 10px 0 0; padding: 0; display: flex; flex-wrap: wrap; gap: 8px 22px; font-weight: 600; font-size: 14px; letter-spacing: 0.14em; text-transform: uppercase; }
.dk-key li { display: inline-flex; align-items: center; gap: 9px; color: var(--c); }
.dk-key p { margin: 0; } .dk-key p + p { margin-top: 6px; }
.dk-key-x { position: absolute; top: 6px; right: 8px; width: 44px; height: 44px; border: 0; background: none; color: var(--red); font-size: 28px; cursor: pointer; }
@media (max-width: 1180px) {
  .dk-nav { grid-template-columns: 1fr; gap: 6px; justify-items: center; }
  .dk-logo { order: -1; }
  .dk-nl, .dk-nr { gap: 20px; justify-content: center; flex-wrap: wrap; }
  .dk-nav .tri { display: none; }
  .dk-nav > div { display: contents; }
  .dk-nav { grid-template-columns: repeat(6, auto); justify-content: center; column-gap: 24px; }
  .dk-logo { grid-column: 1 / -1; }
}
@media (max-width: 700px) { .dk-head { padding: 12px 6px 0; } .dk-nav { font-size: 13px; letter-spacing: 0.14em; grid-template-columns: repeat(3, auto); column-gap: 16px; font-size: 12px; } }

/* the slim bar that slides in once the header has scrolled away */
.dk-bar { position: fixed; top: 15px; left: 15px; right: 15px; z-index: 89; display: flex; align-items: center; justify-content: space-between; gap: 20px; padding: 10px 26px; background: rgba(0, 0, 0, 0.88); -webkit-backdrop-filter: blur(10px); backdrop-filter: blur(10px); border-bottom: 1px solid var(--line); transform: translateY(-120%); transition: transform 260ms ease; }
.dk-scrolled .dk-bar { transform: none; }
.dk-bar-l { display: flex; align-items: center; gap: 12px; font-weight: 700; font-size: 16px; letter-spacing: 0.3em; }
.dk-bar nav { display: flex; flex-wrap: wrap; gap: 6px 22px; font-weight: 600; font-size: 13px; letter-spacing: 0.18em; text-transform: uppercase; }
.dk-bar nav a { padding: 6px 0; }
.dk-bar nav a.on, .dk-bar nav a:hover { color: #FFFFFF; box-shadow: inset 0 -2px 0 var(--c); }
@media (max-width: 760px) { .dk-bar nav { display: none; } .dk-bar { left: 8px; right: 8px; top: 8px; padding: 8px 14px; } }
.dk-rv { opacity: 0; transform: translateY(28px); transition: opacity 700ms ease, transform 700ms cubic-bezier(.2, .7, .2, 1); }
.dk-rv.in { opacity: 1; transform: none; }
.dos, .dk-panel, .hm-busts a { transition: transform 220ms ease, border-color 220ms ease; }
.dos:hover, a.dk-panel:hover { transform: translateY(-4px); }
.hm-busts a:hover { transform: translateY(-6px); }

/* footer */
.dk-foot { max-width: 1360px; margin: 0 auto; padding: 96px 24px 40px; }
.dk-foot-in { display: flex; flex-direction: column; align-items: center; gap: 12px; padding-top: 40px; text-align: center; }
.dk-foot-in img { width: 40px; height: auto; }
.dk-foot-in p { margin: 0; font-size: 17px; }
.dk-foot-nav { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px 22px; margin-top: 8px; font-weight: 600; font-size: 13px; letter-spacing: 0.18em; text-transform: uppercase; }
.dk-foot-nav a { padding: 8px 0; }

/* layout */
.dk-main { max-width: 1240px; margin: 0 auto; padding: 0 24px; box-sizing: border-box; }
.wrap { max-width: 1240px; margin: 0 auto; padding-left: 24px; padding-right: 24px; box-sizing: border-box; }
@media (max-width: 700px) { .dk-main, .wrap { padding-left: 6px; padding-right: 6px; } }
.dk-sec { padding-top: 104px; display: flex; flex-direction: column; gap: 30px; scroll-margin-top: 30px; }
@media (max-width: 700px) { .dk-sec { padding-top: 72px; gap: 24px; } }
.dk-sh { display: flex; flex-direction: column; align-items: center; gap: 14px; text-align: center; }
.dk-sh-r { width: 100%; display: flex; align-items: center; gap: 16px; }
.dk-sh-r .tri { --c: inherit; }
.dk-sh .tri, .dk-sh .dm { background-color: var(--c); }
.dk-sh .tri { background: linear-gradient(var(--c), var(--c)) 0 0/100% 1px no-repeat, linear-gradient(var(--c), var(--c)) 0 4px/100% 1px no-repeat, linear-gradient(var(--c), var(--c)) 0 8px/100% 1px no-repeat; }
.dk-sh .bdg { flex: none; padding: 6px 20px; background: var(--c); color: #000; font-weight: 700; font-size: 22px; letter-spacing: 0.12em; clip-path: var(--step); }
.dk-sh h2, .dk-sh h1 { margin: 0; font-weight: 700; font-size: clamp(32px, 4vw, 50px); line-height: 1; letter-spacing: 0.14em; text-transform: uppercase; }
.dk-sh-l { margin: 0; max-width: 700px; }
.dk-sh-a { font-weight: 600; font-size: 14px; letter-spacing: 0.22em; text-transform: uppercase; padding: 6px 0; }
.dk-kick { margin: 0; display: inline-flex; align-items: center; gap: 14px; font-weight: 600; font-size: 14px; letter-spacing: 0.24em; text-transform: uppercase; }
.dk-h1 { margin: 0; font-weight: 700; font-size: clamp(54px, 9vw, 112px); line-height: 0.88; letter-spacing: 0.1em; text-transform: uppercase; }
.dk-hero { display: flex; flex-direction: column; align-items: center; gap: 24px; padding: 64px 0 8px; text-align: center; }
.dk-lede { margin: 0; max-width: 660px; font-size: 22px; }

/* panels, buttons, plinths */
.dk-panel { --c: var(--red); background: linear-gradient(var(--c), var(--c)) 0 0/8px 8px no-repeat, linear-gradient(var(--c), var(--c)) 100% 0/8px 8px no-repeat, linear-gradient(var(--c), var(--c)) 0 100%/8px 8px no-repeat, linear-gradient(var(--c), var(--c)) 100% 100%/8px 8px no-repeat, var(--panel); border: 1px solid var(--line); }
.dk-flute { height: 14px; background: repeating-linear-gradient(90deg, var(--c, var(--red)) 0 2px, transparent 2px 7px); }
.dk-btn, .btn, .au-cw, .dsp-btn { display: inline-flex; align-items: center; justify-content: center; gap: 10px; min-height: 52px; padding: 0 30px; box-sizing: border-box; border: 0; background: var(--red); color: #000000 !important; font-family: var(--font); font-weight: 700; font-size: 16px; letter-spacing: 0.18em; text-transform: uppercase; text-decoration: none; cursor: pointer; clip-path: var(--step); }
.dk-btn:hover, .btn:hover, .au-cw:hover, .dsp-btn:hover { background: #FFFFFF; color: #000000 !important; }
.dk-btn.alt, .btn.gh, .au-wk, .dsp-btn.gh { background: var(--slab); color: var(--red) !important; border: 0; font-weight: 700; font-size: 15px; letter-spacing: 0.18em; }
.dk-btn.alt:hover, .btn.gh:hover, .au-wk:hover, .dsp-btn.gh:hover { background: #3A0606; color: #FFFFFF !important; }
.au-cw small { font-weight: 600; font-size: 12px; letter-spacing: 0.14em; opacity: 0.8; }
.dk-plinth { width: 100%; height: 19px; background: linear-gradient(var(--c), var(--c)) center 0/58% 5px no-repeat, linear-gradient(var(--c), var(--c)) center 7px/78% 5px no-repeat, linear-gradient(var(--c), var(--c)) center 14px/98% 5px no-repeat; }
.dk-chips { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; }
.chip { display: inline-flex; align-items: center; gap: 9px; min-height: 42px; padding: 0 16px; border: 1px solid var(--c, var(--red)); background: transparent; color: var(--c, var(--red)); font-family: var(--font); font-weight: 600; font-size: 13px; letter-spacing: 0.16em; text-transform: uppercase; cursor: pointer; }
.chip span { color: inherit; opacity: 0.7; margin-left: 2px; }
.chip.on { background: var(--c, var(--red)); color: #000000; }
.chip.on .dm { background: #000; }
.chip-br { flex-basis: 100%; height: 0; }
mark { background: var(--red); color: #000000; padding: 0 2px; }

.mini-bar { position: relative; display: block; height: 9px; background: repeating-linear-gradient(90deg, var(--c) 0 2px, transparent 2px 6px); }
.mini-bar i { position: absolute; left: 0; top: 0; bottom: 0; background: var(--c); }
.mini-bar u { position: absolute; top: -2px; bottom: -2px; width: 2px; background: #000000; }

/* the legacy archive parts, re-dressed */
.tag { display: inline-flex; align-items: center; gap: 8px; padding: 5px 16px; background: var(--c, var(--red)); color: #000000; font-family: var(--font); font-weight: 700; font-size: 13px; letter-spacing: 0.2em; text-transform: uppercase; clip-path: var(--step); }
.src { margin: 12px 0 0; font-family: var(--font); font-weight: 600; font-size: 14px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--dim); }
.dh { font-family: var(--font); font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }
.shade, .glow-r, .glow-w { text-shadow: none !important; }
.grid-bg { background-image: none !important; }
.crumbs { font-weight: 600; font-size: 13px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--dim); }
.crumbs a { color: var(--red); border-bottom: 0; }
.crumbs a:hover { color: #FFFFFF; }
.crumbs span { color: var(--red) !important; }
.sec-h { margin: 0; display: flex; align-items: center; gap: 14px; padding: 0 0 10px; border-bottom: 0; font-weight: 700; font-size: 18px; letter-spacing: 0.2em; text-transform: uppercase; }
.sec-h::before { content: ""; flex: none; width: 9px; height: 9px; background: var(--c, var(--red)); transform: rotate(45deg); }
.sec-h::after { content: ""; flex: 1; min-width: 30px; height: 9px; background: linear-gradient(var(--c, var(--red)), var(--c, var(--red))) 0 0/100% 1px no-repeat, linear-gradient(var(--c, var(--red)), var(--c, var(--red))) 0 4px/100% 1px no-repeat, linear-gradient(var(--c, var(--red)), var(--c, var(--red))) 0 8px/100% 1px no-repeat; }
.row { display: flex; align-items: baseline; gap: 14px; padding: 13px 0; border-bottom: 1px solid var(--faint); font-family: var(--font); font-weight: 600; font-size: 17px; letter-spacing: 0.06em; }
.row .ld { flex: 1; min-width: 20px; border-bottom: 1px dotted var(--line); transform: translateY(-4px); }
.row:hover .ld { border-bottom-color: var(--red); }
.row .y { flex: 0 0 auto; min-width: 96px; color: var(--c, var(--red)); }
.row .ti { min-width: 0; flex: 0 1 auto; color: var(--red); }
.row .ti small { display: block; margin-top: 2px; font-weight: 500; font-size: 15px; letter-spacing: 0.02em; color: var(--dim); }
.row .by { flex: 0 0 auto; color: var(--c, var(--dim)); }
.row .st { flex: 0 0 auto; white-space: nowrap; }
.row .st.ok { color: #34CFB0; } .row .st.ln { color: var(--dim); } .row .st.sn, .row .st.wait { color: #F2C14E; }
a.row:hover .ti { color: #FFFFFF; }
.row.col { border-left: 0; }
@media (max-width: 700px) { .row { flex-wrap: wrap; gap: 2px 12px; font-size: 16px; } .row .ld { display: none; } .row .y { min-width: 0; } .row .ti { flex: 1 1 100%; order: 2; } .row .st, .row .by { order: 3; } .row.col .ti { flex: 1 1 auto; order: 0; } }
.row.col .sw { flex: none; width: 46px; height: 14px; align-self: center; clip-path: var(--step); }
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 12px; margin-top: 24px; }
.stats div { padding: 0 16px 16px; background: linear-gradient(var(--c, var(--red)), var(--c, var(--red))) 0 100%/7px 7px no-repeat, linear-gradient(var(--c, var(--red)), var(--c, var(--red))) 100% 100%/7px 7px no-repeat, var(--panel); border: 1px solid var(--line); }
.stats div::before { content: ""; display: block; height: 10px; margin: 0 -16px 12px; background: repeating-linear-gradient(90deg, var(--c, var(--red)) 0 2px, transparent 2px 7px); }
.stats b { display: block; font-weight: 700; font-size: 36px; line-height: 1; color: var(--c, var(--red)); }
.stats span { display: block; margin-top: 6px; font-weight: 600; font-size: 12px; letter-spacing: 0.16em; text-transform: uppercase; }
.note { margin: 0 0 32px; padding: 16px 18px; border: 1px solid #F2C14E; background: rgba(242, 193, 78, 0.06); font-size: 17px; color: var(--red); }
.note b { font-weight: 700; letter-spacing: 0.16em; color: #F2C14E; margin-right: 8px; }
.soon-box { margin: 0 0 44px; padding: 18px 18px 8px; border: 1px solid #6A5418; background: rgba(242, 193, 78, 0.05); --c: #F2C14E; }
.soon-box .sec-h { color: #F2C14E; } .soon-box .sec-h span { color: var(--dim); }
.soon-box > p.lede { margin: 0 0 10px; max-width: 760px; font-size: 17px; }
.soon-item { display: flex; gap: 16px; padding: 14px 0; border-top: 1px solid #4A3A10; }
.soon-item .y { flex: 0 0 64px; font-weight: 700; color: #F2C14E; padding-top: 2px; }
.soon-item .t { min-width: 0; }
.soon-item b { display: block; font-weight: 700; font-size: 19px; line-height: 1.3; letter-spacing: 0.04em; }
.soon-item small { display: block; margin-top: 4px; font-size: 15px; line-height: 1.45; color: var(--dim); }
.soon-item i { display: block; margin-top: 6px; font-style: normal; font-weight: 600; font-size: 12px; letter-spacing: 0.16em; color: #F2C14E; }
.pn { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px; margin-top: 56px; padding-top: 18px; border-top: 1px solid var(--line); font-weight: 600; font-size: 14px; letter-spacing: 0.16em; text-transform: uppercase; }
.pn a { color: var(--red); }
.au-grid { display: grid; grid-template-columns: minmax(0, 360px) minmax(0, 1fr); gap: 48px; align-items: end; margin-top: 30px; }
.au-img { position: relative; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 8px; height: auto; border: 0; }
.au-img img { width: 82%; height: auto; }
@media (max-width: 860px) { .au-grid { grid-template-columns: 1fr; gap: 28px; } .au-img img { width: 60%; } }
.hc, .co, .it-bscan, .ov-lines, .ov-grain, .ov-band, .inst, .page-bg, .wall, .side-poster, .rd-poster, .sec-bg { display: none !important; }
.dos { --c: var(--red); display: flex; flex-direction: column; background: linear-gradient(var(--c), var(--c)) 0 0/8px 8px no-repeat, linear-gradient(var(--c), var(--c)) 100% 0/8px 8px no-repeat, linear-gradient(var(--c), var(--c)) 0 100%/8px 8px no-repeat, linear-gradient(var(--c), var(--c)) 100% 100%/8px 8px no-repeat, var(--panel); border: 1px solid var(--line); transition: border-color 200ms ease; }
.dos:hover { border-color: var(--c); }
.dos[hidden] { display: none; }
.dos::before { content: ""; height: 14px; background: repeating-linear-gradient(90deg, var(--c) 0 2px, transparent 2px 7px); }
.dos-top { text-transform: uppercase; display: flex; justify-content: space-between; align-items: center; gap: 10px; padding: 10px 16px; border-bottom: 1px solid var(--faint); font-weight: 600; font-size: 12px; letter-spacing: 0.16em; color: var(--dim); }
.dos-top .tg { color: var(--c); }
.dos-img { position: relative; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 6px; height: 280px; padding: 18px 22px 0; overflow: hidden; border: 0; background: none; box-sizing: border-box; }
.dos-img img { height: calc(100% - 26px); width: auto; max-width: 92%; object-fit: contain; }
.dos-img .dk-plinth { flex: none; }
.dos-body { padding: 16px 20px 22px; display: flex; flex-direction: column; gap: 6px; flex: 1; }
.dos-body h3 { margin: 0; font-weight: 700; font-size: 25px; line-height: 1.05; letter-spacing: 0.06em; text-transform: uppercase; color: var(--red); }
.dos-body .yr { margin: 0; font-weight: 600; font-size: 13px; letter-spacing: 0.14em; color: var(--c); }
.dos-body .role { margin: 4px 0 0; font-size: 16px; line-height: 1.45; }
.dos-body ul { list-style: none; margin: 8px 0 0; padding: 10px 0 0; border-top: 1px dashed var(--faint); display: flex; flex-direction: column; gap: 4px; font-size: 15px; }
.dos-body ul li::before { content: "◆ "; color: var(--c); font-size: 10px; vertical-align: 2px; }
.dos-body ul a { color: var(--red); border-bottom: 1px dotted var(--line); }
.dos-body ul a:hover { color: #FFFFFF; }
.dos-body ul .h { color: #34CFB0; font-weight: 600; font-size: 11px; letter-spacing: 0.14em; margin-left: 6px; }
.dos-body .cnt { text-transform: uppercase; margin: 6px 0 0; font-weight: 600; font-size: 12px; letter-spacing: 0.14em; color: var(--dim); }
.dos-body .cnt b { font-weight: 600; color: #34CFB0; }
.dos-body .open { text-transform: uppercase; margin-top: auto; padding-top: 14px; font-weight: 600; font-size: 14px; letter-spacing: 0.18em; color: var(--c); }
.dos h3 a { color: inherit; }
.res-box { padding: 20px; border: 1px solid var(--line); background: var(--panel); }
.res-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; font-weight: 600; font-size: 14px; letter-spacing: 0.16em; color: var(--dim); }
.res-head b { font-weight: 600; color: var(--red); }
.hit-list { list-style: none; margin: 0; padding: 0; }
.hit-list li { padding: 14px 0; border-bottom: 1px solid var(--faint); }
.hit-list .hw { font-weight: 600; font-size: 13px; letter-spacing: 0.12em; color: var(--dim); }
.hit-list .hw a { color: var(--red); }
.hit-list q { display: block; margin-top: 6px; quotes: none; font-size: 18px; line-height: 1.55; color: var(--red); }
.hit-list q::before { content: "… "; color: var(--dim); } .hit-list q::after { content: " …"; color: var(--dim); }
.scan-bar { height: 2px; margin-top: 10px; background: var(--faint); overflow: hidden; }
.scan-bar i { display: block; height: 100%; width: 0; background: var(--red); transition: width 160ms linear; }
.lede { font-size: 19px; }
.it-ticker { display: none; }

/* complete works lists */
.cw-bar { position: sticky; top: 16px; z-index: 5; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; padding: 14px 0; background: #000000; border-bottom: 1px solid var(--line); }
.cw-bar input, .dk-input { flex: 1 1 280px; min-width: 0; min-height: 50px; box-sizing: border-box; padding: 0 16px; background: var(--panel); border: 1px solid var(--red); color: var(--red); font-family: var(--font); font-weight: 500; font-size: 18px; }
.cw-bar input::placeholder, .dk-input::placeholder { color: var(--dim); opacity: 1; }
.cw-bar .cnt { font-weight: 600; font-size: 13px; letter-spacing: 0.16em; color: var(--dim); }
.cw-jump, .nm-jump { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 18px; }
.cw-jump a, .nm-jump a { padding: 5px 10px; border: 1px solid var(--line); font-weight: 600; font-size: 12px; letter-spacing: 0.14em; color: var(--red); }
.cw-jump a:hover, .nm-jump a:hover { border-color: var(--red); color: #FFFFFF; }
.cw-y { margin-top: 40px; scroll-margin-top: 110px; }
.cw-y h2 { margin: 0; display: flex; justify-content: space-between; align-items: baseline; gap: 12px; border-bottom: 1px solid var(--line); padding-bottom: 8px; font-weight: 700; font-size: 30px; letter-spacing: 0.08em; color: var(--red); }
.cw-y h2 span { font-weight: 600; font-size: 12px; letter-spacing: 0.16em; color: var(--dim); }
.cw { list-style: none; margin: 0; padding: 0; columns: 2 440px; column-gap: 44px; }
.cw li { break-inside: avoid; display: flex; gap: 12px; padding: 7px 0; border-bottom: 1px solid var(--faint); font-size: 16.5px; line-height: 1.4; }
.cw li .d { flex: 0 0 58px; padding-top: 2px; font-weight: 600; font-size: 12px; letter-spacing: 0.06em; color: var(--dim); }
.cw li a { color: var(--red); } .cw li a:hover { color: #FFFFFF; } .cw li.l a { color: var(--dim); }
.cw li b { margin-left: 8px; font-weight: 600; font-size: 11px; letter-spacing: 0.14em; color: #34CFB0; }
.no-letters .cw li.l { display: none; }
.cw-y[hidden], .cw li[hidden] { display: none; }

/* ================================================================ the seeing stone: a calmer, reader-first layer
   ivory for reading, red for signal, a faint survey grid behind everything, mono for readouts, a serif for prose */
:root { --ink: #EDE6DC; --mute: #ABA097; --serif: 'Source Serif 4', Georgia, serif; --mono: 'Monogrid', ui-monospace, Menlo, monospace; --grid: rgba(255, 42, 42, 0.05); --line: #4A1210; }
html { background: #070404; }
body { background: transparent; color: var(--ink); overflow-x: clip; }
body::before { content: ""; position: fixed; inset: 0; z-index: -1; pointer-events: none;
  background: radial-gradient(ellipse 80% 55% at 50% -8%, rgba(255, 42, 42, 0.16), transparent 70%), radial-gradient(ellipse 60% 50% at 50% 115%, rgba(255, 42, 42, 0.08), transparent 70%),
    linear-gradient(var(--grid) 1px, transparent 1px) 0 0 / 88px 88px, linear-gradient(90deg, var(--grid) 1px, transparent 1px) 0 0 / 88px 88px, #070404; }
body::after { content: ""; position: fixed; inset: 0; z-index: -1; pointer-events: none; background: radial-gradient(ellipse at center, transparent 55%, rgba(0, 0, 0, 0.7)); }
::selection { background: #FF2A2A; color: #000; }
p a:not([class]), li a:not([class]), .dk-lede a { color: var(--red); }
p a:not([class]):hover, li a:not([class]):hover { color: #FFFFFF; }

/* frame: hairline and glowing on wide screens, gone on phones */
.dk-frame { border-width: 1px; border-color: rgba(255, 42, 42, 0.7); box-shadow: 0 0 0 9px #070404, inset 0 0 0 5px #070404, 0 0 24px rgba(255, 42, 42, 0.25); }
.dk-frame::after { border-color: rgba(255, 42, 42, 0.35); }
.fd { box-shadow: 0 0 0 4px #070404, 0 0 12px rgba(255, 42, 42, 0.8); }
@media (max-width: 760px) { .dk-frame { display: none; } .dk-page { padding: 0 14px; } }

/* type */
.dk-h1, .dk-sh h2, .dk-sh h1, .rd-h1, .hm-h1 { color: #FFFFFF; text-shadow: 0 0 34px rgba(255, 42, 42, 0.45); }
.dk-kick, .src, .crumbs, .dos-top, .cw-bar .cnt, .cw-y h2 span, .res-head, .rd-status, .rd-facts, .dk-sh-a { font-family: var(--mono); font-weight: 500; letter-spacing: 0.14em; }
.dk-kick { color: var(--red); font-size: 13px; }
.dk-lede, .dk-sh-l, .dos-body .role, .at-list p, .at-side p, .hm-note, .note, .soon-box > p.lede, .soon-item small, .wt-feat p, .wt-serial p, .dk-foot-in p { font-family: var(--serif); font-weight: 400; letter-spacing: 0; }
.dk-lede { color: var(--mute); font-size: 21px; line-height: 1.55; }
.dk-sh-l { color: var(--mute); }
.dk-sh .bdg { font-family: var(--mono); font-weight: 500; font-size: 15px; }
.lb { color: var(--mute); }

/* text that used to be red */
.row .ti, .dos-body h3, .cw li a, .cw-y h2, .hit-list q, .note, .crumbs a, .pn a, .cw-jump a, .nm-jump a, .hit-list .hw a, .dos-body ul a { color: var(--ink); }
.row .ti small, .dos-body .yr { color: var(--mute); }
.cw li.l a { color: var(--mute); }
.dk-nav > div a, .dk-bar nav a { color: var(--ink); }
.dk-nav > div a:hover, .dk-bar nav a:hover { color: #FFFFFF; }
.dk-logo span { color: var(--ink); }
.dk-nav > div a .n { display: none; }
.dk-input, .cw-bar input { color: var(--ink); border-color: var(--line); background: rgba(12, 6, 6, 0.85); font-family: var(--serif); font-weight: 400; }
.dk-input:focus, .cw-bar input:focus { border-color: var(--red); outline: none; box-shadow: 0 0 16px rgba(255, 42, 42, 0.35); }
.dk-btn.alt, .btn.gh, .au-wk, .dsp-btn.gh { background: rgba(28, 3, 3, 0.85); color: var(--ink) !important; box-shadow: inset 0 0 0 1px var(--line); }
.dk-btn { box-shadow: 0 0 22px rgba(255, 42, 42, 0.35); }
.dk-panel, .dos { background-color: rgba(11, 4, 4, 0.82); }
.cw-bar { background: rgba(7, 4, 4, 0.95); }

/* header: search, and a menu on phones */
.dk-find { display: inline-flex; align-items: center; gap: 10px; min-height: 40px; padding: 0 12px; margin-left: 4px; border: 1px solid var(--line); background: rgba(12, 6, 6, 0.8); color: var(--mute); font-family: var(--mono); font-weight: 500; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; cursor: pointer; }
.dk-find:hover { color: #FFFFFF; border-color: var(--red); }
.dk-find kbd { padding: 1px 6px; border: 1px solid var(--line); font: inherit; font-size: 11px; }
.dk-mob { display: none; }
.dk-burger { width: 44px; height: 44px; display: inline-flex; flex-direction: column; align-items: center; justify-content: center; gap: 5px; border: 1px solid var(--line); background: none; cursor: pointer; }
.dk-burger i { display: block; width: 20px; height: 2px; background: var(--ink); transition: transform 0.2s; }
.dk-burger[aria-expanded="true"] i:nth-child(1) { transform: translateY(7px) rotate(45deg); } .dk-burger[aria-expanded="true"] i:nth-child(2) { opacity: 0; } .dk-burger[aria-expanded="true"] i:nth-child(3) { transform: translateY(-7px) rotate(-45deg); }
.dk-bar nav .dk-find { min-height: 32px; }
@media (max-width: 760px) { .dk-bar nav { display: flex !important; } .dk-bar nav a { display: none; } }
@media (max-width: 1180px) { .dk-nav { grid-template-columns: repeat(6, auto); } }
@media (max-width: 760px) {
  .dk-head { padding: 10px 0 0; }
  .dk-nav { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0; letter-spacing: 0.12em; font-size: 15px; }
  .dk-logo { order: 0; flex-direction: row; gap: 12px; text-align: left; }
  .dk-logo img { width: 42px; }
  .dk-logo span { font-size: 11px; letter-spacing: 0.2em; max-width: 12em; line-height: 1.3; }
  .dk-mob { display: flex; gap: 8px; order: 1; }
  .dk-nl, .dk-nr { display: none !important; order: 2; flex-basis: 100%; flex-direction: column; align-items: stretch; gap: 0; padding: 8px 0; }
  .dk-nav.open .dk-nl, .dk-nav.open .dk-nr { display: flex !important; }
  .dk-nav.open .dk-nl a, .dk-nav.open .dk-nr a { padding: 14px 4px; border-bottom: 1px solid var(--line); }
  .dk-nr .dk-find, .dk-nav .tri { display: none; }
  .dk-strip { margin-top: 12px; }
}

/* the command palette */
.dk-pal { position: fixed; inset: 0; z-index: 200; display: flex; align-items: flex-start; justify-content: center; padding: 10vh 16px 16px; background: rgba(3, 1, 1, 0.78); -webkit-backdrop-filter: blur(6px); backdrop-filter: blur(6px); }
.dk-pal[hidden] { display: none; }
.dk-pal-in { width: 100%; max-width: 720px; background: #0C0606; border: 1px solid var(--red); box-shadow: 0 0 0 4px #070404, 0 0 60px rgba(255, 42, 42, 0.35), 0 30px 80px #000; }
.dk-pal-q { display: flex; align-items: center; gap: 14px; padding: 0 18px; border-bottom: 1px solid var(--line); color: var(--red); }
.dk-pal-q input { flex: 1; min-width: 0; height: 64px; border: 0; background: none; color: #FFFFFF; font-family: var(--serif); font-size: 21px; outline: none; }
.dk-pal-q kbd, .dk-pal-f { font-family: var(--mono); font-size: 11px; letter-spacing: 0.12em; color: var(--mute); text-transform: uppercase; }
.dk-pal-q kbd { padding: 2px 6px; border: 1px solid var(--line); }
.dk-pal-r { list-style: none; margin: 0; padding: 6px 0; max-height: min(56vh, 520px); overflow: auto; }
.dk-pal-r .g { padding: 12px 18px 4px; font-family: var(--mono); font-size: 11px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--mute); }
.dk-pal-r a { display: flex; align-items: baseline; gap: 14px; padding: 10px 18px; color: var(--ink); border-left: 3px solid transparent; }
.dk-pal-r a[aria-selected="true"], .dk-pal-r a:hover { background: #1A0909; border-left-color: var(--c, var(--red)); color: #FFFFFF; }
.dk-pal-r .y { flex: none; width: 52px; font-family: var(--mono); font-size: 13px; color: var(--c, var(--red)); }
.dk-pal-r b { font-weight: 600; font-size: 18px; }
.dk-pal-r small { margin-left: auto; padding-left: 12px; font-family: var(--mono); font-size: 11px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--mute); white-space: nowrap; }
.dk-pal-r .none { padding: 18px; color: var(--mute); font-family: var(--serif); }
.dk-pal-f { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; margin: 0; padding: 12px 18px; border-top: 1px solid var(--line); }
.dk-pal-f a { color: var(--red); }

/* the pulsar map behind every page title */
.dk-hero { position: relative; isolation: isolate; overflow: hidden; margin-left: -24px; margin-right: -24px; padding-left: 24px; padding-right: 24px; }
@media (max-width: 760px) { .dk-hero { margin-left: 0; margin-right: 0; padding-left: 0; padding-right: 0; } }
.dk-hero::before { content: ""; position: absolute; left: 50%; top: 50%; z-index: -1; width: min(1500px, 150%); aspect-ratio: 2 / 1; transform: translate(-50%, -54%); background: url('/assets/pulsar.svg') center / contain no-repeat; opacity: 0.38; pointer-events: none; -webkit-mask-image: radial-gradient(ellipse at center, #000 30%, transparent 72%); mask-image: radial-gradient(ellipse at center, #000 30%, transparent 72%); }

.row .cv { flex: none; width: 36px; height: 54px; align-self: center; margin-right: 4px; box-shadow: 0 0 0 1px var(--line), 0 6px 14px rgba(0, 0, 0, 0.6); transition: transform 0.2s; }
a.row:hover .cv { transform: translateY(-2px) scale(1.05); }
@media (max-width: 700px) { .row .cv { order: -1; width: 30px; height: 45px; } }
.rd-cover { width: 190px !important; }
.rd-cover img { width: 100%; height: auto; box-shadow: 0 0 0 1px var(--line), 0 18px 50px rgba(0, 0, 0, 0.8), 0 0 40px -10px var(--c, #FF2A2A); }
.dk-news { position: relative; z-index: 30; display: flex; flex-wrap: wrap; align-items: baseline; justify-content: center; gap: 6px 14px; max-width: 1360px; margin: 14px auto 0; padding: 12px 56px 12px 20px; background: linear-gradient(90deg, rgba(255, 42, 42, 0.18), rgba(242, 193, 78, 0.12)); border: 1px solid var(--red); box-shadow: 0 0 30px -6px rgba(255, 42, 42, 0.5); font-family: var(--serif); font-size: 17px; text-align: center; }
.dk-news[hidden] { display: none; }
.dk-news .k { font-family: var(--mono); font-size: 11px; letter-spacing: 0.16em; text-transform: uppercase; color: #F2C14E; }
.dk-news b { font-family: var(--font); font-size: 19px; letter-spacing: 0.04em; color: #FFFFFF; }
.dk-news a { color: var(--red); border-bottom: 1px solid rgba(255, 42, 42, 0.4); }
.dk-news button { position: absolute; right: 6px; top: 50%; transform: translateY(-50%); width: 40px; height: 40px; border: 0; background: none; color: var(--mute); font-size: 24px; cursor: pointer; }
/* footnote pop-ups (made by the reader) in the new colours */
.fn-pop { color: var(--ink) !important; font-family: var(--serif); font-weight: 400; }
input[type="search"]::-webkit-search-cancel-button { -webkit-appearance: none; appearance: none; }
@media (max-width: 600px) { .hm-h1 span { white-space: normal !important; } .hm-t .hm-h1 { font-size: 34px !important; line-height: 1 !important; } .dk-nr { padding-top: 0 !important; } }

/* ================================================================ the plain layer: one typeface, one red, a hard grid, no glow.
   Constructivist and Swiss rather than a glowing console: big tight type set left, black space, flat colour. */
:root { --ink: #ECE6DE; --mute: #9C948D; --line: #2B2523; --faint: #1E1918; --red: #E8261F; --panel: #121010; --slab: #1A1514;
  --font: Archivo, 'Helvetica Neue', Arial, sans-serif; --head: Archivo, 'Helvetica Neue', Arial, sans-serif; }
html, body { background: #0B0A09; }
body::before, body::after, .dk-hero::before { content: none !important; background: none !important; }
body * { text-shadow: none !important; text-transform: none !important; }
.dk-frame, .dk-strip, .dk-key, .tri, .dk-flute, .dk-sh-r { display: none !important; }
.dm { transform: none; width: var(--s, 8px); height: var(--s, 8px); }
.lb, .mn, .src, .crumbs, .dk-kick, .dos-top, .cw-bar .cnt, .res-head, .rd-status, .rd-facts, .dk-sh-a, .chip, .cat, .tag, .row, .stats span, .hm-legend, .at-keys, .at-fam, .dk-nav, .dk-bar nav, .dk-foot-nav, .pn, .soon-item i, .cw-jump a, .nm-jump a, .rd-labels, .rd-scale, .at-tl-play, .at-tl-read small, .at-tl-scale em, .sh-h, .hm-path-f, .au-3 .go, .au-3 .y, .hm-path .y, .ac-card .m, .ac-card .go, .at-view button, .dk-find, .ent-k, .at-tours .lb, .hm-more .k, .dk-sh-l, .fn-pop .lb, .dk-news .k { letter-spacing: 0.01em !important; }
:focus-visible { outline: 2px solid var(--red); outline-offset: 3px; }

/* type */
h1, h2, h3, .dk-h1, .rd-h1, .hm-h1, .au-h1, .dh, .dk-sh h2, .dk-sh h1 { font-family: var(--head); font-stretch: 72%; font-weight: 800; letter-spacing: -0.02em !important; color: #FFFFFF; }
.dk-h1 { font-size: clamp(64px, 11vw, 168px); line-height: 0.86; }
.dk-kick { gap: 10px; font-family: var(--mono); font-weight: 500; font-size: 13px; color: var(--red); }
.dk-kick .dm { display: none; }
.dk-lede, .dk-sh-l { color: var(--mute); }
.lb { font-family: var(--mono); font-weight: 500; font-size: 12px; color: var(--mute); }
a:hover { color: var(--red); }

/* header: name on the left, the menu on the right, one rule under it */
.dk-head { max-width: 1320px; padding: 22px 32px 18px; border-bottom: 1px solid var(--line); }
.dk-nav { display: flex !important; align-items: center; gap: 30px; font-family: var(--font); font-weight: 600; font-size: 16px; }
.dk-logo { order: 0; flex-direction: row !important; gap: 14px; text-align: left; margin-right: auto; }
.dk-logo img { width: 54px; }
.dk-logo span { font-weight: 700; font-size: 17px; letter-spacing: -0.005em !important; color: #FFFFFF; }
.dk-nl { order: 1; } .dk-nr { order: 2; } .dk-mob { order: 3; }
.dk-nl, .dk-nr { gap: 26px !important; }
.dk-nav > div a { gap: 8px; padding: 6px 0; color: var(--ink); }
.dk-nav > div a .dm { display: none; }
.dk-nav > div a[aria-current] { color: #FFFFFF; box-shadow: inset 0 -2px 0 var(--red) !important; }
.dk-find { border-color: var(--line); background: none; color: var(--mute); font-family: var(--font); font-size: 14px; }
.dk-find kbd { font-family: var(--mono); }
@media (max-width: 1180px) { .dk-nav { flex-wrap: wrap; } }
@media (max-width: 760px) { .dk-head { padding: 14px 16px 12px; } .dk-logo span { font-size: 14px; max-width: 11em; line-height: 1.15; } .dk-logo img { width: 44px; } }
.dk-bar { top: 0; left: 0; right: 0; background: rgba(11, 10, 9, 0.96); -webkit-backdrop-filter: none; backdrop-filter: none; border-bottom: 1px solid var(--line); }
.dk-bar-l span { letter-spacing: 0.04em !important; font-weight: 800; }
.dk-bar nav a.on, .dk-bar nav a:hover { box-shadow: inset 0 -2px 0 var(--red) !important; color: #FFFFFF; }
.dk-page { padding: 0 24px; }
@media (max-width: 760px) { .dk-page { padding: 0 14px; } }

/* page heads: big and on the left */
.dk-hero { align-items: flex-start !important; text-align: left !important; gap: 22px; padding: 72px 0 24px !important; margin: 0 !important; overflow: visible !important; border-bottom: 1px solid var(--line); }
.dk-hero .dk-lede { max-width: 38em; font-size: 22px; }
.dk-hero > * { margin-left: 0 !important; margin-right: 0 !important; }
.dk-hero .dk-chips, .dk-hero .hm-act, .dk-hero .sh-bar { justify-content: flex-start !important; }

/* section heads: a number, a title, a line, one rule above */
.dk-sec { padding-top: 96px; gap: 28px; }
.dk-sh { display: grid !important; grid-template-columns: 72px minmax(0, 1fr) auto; align-items: baseline; gap: 6px 20px; text-align: left !important; padding-top: 18px; border-top: 2px solid #FFFFFF; }
.dk-sh .no { grid-row: 1; font-family: var(--mono); font-size: 14px; color: var(--red); }
.dk-sh h2, .dk-sh h1 { grid-column: 2; font-size: clamp(38px, 5vw, 72px) !important; line-height: 0.92 !important; margin: 0; }
.dk-sh-l { grid-column: 2; margin: 6px 0 0 !important; max-width: 40em; font-size: 18px; text-align: left; }
.dk-sh-a { grid-column: 3; grid-row: 1; font-family: var(--font); font-weight: 600; font-size: 15px; color: var(--ink); white-space: nowrap; }
@media (max-width: 700px) { .dk-sh { grid-template-columns: 1fr; } .dk-sh .no, .dk-sh h2, .dk-sh h1, .dk-sh-l, .dk-sh-a { grid-column: 1; grid-row: auto; } }

/* surfaces: flat, no corner marks, no glow */
.dk-panel, .dos, .hm-path, .au-3, .ac-card, .hm-more a, .res-box, .rd-panel, .at-panel, .at-tl, .note, .soon-box { background: var(--panel) !important; border: 0 !important; border-top: 1px solid var(--line) !important; box-shadow: none !important; clip-path: none !important; }
.dos:hover, a.dk-panel:hover, .hm-path:hover, .au-3:hover, .ac-card:hover, .hm-more a:hover { transform: none !important; background: #181514 !important; }
.hm-path h3, .au-3 b, .ac-card b, .hm-more b, .dos-body h3 { font-family: var(--head); font-stretch: 75%; font-weight: 800; letter-spacing: -0.01em !important; }
.hm-path::before, .au-3::before, .ac-card::before { content: ""; display: block; width: 28px; height: 6px; background: var(--c); margin-bottom: 6px; }
.dos::before { height: 6px; width: 28px; margin: 16px 0 0 20px; background: var(--c); }

/* buttons: plain rectangles */
.dk-btn, .btn, .au-cw, .dsp-btn, .add, .at-tl-play i { clip-path: none !important; box-shadow: none !important; border-radius: 0; }
.dk-btn, .btn, .au-cw, .dsp-btn { min-height: 50px; padding: 0 24px; font-family: var(--font); font-weight: 700; font-size: 16px; letter-spacing: 0 !important; background: var(--red); color: #000 !important; }
.dk-btn:hover, .btn:hover, .au-cw:hover, .dsp-btn:hover { background: #FFFFFF; }
.dk-btn.alt, .btn.gh, .au-wk, .dsp-btn.gh { background: none !important; color: var(--ink) !important; border: 1px solid #4A403C !important; box-shadow: none !important; }
.dk-btn.alt:hover, .btn.gh:hover, .au-wk:hover, .dsp-btn.gh:hover { border-color: #FFFFFF !important; color: #FFFFFF !important; }
.chip { min-height: 38px; padding: 0 14px; font-family: var(--font); font-weight: 600; font-size: 14px; border-radius: 0; }
.chip .dm { transform: none; }
.tag { clip-path: none; font-family: var(--mono); font-weight: 500; font-size: 12px; }
.dk-input, .cw-bar input, .rd-find input { border-radius: 0; box-shadow: none !important; }
.dk-sh .bdg, .dk-plinth { box-shadow: none; }

/* lists */
.row { font-family: var(--font); font-weight: 500; font-size: 17px; }
.row .y { font-family: var(--mono); font-size: 14px; }
.row .ti { font-weight: 600; }
.row .ld { border-bottom-style: solid; border-color: var(--faint); }
.crumbs { font-family: var(--mono); font-size: 12px; }

/* footer */
.dk-foot { max-width: 1320px; padding: 120px 32px 48px; }
.dk-foot-in { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.4fr); align-items: start; gap: 18px 40px; text-align: left; padding-top: 24px; border-top: 2px solid #FFFFFF; }
.dk-foot-n { display: flex; align-items: center; gap: 12px; margin: 0; font-weight: 800; font-size: 18px; color: #FFFFFF; }
.dk-foot-n img { width: 54px; }
.dk-foot-s { margin: 0; color: var(--mute); font-family: var(--serif); }
.dk-foot-nav { grid-column: 1 / -1; justify-content: flex-start; gap: 6px 24px; font-family: var(--font); font-weight: 600; font-size: 15px; }
@media (max-width: 700px) { .dk-foot-in { grid-template-columns: 1fr; } }
html .dk-foot-cols { display: grid !important; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 24px 28px !important; margin-top: 18px; text-transform: none !important; letter-spacing: 0 !important; }
html .dk-foot-cols div { display: grid; align-content: start; gap: 2px; }
html .dk-foot-cols b { margin-bottom: 6px; font-family: var(--mono); font-weight: 400; font-size: 12px; color: var(--red, #FF2A2A); text-transform: uppercase; letter-spacing: 0.04em; }
html .dk-foot-cols a { padding: 5px 0; font-family: var(--font); font-weight: 400; font-size: 14px; color: #ABA097; }
html .dk-foot-cols a:hover { color: #FFFFFF; }
@media (max-width: 900px) { html .dk-foot-cols { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.dk-hero > .dk-kick { display: none; }
.au-mia, .au-mia a, .au-cw small, .dos-body .cnt, .dos-body .open, .dos-body .yr, .rd-kick, .hm-path .t small, .row .ti small { letter-spacing: 0.01em !important; }
.stats div { background: var(--panel) !important; border: 0 !important; border-top: 1px solid var(--line) !important; }
.stats div::before { content: none !important; }
.stats b { font-family: var(--head); font-stretch: 75%; font-weight: 800; }
.rd-cover img { box-shadow: 0 20px 40px rgba(0, 0, 0, 0.6) !important; }
/* reader head: the cover on the left, the title set beside it */
.rd-top { display: grid !important; grid-template-columns: 200px minmax(0, 1fr); column-gap: 44px; row-gap: 14px; align-items: start; text-align: left !important; justify-items: start; padding-top: 40px !important; }
.rd-top > .rd-bust { grid-column: 1; grid-row: 1 / span 7; width: 200px !important; margin: 0; }
.rd-top > :not(.rd-bust) { grid-column: 2; margin-left: 0 !important; margin-right: 0 !important; }
.rd-top .rd-kick .dm { display: none; }
.rd-top .rd-h1 { font-size: clamp(44px, 6vw, 96px) !important; line-height: 0.9 !important; max-width: 14em; }
.rd-facts, .rd-act { justify-content: flex-start !important; }
.rd-facts li { border-color: var(--line) !important; font-family: var(--mono); font-size: 12px; }
@media (max-width: 760px) { .rd-top { grid-template-columns: 1fr; } .rd-top > .rd-bust { grid-row: auto; width: 140px !important; } .rd-top > :not(.rd-bust) { grid-column: 1; } }
.au-hero .tag { background: var(--c) !important; color: #000 !important; }
.au-h1 { font-size: clamp(54px, 8vw, 120px) !important; line-height: 0.88 !important; }
@media (max-width: 760px) { .dk-nav { flex-wrap: nowrap !important; gap: 10px !important; } .dk-logo { flex: 1 1 0; min-width: 0; margin-right: 0; } .dk-mob { display: flex !important; flex: none; } .dk-nav.open { flex-wrap: wrap !important; } }
.at-tl-bar .fill, .at-tl-bar .fut, .at-tl-head, .at-tl-head::before, .at-tl-scale i.now, .at-tl-play i { box-shadow: none !important; }
.at-tl::before, .at-tl::after { content: none !important; }
.at-tl { clip-path: none !important; }
.at-search input, .dk-pal-q input { letter-spacing: 0 !important; font-family: var(--font); }
.hm-path .t, .hm-otd-l .t a { font-family: var(--serif); }
.dk-pal-in { box-shadow: 0 30px 80px #000 !important; border-color: #4A403C !important; }
.dk-news { box-shadow: none !important; background: var(--red) !important; color: #000; border: 0 !important; }
.dk-news b, .dk-news .k, .dk-news a, .dk-news button { color: #000 !important; border-color: rgba(0, 0, 0, 0.3) !important; }

/* pure black */
html, body, .dk-bar, .cw-bar, .hm-g::before { background: #000000 !important; }
:root { --panel: #0D0D0D; --slab: #141414; --line: #262626; --faint: #1A1A1A; }
.hm-build { filter: drop-shadow(-18px 0 30px #000000) !important; }

@media (min-width: 761px) { .dk-nav > .dk-nl, .dk-nav > .dk-nr { display: flex !important; flex-wrap: nowrap !important; } .dk-nav > .dk-mob { display: none !important; } .dk-nav { flex-wrap: nowrap !important; } }
@media (min-width: 761px) and (max-width: 1100px) { .dk-nav { gap: 18px !important; font-size: 15px; } .dk-nl, .dk-nr { gap: 16px !important; } .dk-logo span { font-size: 15px; } .dk-nr .dk-find span { display: none; } }


/* cut shapes from the TIA logo: flat red polygons split by thin diagonal channels */
:root { --cut: 10px; }
/* the marker: the logo's A, a triangle split by one diagonal channel */
.dm { width: var(--s, 12px) !important; height: var(--s, 12px) !important; flex: none; background: linear-gradient(63deg, var(--c, var(--red)) 0 33%, transparent 33% 45%, var(--c, var(--red)) 45%) !important; clip-path: polygon(50% 0, 100% 100%, 0 100%); border: 0 !important; border-radius: 0 !important; transform: none !important; box-shadow: none !important; }
/* section heads: a red wedge, like the T's arm, cut into the start of the white rule */
.dk-sh { position: relative; }
.dk-sh::before { content: ""; position: absolute; left: 0; top: -2px; width: 72px; height: 9px; background: var(--c, var(--red)); clip-path: polygon(0 0, 100% 0, calc(100% - 9px) 100%, 0 100%); }
.dk-sh .no { display: inline-flex; align-items: center; gap: 8px; }
.dk-sh .no::before { content: ""; width: 12px; height: 14px; background: var(--c, var(--red)); clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
.th3 { display: inline-flex; align-items: center; gap: 12px; flex-wrap: wrap; font-family: var(--mono); font-size: 13px; letter-spacing: 0.14em; text-transform: uppercase; }
.th3 a { display: inline-flex; align-items: center; gap: 8px; color: #A89C95; text-decoration: none; }
.th3 a:hover, .th3 a[aria-current] { color: #FFFFFF; }
.th3 svg { width: 20px; height: 22px; flex: none; }
.th3 i { width: 18px; height: 1px; background: #5A2226; font-style: normal; }
.dk-foot-cols > div > b { display: inline-flex; align-items: center; gap: 8px; }
.dk-foot-cols > div > b[data-n]::before { content: attr(data-n); display: inline-grid; place-items: center; width: 22px; height: 25px; background: var(--hc, #5A2226); color: #000; font-size: 10px; font-weight: 700; clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
/* the spread caption: a short line set as single words across the whole width, with an optional source */
.wsp { display: flex; justify-content: space-between; align-items: baseline; gap: 18px; flex-wrap: wrap; margin: 0; padding: 14px 0; font-family: var(--head); font-size: clamp(13px, 1.35vw, 18px); letter-spacing: 0.08em; text-transform: uppercase; color: #EDE6DC; }
.wsp > span { opacity: 0.12; transition: opacity 0.5s ease; }
.wsp.on > span { opacity: 1; }
.wsp > .src { margin-left: auto; color: #A89C95; font-family: var(--mono); font-size: 12px; letter-spacing: 0.14em; }
.wsp-block { margin: 34px 0; }
@media (prefers-reduced-motion: reduce) { .wsp > span { opacity: 1; transition: none; } }
/* a beam of light with dust in it, and film grain, behind a hero */
.lit { position: relative; isolation: isolate; }
.lit::before { content: ""; position: absolute; z-index: -1; inset: -10% -5% 0 -5%; pointer-events: none;
  background: radial-gradient(ellipse 38% 60% at 72% 8%, rgba(150, 190, 230, 0.16), transparent 70%), linear-gradient(115deg, transparent 38%, rgba(170, 205, 240, 0.07) 52%, transparent 66%); }
.lit::after { content: ""; position: absolute; z-index: 5; inset: 0; pointer-events: none; opacity: 0.06; mix-blend-mode: screen; -webkit-mask-image: radial-gradient(ellipse 70% 70% at 60% 40%, #000 30%, transparent 100%); mask-image: radial-gradient(ellipse 70% 70% at 60% 40%, #000 30%, transparent 100%);
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E"); animation: grain 0.9s steps(4) infinite; }
@keyframes grain { 0% { transform: translate(0, 0); } 25% { transform: translate(-3%, 2%); } 50% { transform: translate(2%, -3%); } 75% { transform: translate(-2%, -1%); } }
.lit canvas.dust { position: absolute; z-index: -1; inset: 0; width: 100%; height: 100%; pointer-events: none; }
@media (prefers-reduced-motion: reduce) { .lit::after { animation: none; } }
/* glass panels and the operations feed */
.ops { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }
.ops-col { background: linear-gradient(180deg, rgba(22, 28, 36, 0.92), rgba(9, 12, 16, 0.96)); border: 1px solid rgba(255, 255, 255, 0.08); box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06), 0 20px 50px rgba(0, 0, 0, 0.5); }
.ops-h { display: flex; justify-content: space-between; align-items: center; padding: 12px 14px 0; font-family: var(--mono); font-size: 12px; letter-spacing: 0.1em; color: #EDE6DC; }
.ops-h a { color: inherit; text-decoration: none; } .ops-h a:hover { color: #FFFFFF; }
.ops-n { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; margin: 10px 14px 0; padding: 0 0 10px; border-bottom: 1px solid rgba(255, 255, 255, 0.07); text-align: center; }
.ops-n b { display: block; font-family: var(--head); font-weight: 400; font-size: 20px; color: var(--c); }
.ops-n span { display: block; font-family: var(--mono); font-size: 9.5px; letter-spacing: 0.14em; color: #7D8792; text-transform: uppercase; }
.ops-live { display: flex; align-items: center; gap: 7px; padding: 9px 14px; font-family: var(--mono); font-size: 10.5px; letter-spacing: 0.16em; color: #9AA4AE; text-transform: uppercase; border-bottom: 1px solid rgba(255, 255, 255, 0.05); }
.ops-live::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: #FF2A2A; box-shadow: 0 0 8px #FF2A2A; animation: ops-p 2s ease-in-out infinite; }
@keyframes ops-p { 50% { opacity: 0.35; } }
.ops ul { list-style: none; margin: 0; padding: 4px 0 8px; }
.ops li { position: relative; padding: 9px 14px 9px 22px; border-bottom: 1px solid rgba(255, 255, 255, 0.04); }
.ops-col ul li { background: linear-gradient(var(--c), var(--c)) 10px 10px / 2px calc(100% - 20px) no-repeat; }
.ops-col ul li::before { display: none; }
.ops li b { display: flex; justify-content: space-between; gap: 10px; font-family: Inter, 'Helvetica Neue', Arial, sans-serif; font-size: 14px; font-weight: 600; letter-spacing: 0; color: #F2F4F6; }
.ops li b time { flex: none; font-family: var(--mono); font-size: 10.5px; font-weight: 400; color: #7D8792; }
.ops li span { display: block; margin-top: 2px; font-family: Inter, 'Helvetica Neue', Arial, sans-serif; font-size: 13px; letter-spacing: 0; color: #A9B2BB; }
.ops li i { display: inline-block; margin-top: 5px; padding: 1px 6px; border: 1px solid color-mix(in srgb, var(--c) 55%, transparent); color: var(--c); font-family: var(--mono); font-size: 9.5px; font-style: normal; letter-spacing: 0.12em; text-transform: uppercase; }
.ops-f { padding: 8px 14px 12px; font-family: var(--mono); font-size: 10.5px; letter-spacing: 0.08em; color: #6C7680; }
/* ===== the engineering drawing, everywhere: white pen on black over a drafting grid ===== */
/* portraits are lit white, like a drawing on a lightbox; hover brings back the colour */
img[src*="/assets/hexl/"], img[src*="/assets/hex_"], img[src*="marx_hex"] { filter: grayscale(1) brightness(2.2) contrast(1.15) drop-shadow(0 0 5px rgba(225, 235, 245, 0.28)); transition: filter 0.35s; }
a:hover img[src*="/assets/hexl/"], a:hover img[src*="/assets/hex_"], .dos:hover img[src*="/assets/hex_"] { filter: none; }
/* picture cards go to graphite until you point at them */
img[src*="/hex/thumb_"] { filter: grayscale(1) brightness(1.1) contrast(1.15); transition: filter 0.35s; }
a:hover img[src*="/hex/thumb_"] { filter: none; }
/* the red pulsar lines become faint pencil construction lines */
.dk-field { filter: grayscale(1) brightness(1.6); opacity: 0.5; }
/* author pages: the monument photo behind the name goes to graphite too */
.au-hero::before { filter: grayscale(1) brightness(0.9) contrast(1.2) !important; }
/* a construction drawing behind every page heading */
.dk-hero:not(.lit)::after { content: ""; position: absolute; z-index: -1; inset: 0; pointer-events: none; opacity: 0.45; background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 1000' fill='none' stroke='%23E9EEF2' stroke-linecap='round'%3E%3Cg stroke-opacity='.5' stroke-width='1.4'%3E%3Ccircle cx='500' cy='500' r='380'/%3E%3Cpath d='M120 500l-16.0 -0.0'/%3E%3Cpath d='M126 434l-8.9 -1.6'/%3E%3Cpath d='M143 370l-8.5 -3.1'/%3E%3Cpath d='M171 310l-13.9 -8.0'/%3E%3Cpath d='M209 256l-6.9 -5.8'/%3E%3Cpath d='M256 209l-5.8 -6.9'/%3E%3Cpath d='M310 171l-8.0 -13.9'/%3E%3Cpath d='M370 143l-3.1 -8.5'/%3E%3Cpath d='M434 126l-1.6 -8.9'/%3E%3Cpath d='M500 120l-0.0 -16.0'/%3E%3Cpath d='M566 126l1.6 -8.9'/%3E%3Cpath d='M630 143l3.1 -8.5'/%3E%3Cpath d='M690 171l8.0 -13.9'/%3E%3Cpath d='M744 209l5.8 -6.9'/%3E%3Cpath d='M791 256l6.9 -5.8'/%3E%3Cpath d='M829 310l13.9 -8.0'/%3E%3Cpath d='M857 370l8.5 -3.1'/%3E%3Cpath d='M874 434l8.9 -1.6'/%3E%3Cpath d='M880 500l16.0 -0.0'/%3E%3Cpath d='M874 566l8.9 1.6'/%3E%3Cpath d='M857 630l8.5 3.1'/%3E%3Cpath d='M829 690l13.9 8.0'/%3E%3Cpath d='M791 744l6.9 5.8'/%3E%3Cpath d='M744 791l5.8 6.9'/%3E%3Cpath d='M690 829l8.0 13.9'/%3E%3Cpath d='M630 857l3.1 8.5'/%3E%3Cpath d='M566 874l1.6 8.9'/%3E%3Cpath d='M500 880l0.0 16.0'/%3E%3Cpath d='M434 874l-1.6 8.9'/%3E%3Cpath d='M370 857l-3.1 8.5'/%3E%3Cpath d='M310 829l-8.0 13.9'/%3E%3Cpath d='M256 791l-5.8 6.9'/%3E%3Cpath d='M209 744l-6.9 5.8'/%3E%3Cpath d='M171 690l-13.9 8.0'/%3E%3Cpath d='M143 630l-8.5 3.1'/%3E%3Cpath d='M126 566l-8.9 1.6'/%3E%3C/g%3E%3Ccircle cx='500' cy='500' r='394' stroke-opacity='.25' stroke-dasharray='2 10'/%3E%3Crect x='200' y='200' width='600' height='600' stroke-opacity='.22'/%3E%3Cpath d='M0 500H1000M500 0V1000M200 200L800 800M800 200L200 800' stroke-opacity='.16'/%3E%3Ccircle cx='500' cy='500' r='120' stroke-opacity='.2'/%3E%3Ccircle cx='500' cy='500' r='4' fill='%23E9EEF2' fill-opacity='.5' stroke='none'/%3E%3C/svg%3E") no-repeat right -60px center / auto 115%; }
.dk-hero.lit { background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 1000' fill='none' stroke='%23E9EEF2' stroke-linecap='round'%3E%3Cg stroke-opacity='.5' stroke-width='1.4'%3E%3Ccircle cx='500' cy='500' r='380'/%3E%3Cpath d='M120 500l-16.0 -0.0'/%3E%3Cpath d='M126 434l-8.9 -1.6'/%3E%3Cpath d='M143 370l-8.5 -3.1'/%3E%3Cpath d='M171 310l-13.9 -8.0'/%3E%3Cpath d='M209 256l-6.9 -5.8'/%3E%3Cpath d='M256 209l-5.8 -6.9'/%3E%3Cpath d='M310 171l-8.0 -13.9'/%3E%3Cpath d='M370 143l-3.1 -8.5'/%3E%3Cpath d='M434 126l-1.6 -8.9'/%3E%3Cpath d='M500 120l-0.0 -16.0'/%3E%3Cpath d='M566 126l1.6 -8.9'/%3E%3Cpath d='M630 143l3.1 -8.5'/%3E%3Cpath d='M690 171l8.0 -13.9'/%3E%3Cpath d='M744 209l5.8 -6.9'/%3E%3Cpath d='M791 256l6.9 -5.8'/%3E%3Cpath d='M829 310l13.9 -8.0'/%3E%3Cpath d='M857 370l8.5 -3.1'/%3E%3Cpath d='M874 434l8.9 -1.6'/%3E%3Cpath d='M880 500l16.0 -0.0'/%3E%3Cpath d='M874 566l8.9 1.6'/%3E%3Cpath d='M857 630l8.5 3.1'/%3E%3Cpath d='M829 690l13.9 8.0'/%3E%3Cpath d='M791 744l6.9 5.8'/%3E%3Cpath d='M744 791l5.8 6.9'/%3E%3Cpath d='M690 829l8.0 13.9'/%3E%3Cpath d='M630 857l3.1 8.5'/%3E%3Cpath d='M566 874l1.6 8.9'/%3E%3Cpath d='M500 880l0.0 16.0'/%3E%3Cpath d='M434 874l-1.6 8.9'/%3E%3Cpath d='M370 857l-3.1 8.5'/%3E%3Cpath d='M310 829l-8.0 13.9'/%3E%3Cpath d='M256 791l-5.8 6.9'/%3E%3Cpath d='M209 744l-6.9 5.8'/%3E%3Cpath d='M171 690l-13.9 8.0'/%3E%3Cpath d='M143 630l-8.5 3.1'/%3E%3Cpath d='M126 566l-8.9 1.6'/%3E%3C/g%3E%3Ccircle cx='500' cy='500' r='394' stroke-opacity='.25' stroke-dasharray='2 10'/%3E%3Crect x='200' y='200' width='600' height='600' stroke-opacity='.22'/%3E%3Cpath d='M0 500H1000M500 0V1000M200 200L800 800M800 200L200 800' stroke-opacity='.16'/%3E%3Ccircle cx='500' cy='500' r='120' stroke-opacity='.2'/%3E%3Ccircle cx='500' cy='500' r='4' fill='%23E9EEF2' fill-opacity='.5' stroke='none'/%3E%3C/svg%3E") no-repeat right -60px center / auto 115%; }
@media (max-width: 760px) { .dk-hero:not(.lit)::after { background-position: right -180px top 10px; background-size: auto 90%; opacity: 0.3; } }
/* section rules become measuring rules, ticked every 24px with a long tick every 120px */
.dk-sh { background: repeating-linear-gradient(90deg, rgba(255, 255, 255, 0.55) 0 1px, transparent 1px 120px) 0 0 / 100% 11px no-repeat, repeating-linear-gradient(90deg, rgba(255, 255, 255, 0.35) 0 1px, transparent 1px 24px) 0 0 / 100% 6px no-repeat; }
.dk-sh .no::after { content: "FIG."; order: -1; margin-right: 2px; font-size: 0.85em; letter-spacing: 0.12em; opacity: 0.7; }
.dk-sh .no { display: inline-flex; align-items: center; gap: 6px; }
/* panels and boxes get registration marks at their corners */
.dk-panel, .th-in, .ops-col { --rm: rgba(233, 238, 242, 0.55); background-image: linear-gradient(var(--rm), var(--rm)), linear-gradient(var(--rm), var(--rm)), linear-gradient(var(--rm), var(--rm)), linear-gradient(var(--rm), var(--rm)); background-size: 10px 1px, 1px 10px, 10px 1px, 1px 10px; background-position: -1px -1px, -1px -1px, calc(100% + 1px) calc(100% + 1px), calc(100% + 1px) calc(100% + 1px); background-repeat: no-repeat; }
.hx-load { display: flex; align-items: center; justify-content: center; gap: 6px; padding: 40px 0; }
.hx-load i { width: 16px; height: 18px; background: var(--red); clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); animation: hx-p 1.2s ease-in-out infinite; }
.hx-load i:nth-child(2) { animation-delay: .15s; background: #FF6B3D; } .hx-load i:nth-child(3) { animation-delay: .3s; background: #34CFB0; }
.hx-load span { margin-left: 10px; font-family: var(--mono); font-size: 12px; letter-spacing: 0.14em; color: #A89C95; text-transform: uppercase; }
@keyframes hx-p { 0%, 100% { opacity: .25; transform: scale(.8); } 50% { opacity: 1; transform: scale(1); } }
@media (prefers-reduced-motion: reduce) { .hx-load i { animation: none; opacity: .8; } }
.hx-prog { position: fixed; right: 16px; bottom: 16px; z-index: 90; width: 46px; height: 52px; pointer-events: none; transition: opacity .3s; }
.hx-prog svg { width: 100%; height: 100%; display: block; }
.hx-prog b { position: absolute; inset: 0; display: grid; place-items: center; font-family: var(--mono); font-size: 11px; font-weight: 700; color: #FFFFFF; text-shadow: 0 0 4px #000; }
.rd-mini:not([hidden]) ~ .hx-prog, body.has-player .hx-prog { bottom: 96px; }
/* list bullets: the T's stem, a bar with a chisel point */
.dos-body ul, main ul:not([class]) { list-style: none; padding-left: 0; }
.dos-body ul > li, main ul:not([class]) > li { position: relative; padding-left: 18px; }
.dos-body ul > li::before, main ul:not([class]) > li::before { content: ""; position: absolute; left: 2px; top: 0.42em; width: 6px; height: 10px; background: var(--c, var(--red)); clip-path: polygon(0 0, 100% 0, 100% 62%, 50% 100%, 0 62%); }
/* cards and panels: a corner triangle, like the serifs of the I */
.hm-path, .dos, .ac-card, .prod.fw, .au-3 > *, .rd-panel { background-image: linear-gradient(135deg, var(--c, var(--red)) 0 var(--cut), transparent var(--cut)) !important; background-repeat: no-repeat !important; }
/* buttons: one corner cut off at 45 degrees */
html .dk-btn, html .btn, html .rd-chip, html .rd-grp, html .rd-find input, html .at-view, html .dk-find, html .shop-buy { clip-path: polygon(0 0, calc(100% - 10px) 0, 100% 10px, 100% 100%, 0 100%) !important; }
/* outlined buttons keep their edge along the cut */
html .dk-btn.alt, html .rd-chip, html .rd-find input, html .dk-find, html .at-view { background-image: linear-gradient(225deg, transparent 0 6.1px, var(--cut-edge, #4A403C) 6.1px 7.6px, transparent 7.6px) !important; background-repeat: no-repeat !important; background-origin: border-box !important; }
html .rd-chip, html .rd-find input, html .dk-find { --cut-edge: var(--line); }
html .rd-chip:hover, html .rd-chip[aria-expanded="true"], html .dk-btn.alt:hover { --cut-edge: var(--ink); }


/* Monogrid, our own grid font, for headings and the interface; reading text stays in the serif */
:root { --head: 'Monogrid', ui-monospace, monospace; --font: 'Monogrid', ui-monospace, monospace; }
h1, h2, h3, h4, .dk-h1, .rd-h1, .hm-h1, .au-h1, .dk-sh h2, .dk-sh h1, .dh { font-stretch: normal !important; font-weight: 400 !important; letter-spacing: 0 !important; }
html .dk-logo span, html .dk-foot-n span { font-family: 'Monogrid', ui-monospace, monospace !important; text-transform: uppercase !important; letter-spacing: 0.02em !important; font-weight: 400 !important; }
.dk-btn, .btn, .dk-nav a, .chip, .dk-find { letter-spacing: 0 !important; }
@media (max-width: 760px) { html body .hm-h1, html body .hm-t .hm-h1 { font-size: clamp(34px, 10.5vw, 52px) !important; line-height: 0.95 !important; } html .dk-logo span { font-size: 12px !important; } }


/* the app button in the header; hidden inside the installed app */
.dk-get { display: inline-flex; align-items: center; gap: 8px; height: 38px; padding: 0 14px; background: var(--red); color: #000000 !important; font-family: var(--font); font-size: 14px; white-space: nowrap; clip-path: polygon(0 0, calc(100% - 10px) 0, 100% 10px, 100% 100%, 0 100%); }
.dk-get:hover { background: #FFFFFF; }
.dk-get[aria-current="page"] { background: #FFFFFF; }
html.is-app .dk-get, html.is-app [data-app-link] { display: none !important; }
.hm-links { display: flex; flex-wrap: wrap; gap: 10px 26px; margin: 20px 0 0; font-family: var(--font); font-size: 15px; }
html .hm-links a { color: var(--ink); border-bottom: 1px solid #4A403C; padding-bottom: 2px; white-space: nowrap; }
html .dk-nav .dk-nr a.dk-get { flex: none !important; height: 38px !important; padding: 0 14px !important; width: auto !important; color: #000000 !important; }
html .dk-nav .dk-nr a.dk-get::after, html .dk-nav .dk-nr a.dk-get::before { content: none !important; }
.hm-links a:hover { color: #FFFFFF; border-color: #FFFFFF; }
@media (min-width: 761px) and (max-width: 1240px) { html .dk-get span { display: none; } html .dk-nav .dk-nr a.dk-get { padding: 0 12px !important; } }
@media (max-width: 760px) { html .dk-nav .dk-nr a.dk-get { margin-top: 10px; height: 48px !important; justify-content: center; } }

@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; transition-duration: 0.001ms !important; } }
"""

# ---------------------------------------------------------------- the old palette, mapped onto the new one
_C = [
    (r'#(?:090506|0C0708|100A0B|130809|0F0A0B|120B0C)\b', PANEL),
    (r'rgba\((?:9, 5, 6|12, 7, 8|19, 8, 9|15, 10, 11), ([\d.]+)\)', r'rgba(0, 0, 0, \1)'),
    (r'#(?:2B1B1D|241618|1E1214)\b', FAINT),
    (r'#(?:3A2326|4A2B2E|3A3533|4A4442|5A1E22|6E3A3D|6E6461|5A4520)\b', LINE),
    (r'#(?:F2ECE4|ECE4DC|E6DDD3|DCD2CA|D3C9BF|EADFCB|FFD9DA)\b', RED),
    (r'#(?:CFC4BC|BFB3AA|B3A79F|B8ABA4|A89C95|8A7B75|9A908A|8E8681|6E5A55|7A4246|C98A87|BDB4AE|5A4F4C)\b', DIM),
    (r'#(?:FF5A60|E8222A|C81D25|FF8A8E|A80E18|CE121E)\b', RED),
    (r'#39D98A\b', '#34CFB0'),
    (r'#(?:F5B83D|E8A33A)\b', '#F2C14E'),
]
_F = [
    (r"Inter, system-ui, sans-serif|Inter, sans-serif|'JetBrains Mono', ui-monospace, monospace|Lora, Georgia, serif", FONT),
    (r'font-weight: ?(?:800|900)\b', 'font-weight: 700'),
    (r'font-weight: ?400\b', 'font-weight: 500'),
    (r'text-shadow: [^;"]+', 'text-shadow: none'),
]
_RX = [(re.compile(a, re.I), b) for a, b in _C + _F]


def remap(s):
    """Turn the old palette and fonts in generated markup and CSS into the new ones."""
    for rx, b in _RX:
        s = rx.sub(b, s)
    return s


# ---------------------------------------------------------------- the pulsar map
# after the map on the Pioneer plaques: lines from the Sun to fourteen pulsars, each line's length its distance,
# the ticks along it the pulsar's period written in binary; the long horizontal line runs to the centre of the galaxy
PULSAR_LINES = [(58, 300, 0b1100010110010110), (50, 250, 0b1011000111010001), (74, 130, 0b1110100101), (98, 150, 0b10011101011),
                (112, 120, 0b1101001110), (138, 105, 0b100111011), (172, 150, 0b11010110001), (181, 175, 0b100101110101),
                (198, 95, 0b1011101), (232, 140, 0b110010111001), (262, 170, 0b1010011101101), (291, 215, 0b11101001010111),
                (306, 190, 0b1001011100101), (338, 175, 0b1101010011011)]


def pulsar_svg(cx=364, cy=350, w=1400, h=700, c=RED):
    out = [f'<svg class="dk-pulsar" aria-hidden="true" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid meet">']
    lines = PULSAR_LINES + [(0, 980, 0)]
    for n, (ang, ln, bits) in enumerate(lines):
        ln = ln if not bits else 280 + ln * 1.05
        a = math.radians(ang)
        dx, dy = math.cos(a), -math.sin(a)
        x1, y1 = cx + dx * ln, cy + dy * ln
        out.append(f'<path class="pl-l" style="--d: {n * 0.08:.2f}s" d="M{cx} {cy}L{x1:.1f} {y1:.1f}" stroke="{c}" stroke-width="{1.8 if not bits else 1.3}" stroke-dasharray="{ln}" stroke-dashoffset="{ln}"/>')
        if bits:
            nb = bits.bit_length()
            px, py = -dy, dx
            ticks = []
            for k in range(nb):
                t = 0.42 + 0.55 * (k + 0.5) / nb
                bx, by = cx + dx * ln * t, cy + dy * ln * t
                s = 6 if (bits >> (nb - 1 - k)) & 1 else 2.6
                ticks.append(f'M{bx - px * s:.1f} {by - py * s:.1f}L{bx + px * s:.1f} {by + py * s:.1f}')
            out.append(f'<path class="pl-t" style="--d: {0.6 + n * 0.08:.2f}s" d="{" ".join(ticks)}" stroke="{c}" stroke-width="1"/>')
    out.append('</svg>')
    return ''.join(out)


def pulsar_field(c=RED):
    """The pulsar map as a wide field round the Earth: lines out to the edges of the page, a dot at the end of each
    that flashes at its own rate, like the pulsar it stands for."""
    w, h = 2400, 1400
    cx, cy = w / 2, h / 2
    rates = [1.34, 0.71, 2.2, 1.1, 0.53, 1.71, 0.89, 2.6, 1.25, 0.64, 1.96, 0.42, 1.48, 0.97]
    out = [f'<svg class="dk-field" aria-hidden="true" viewBox="0 0 {w} {h}">']
    for n, (ang, ln, bits) in enumerate(PULSAR_LINES):
        ln = 330 + ln * 2.1
        a = math.radians(ang)
        dx, dy = math.cos(a), -math.sin(a)
        x1, y1 = cx + dx * ln, cy + dy * ln
        out.append(f'<path class="pl-l" style="--d: {n * 0.07:.2f}s" d="M{cx} {cy}L{x1:.1f} {y1:.1f}" stroke="{c}" stroke-width="2.6" stroke-dasharray="{ln:.0f}" stroke-dashoffset="{ln:.0f}"/>')
        nb = bits.bit_length()
        px, py = -dy, dx
        ticks = []
        for k in range(nb):
            t = 0.36 + 0.5 * (k + 0.5) / nb
            bx, by = cx + dx * ln * t, cy + dy * ln * t
            s = 9 if (bits >> (nb - 1 - k)) & 1 else 4
            ticks.append(f'M{bx - px * s:.1f} {by - py * s:.1f}L{bx + px * s:.1f} {by + py * s:.1f}')
        out.append(f'<path class="pl-t" style="--d: {0.6 + n * 0.07:.2f}s" d="{" ".join(ticks)}" stroke="{c}" stroke-width="2.2"/>')
        out.append(f'<circle class="pl-p" cx="{x1:.1f}" cy="{y1:.1f}" r="9" fill="{c}" style="--r: {rates[n]}s; --d: {1.4 + n * 0.07:.2f}s"/>')
    out.append(f'<path class="pl-l" style="--d: 0.2s" d="M{cx} {cy}L{w + 200} {cy}" stroke="{c}" stroke-width="3" stroke-dasharray="1400" stroke-dashoffset="1400"/>')
    out.append('</svg>')
    return ''.join(out)


def pulsar_static(c=RED):
    """A still copy of the pulsar map for page backgrounds (assets/pulsar.svg): the Sun at the centre."""
    w, h = 1400, 700
    cx, cy = w / 2, h / 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" stroke="{c}">']
    for ang, ln, bits in PULSAR_LINES:
        ln = 150 + ln * 1.1
        a = math.radians(ang)
        dx, dy = math.cos(a), -math.sin(a)
        x1, y1 = cx + dx * ln, cy + dy * ln
        out.append(f'<path d="M{cx} {cy}L{x1:.1f} {y1:.1f}" stroke-width="1.4"/>')
        nb = bits.bit_length()
        px, py = -dy, dx
        ticks = []
        for k in range(nb):
            t = 0.4 + 0.5 * (k + 0.5) / nb
            bx, by = cx + dx * ln * t, cy + dy * ln * t
            s = 6 if (bits >> (nb - 1 - k)) & 1 else 2.6
            ticks.append(f'M{bx - px * s:.1f} {by - py * s:.1f}L{bx + px * s:.1f} {by + py * s:.1f}')
        out.append(f'<path d="{" ".join(ticks)}" stroke-width="1.2"/>')
        out.append(f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="4" fill="{c}" stroke="none"/>')
    out.append(f'<path d="M{cx} {cy}H{w}" stroke-width="1.8"/><circle cx="{cx}" cy="{cy}" r="7" fill="{c}" stroke="none"/></svg>')
    return ''.join(out)
