"""/spectre/capital/: say where you work and see what they make off you. The figures written out, the charts and the investigation board are at /spectre/capital/files/ (spectre_page.py)."""
import hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DESC = 'Type in where you work and see what they make off you, every hour you’re there.'

def build():
    v = lambda p: hashlib.sha1((ROOT / p).read_bytes()).hexdigest()[:10]
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#EA6E12"><title>The map of capital: what do they make off you? · Technical Invariance Authority</title>
<meta name="description" content="{DESC}"><link rel="canonical" href="https://invariancetech.info/spectre/capital/"><link rel="icon" type="image/png" href="/assets/favicon_32.png?v=3"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="What do they make off you?"><meta property="og:description" content="{DESC}"><meta property="og:type" content="website"><meta property="og:url" content="https://invariancetech.info/spectre/capital/"><meta property="og:image" content="https://invariancetech.info/assets/money/og.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/assets/money/money.css?v={v('assets/money/money.css')}"></head>
<body><canvas id="art" role="img" aria-label="500 clusters of dots, one for each company. Every dot is a billion dollars of profit."></canvas><div id="tip" hidden></div>
<header class="bar"><a href="/" aria-label="Technical Invariance Authority"><span class="w">Technical Invariance Authority</span><span class="s">TIA</span></a><span class="gap"></span><a href="/spectre/capital/files/#how-concentrated-is-it">The figures</a><a href="/capital/the-trick/">How they do it</a></header>
<main id="p" aria-live="polite"><h2>What do they make off you?</h2><noscript><p>This needs JavaScript. <a href="/spectre/capital/files/">The figures are written out here</a>.</p></noscript></main>
<script src="/assets/money/money.js?v={v('assets/money/money.js')}"></script></body></html>
"""
    d = ROOT / 'spectre/capital'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(doc, encoding='utf-8')

if __name__ == '__main__': build()
