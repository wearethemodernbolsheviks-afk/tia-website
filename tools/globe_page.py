"""The atlas (/atlas/): one full-screen globe, and everything on it written out as a list for anyone who'd rather read it.
   Called from build_archive.py with the atlas items."""
import hashlib, html, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
esc = lambda s: html.escape(str(s), quote=True)
DESC = 'Every rising, war and party on one globe, from 1776 to now. Then it keeps going.'

def build(items):
    v = lambda p: hashlib.sha1((ROOT / p).read_bytes()).hexdigest()[:10]
    regs = json.loads((ROOT / 'assets/atlas_regions.json').read_text(encoding='utf-8')); revs = json.loads((ROOT / 'assets/revolutions.json').read_text(encoding='utf-8'))['revs']
    li = lambda i, y, t, d: f'<li><a href="#{esc(i)}"><b>{esc(y)}</b>{esc(t)}</a><p>{esc(d)}</p></li>'
    span = lambda r: str(r['y0']) + ('' if r['y1'] == r['y0'] else ' to now' if r['y1'] >= 2026 else '–' + str(r['y1']))
    sec = lambda h, L: f'<h3>{h}</h3><ul>{"".join(L)}</ul>'
    kind = lambda *k: [li(i['id'], i['y'], i['t'], f"{i['p']}. {i['d']}") for i in sorted((x for x in items if x['k'] in k), key=lambda x: x['y'])]
    lst = sec('Revolutions', [li(r['id'], r['y'], r['n'], r['a']) for r in revs]) + sec('Events and wars', kind('event', 'war')) + sec('States', [li(r['id'], span(r), r['n'], r['d']) for r in regs]) + sec('Parties', kind('party')) + sec('People', kind('person'))
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#070809"><title>Atlas · Technical Invariance Authority</title>
<meta name="description" content="{DESC}"><link rel="canonical" href="https://invariancetech.info/atlas/"><link rel="icon" type="image/png" href="/assets/favicon_32.png?v=3"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="Atlas"><meta property="og:description" content="{DESC}"><meta property="og:type" content="website"><meta property="og:url" content="https://invariancetech.info/atlas/"><meta property="og:image" content="https://invariancetech.info/assets/globe/og.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/assets/globe/globe.css?v={v('assets/globe/globe.css')}"></head>
<body><div id="year" aria-hidden="true"><span></span></div><canvas id="gl" aria-label="A globe of dots. Drag to turn it. Everything on it is also written out as a list." role="img"></canvas><canvas id="lab" aria-hidden="true"></canvas><div id="shade" aria-hidden="true"></div>
<header class="bar"><a href="/" aria-label="Technical Invariance Authority"><span class="w">Technical Invariance Authority</span><span class="s">TIA</span></a><span class="gap"></span><button type="button" id="open" aria-expanded="false" aria-controls="pick">Choose</button><button type="button" id="list">As a list</button><button type="button" id="snd" aria-pressed="false">Sound off</button></header>
<main><div id="say" aria-live="polite"><h1>Atlas</h1><p>{DESC}</p></div><ul id="key"></ul></main>
<div id="dock"><div class="l"><button type="button" id="play">Play</button></div><div id="trace" role="slider" tabindex="0" aria-label="Year"><canvas></canvas></div><div class="rr"><button type="button" id="prev" aria-label="Back one">Back</button><button type="button" id="next" aria-label="On one">Next</button><button type="button" id="fast">Faster</button></div></div>
<aside id="pick" aria-label="Choose what to watch"><header><input type="search" placeholder="Find a place, a year, a name" aria-label="Find anything on the globe" autocomplete="off"><button type="button">Close</button></header><div class="in"></div></aside>
<section id="all" hidden><button type="button" class="b">Back to the globe</button><h2>All of it, written out</h2><p>Pick one to see it on the globe. There are more maps: <a href="/atlas/borders/">borders in figures</a>, <a href="/atlas/revolutions/">the revolutions written out</a>, <a href="/atlas/narrows/">narrow places</a> and <a href="/atlas/infrastructure/">infrastructure in 3D</a>.</p>{lst}</section>
<noscript><style>body{{overflow:auto}}#all[hidden]{{display:block!important;position:static}}#dock,#say,#gl,#all>button,.bar button{{display:none}}</style></noscript>
<script src="/assets/globe/globe.js?v={v('assets/globe/globe.js')}"></script></body></html>
"""
    (ROOT / 'atlas').mkdir(exist_ok=True); (ROOT / 'atlas/index.html').write_text(doc, encoding='utf-8')

if __name__ == '__main__':
    build(json.loads((ROOT / 'archive/atlas.json').read_text(encoding='utf-8')))
