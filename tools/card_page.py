"""/safety/ and /safety/digital/: a few questions, then a card that's about you. The full guidance is on the page too, written out.
   Called from build_archive.build_safety and build_privacy.build."""
import hashlib, html, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
esc = lambda s: html.escape(str(s), quote=True)
META = {'protest': ('Going to a protest', '/safety/', 'Answer five questions and get a card for your pocket: who to ring, what to take and what to say.'),
        'digital': ('Digital security', '/safety/digital/', 'Say who you’re hiding from, and get the few things that matter most.')}

def build(kind, secs, more):
    v = lambda p: hashlib.sha1((ROOT / p).read_bytes()).hexdigest()[:10]
    t, url, d = META[kind]
    lk = lambda x: re.sub(r'(?<![\w/])(/(?:safety/photos|app|share|rooms)/)', r'<a href="\1">\1</a>', esc(x))
    body = ''.join(f'<div><h3>{esc(h)}</h3><ul>{"".join(f"<li>{lk(x)}</li>" for x in items)}</ul></div>' for h, _, items in secs)
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data: blob:; connect-src 'none'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="{'#D3141C' if kind == 'protest' else '#1B2E9C'}"><title>{t} · Technical Invariance Authority</title>
<meta name="description" content="{d}"><link rel="canonical" href="https://invariancetech.info{url}"><link rel="icon" type="image/png" href="/assets/favicon_32.png?v=3"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:type" content="website"><meta property="og:url" content="https://invariancetech.info{url}"><meta property="og:image" content="https://invariancetech.info/assets/card/{kind}.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/assets/card/card.css?v={v('assets/card/card.css')}"></head>
<body data-kind="{kind}"><header class="bar"><a href="/" aria-label="Technical Invariance Authority"><span class="w">Technical Invariance Authority</span><span class="s">TIA</span></a><span class="gap"></span><button type="button" id="list">All of it, written out</button></header>
<main><section id="q" aria-live="polite"><noscript><h2>{t}</h2></noscript></section><section id="m" aria-label="Your card"><div id="win"><div id="paper"></div></div><div id="slot"></div></section></main>
<section id="all" hidden><button type="button" class="b">Back to the card</button><h2>{t}</h2><p>General guidance, not legal advice. Laws differ, so check the rules where you live.</p><div class="c">{body}<div><h3>Read more</h3>{more}</div></div></section>
<noscript><style>body{{overflow:auto;height:auto}}#all[hidden]{{display:block!important;position:static}}#m,#q,#all>button,.bar button{{display:none}}</style></noscript>
<script src="/assets/card/card.js?v={v('assets/card/card.js')}"></script></body></html>
"""
    p = ROOT / url.strip('/'); p.mkdir(parents=True, exist_ok=True); (p / 'index.html').write_text(doc, encoding='utf-8')
