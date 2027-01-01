"""/archive/galaxy/: every passage Pluribus knows, placed in space by what it's about (assets/galaxy/space.js).
The positions were worked out once by tools/build_galaxy3.py. If the archive has changed since, each text keeps its old stars and a text that's new
(or has been re-cut) stays out of the picture until that's run again; build() says so."""
import hashlib, json
from array import array
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'assets/galaxy'

def line_up():
    W = json.loads((ROOT / 'librarian/data/works.json').read_text(encoding='utf-8')); n = json.loads((ROOT / 'librarian/data/meta.json').read_text(encoding='utf-8'))['n']
    now = [[w['path'], (W[i + 1]['s'] if i + 1 < len(W) else n) - w['s']] for i, w in enumerate(W)]; was = json.loads((G / 'works.json').read_text(encoding='utf-8'))
    if now != was:
        pts = array('h'); pts.frombytes((G / 'pts.bin').read_bytes()); at, s = {}, 0
        for p, c in was: at[p] = (s, c); s += c
        out = array('h'); lost = []
        for p, c in now:
            if p in at and at[p][1] == c: a = at[p][0]; out.extend(pts[a * 3:(a + c) * 3])
            else: lost.append(p); out.extend([32767] * (c * 3))
        (G / 'pts.bin').write_bytes(out.tobytes()); (G / 'works.json').write_text(json.dumps(now, separators=(',', ':')), encoding='utf-8')
        if lost: print('galaxy: no place yet for', len(lost), 'texts; run tools/build_galaxy3.py.', lost[:5])
    return n, len(W)

def build():
    n, w = line_up(); v = lambda p: hashlib.sha1((ROOT / p).read_bytes()).hexdigest()[:10]
    desc = f'{n:,} passages from {w} texts, placed in space by what they’re about. Fly in and read.'
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#EFE6D2"><title>Galaxy of texts · Technical Invariance Authority</title>
<meta name="description" content="{desc}"><link rel="canonical" href="https://invariancetech.info/archive/galaxy/"><link rel="icon" type="image/png" href="/assets/favicon_32.png?v=3"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="Galaxy of texts"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="https://invariancetech.info/archive/galaxy/"><meta property="og:image" content="https://invariancetech.info/assets/galaxy/og.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/assets/galaxy/galaxy.css?v={v('assets/galaxy/galaxy.css')}"></head>
<body><canvas id="gl" role="img" aria-label="A cloud of {n:,} specks of ink, one for each passage in the archive. The ones about the same subject sit together."></canvas><canvas id="lab" aria-hidden="true"></canvas>
<header class="bar"><a href="/" aria-label="Technical Invariance Authority"><span class="w">Technical Invariance Authority</span><span class="s">TIA</span></a><span class="gap"></span><button type="button" id="hw">How it was made</button><a href="/archive/all/">All texts</a></header>
<main id="p" aria-live="polite"><h1>Galaxy</h1><p class="js">Fetching {n:,} passages…</p><noscript><p>This needs JavaScript. <a href="/archive/all/">The texts are listed here</a>.</p></noscript></main>
<aside id="read" aria-label="The text"><header><h2 id="ti"></h2><button type="button" id="shut">Close</button></header><div id="tx" tabindex="0"></div><div id="near"></div></aside>
<section id="how" hidden><button type="button">Back to the galaxy</button><h2>How it was made</h2>
<p>Every text in the archive was cut into passages of a paragraph or so. That’s {n:,} of them, the same ones Pluribus reads.</p>
<p>A small program read all of it and learnt which words turn up in the same company: “wages” near “hours”, “bread” near “grain”. Each passage then got a position from the words in it, with the rare, telling words counting for more than the common ones. Passages with similar words end up close together, whoever wrote them and whenever.</p>
<p>That gives every passage 160 numbers, which nobody can look at. A method called UMAP squeezed them down to three, keeping neighbours next to each other as well as it could. So trust what’s close together. The distance between two far-off parts of the cloud doesn’t mean much.</p>
<p>The computer found the groups. We looked at what was in each one and wrote the names by hand.</p>
<p>It only knows which words keep company. It doesn’t follow an argument, so it’ll put somebody next to the person they’re attacking. The texts in German and French sit off in islands of their own, because their words never meet the English ones.</p>
<p>Searching looks for your words in the passages, the same way Pluribus does, and it all happens on your device.</p></section>
<script src="/assets/galaxy/space.js?v={v('assets/galaxy/space.js')}"></script></body></html>
"""
    d = ROOT / 'archive/galaxy'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(doc, encoding='utf-8')

if __name__ == '__main__': build()
