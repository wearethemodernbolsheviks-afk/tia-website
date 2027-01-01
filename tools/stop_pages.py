"""/spectre/strikes/ and /spectre/chokepoints/, full screen. The figures, charts and sources are one level down at .../figures/ (spectre_page.py)."""
import hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    'strikes': dict(dir='strikes', js='strike', col='#C9E438', title='Strike: the whole world walks out, 1969 to now', h1='Strike', desc='Every red dot is 10,000 people who walked out. Play it from 1969 to now, or work out how long your strike fund would last.',
                    body='<canvas id="cv" role="img" aria-label="A map of the world. Red dots crowd over each country, one for every 10,000 people on strike that year."></canvas><canvas id="yr" aria-hidden="true"></canvas>', after='<div id="go" hidden></div>', link='<a href="/spectre/strikes/figures/">The figures</a><a href="/archive/luxemburg/massenstreik/">Luxemburg on the mass strike</a>'),
    'chokepoints': dict(dir='choke', js='choke', col='#3A22A6', title='Chokepoints: what stops if you do?', h1='Chokepoints', desc='Say what you do and where. Stop for a week, and see how much work further on was waiting for yours.',
                        body='<canvas id="cv" role="img" aria-label="A map of the world. When you stop work, dots leave from your country and pile up wherever work can’t go on without yours."></canvas>', after='', link='<a href="/spectre/chokepoints/figures/">The figures</a><a href="/atlas/infrastructure/">Ports, mines and straits</a>')}

def build():
    v = lambda p: hashlib.sha1((ROOT / p).read_bytes()).hexdigest()[:10]
    for slug, P in PAGES.items():
        a = f"assets/{P['dir']}/{P['js']}"; u = f'https://invariancetech.info/spectre/{slug}/'; og = f"https://invariancetech.info/assets/{P['dir']}/og.jpg"
        doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="{P['col']}"><title>{P['title']} · Technical Invariance Authority</title>
<meta name="description" content="{P['desc']}"><link rel="canonical" href="{u}"><link rel="icon" type="image/png" href="/assets/favicon_32.png?v=3"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="{P['title']}"><meta property="og:description" content="{P['desc']}"><meta property="og:type" content="website"><meta property="og:url" content="{u}"><meta property="og:image" content="{og}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/{a}.css?v={v(a + '.css')}"></head>
<body>{P['body']}
<header class="bar"><a href="/" aria-label="Technical Invariance Authority"><span class="w">Technical Invariance Authority</span><span class="s">TIA</span></a><span class="gap"></span>{P['link']}</header>
<main id="p" aria-live="polite"><h1>{P['h1']}</h1><noscript><p>This needs JavaScript. <a href="/spectre/{slug}/figures/">The figures are written out here</a>.</p></noscript></main>{P['after']}
<script src="/{a}.js?v={v(a + '.js')}"></script></body></html>
"""
        d = ROOT / 'spectre' / slug; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(doc, encoding='utf-8')

if __name__ == '__main__': build()
