"""/technate/: a game. Writes technate/index.html, and with `python3 tools/build_technate.py one <file>` a copy in a single file to hand to somebody."""
import base64, hashlib, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; A = ROOT / 'assets/technate'
v = lambda p: hashlib.sha1((ROOT / p).read_bytes()).hexdigest()[:10]
T, D = 'Technate: turn the handle until there’s enough', 'The engineers take over North America and run it on energy instead of money. Then the people on shift take it off them. A game that starts with a handle in a cellar and ends with the stars.'
U = 'https://invariancetech.info/technate/'
def body(src):
    return f"""<canvas id="cv" data-map="{src('earth.jpg')}" role="img" aria-label="An engraving on red: a handle and its wheels, then a continent, the planet, the sun and the stars, filling up with light as you go."></canvas><canvas id="bt" aria-hidden="true"></canvas>
<header class="bar"><a href="https://invariancetech.info/" aria-label="Technical Invariance Authority"><span class="w">Technical Invariance Authority</span><span class="s">TIA</span></a><span class="gap"></span><button data-a="snd" id="snd">Sound</button><button data-a="real">What’s real</button><button data-a="wipe">Start again</button></header>
<div id="title"><h1>Technate</h1><div class="w"><p>The engineers take over North America and run it on energy instead of money. Then the people on shift take it off them. It starts with a handle in a cellar, and it takes about an hour and a half. It keeps your place.</p><div class="bs"></div></div><noscript><p>This needs JavaScript.</p></noscript></div>
<div id="top"><p id="n" aria-hidden="true"></p><p id="cmp"></p></div>
<div id="L"></div><div id="Rt"><div id="rg"></div><div id="ord"></div><div id="slip" aria-live="polite"></div></div>
<div id="mid"></div><div id="scope" hidden></div><div id="fin" hidden></div><div id="pg" role="dialog" aria-modal="true" hidden></div>"""
JS = ['sim.js', 'words.js', 'draw.js', 'battle.js', 'technate.js']
def build():
    src = lambda f: f'/assets/technate/{f}?v={v("assets/technate/" + f)}'
    og = 'https://invariancetech.info/assets/technate/og.jpg'
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#C6120A"><title>{T} · Technical Invariance Authority</title>
<meta name="description" content="{D}"><link rel="canonical" href="{U}"><link rel="icon" type="image/png" href="/assets/favicon_32.png?v=3"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="{T}"><meta property="og:description" content="{D}"><meta property="og:type" content="website"><meta property="og:url" content="{U}"><meta property="og:image" content="{og}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="{src('technate.css')}"></head>
<body class="ti">{body(src).replace('https://invariancetech.info/"', '/"')}
{''.join(f'<script src="{src(f)}"></script>' for f in JS)}</body></html>
"""
    d = ROOT / 'technate'; d.mkdir(exist_ok=True); (d / 'index.html').write_text(doc, encoding='utf-8')
def one(out):
    b = lambda p, m: f'data:{m};base64,' + base64.b64encode(p.read_bytes()).decode()
    F = ROOT / 'assets/fonts'; fonts = f"@font-face{{font-family:'Invariance Orbit';src:url({b(F / 'InvarianceOrbit.woff2', 'font/woff2')}) format('woff2');font-weight:100 900}}@font-face{{font-family:'Invariance Text';src:url({b(F / 'InvarianceText-latin.woff2', 'font/woff2')}) format('woff2');font-weight:250 800}}"
    src = lambda f: b(A / f, 'image/jpeg')
    Path(out).write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Technate</title><meta name="claude:search" content="Technate, an incremental (clicker) game about energy, in the line of Universal Paperclips. You turn a handle in a cellar, electrify North America for the engineers of the 1930s Technate, take it over with the people on shift, then go on to fusion, a sun ringed with mirrors, self-copying probes, miniature planet battles and antimatter. Engraved line art on red."><style>{fonts}{(A / 'technate.css').read_text()}</style></head><body class="ti">{body(src)}{''.join('<script>' + (A / f).read_text().replace('</script', '<\\/script') + '</script>' for f in JS)}</body></html>""", encoding='utf-8')
if __name__ == '__main__': one(sys.argv[2]) if sys.argv[1:2] == ['one'] else build()
