"""/plan/: you run an economy for a year and watch four people live in it. The machinery underneath, with its world plan and scale test, is /plan/engine/ (build_cyber.py)."""
import hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DESC = 'Run a whole economy for a year, without bosses or profit, and watch what it does to four people.'

def build():
    v = lambda p: hashlib.sha1((ROOT / p).read_bytes()).hexdigest()[:10]
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#F2C62E"><title>The plan: you run it · Technical Invariance Authority</title>
<meta name="description" content="{DESC}"><link rel="canonical" href="https://invariancetech.info/plan/"><link rel="icon" type="image/png" href="/assets/favicon_32.png?v=3"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="You run it"><meta property="og:description" content="{DESC}"><meta property="og:type" content="website"><meta property="og:url" content="https://invariancetech.info/plan/"><meta property="og:image" content="https://invariancetech.info/assets/plan/og.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/assets/plan/plan.css?v={v('assets/plan/plan.css')}"></head>
<body><canvas id="art" role="img" aria-label="Three words, Sleep, Work and Free, filled with 3,000 dots. Each dot is a person, and moves to the word for what they’re doing at this hour."></canvas>
<header class="bar"><a href="/" aria-label="Technical Invariance Authority"><span class="w">Technical Invariance Authority</span><span class="s">TIA</span></a><span class="gap"></span><a href="/plan/engine/">How it works</a><a href="/plan/world/">The whole world</a></header>
<main><section id="side" aria-live="polite" aria-label="Four people"></section>
<section id="ask" aria-label="What to do"><noscript><h2>The plan needs JavaScript</h2><p><a href="/plan/engine/">How it works</a> is written out.</p></noscript></section></main>
<div id="dock"><dl id="nums"></dl><div class="l"><button type="button" id="play">Play</button><button type="button" id="fast">Faster</button></div><canvas id="yr" aria-hidden="true"></canvas><div id="when"></div></div>
<script src="/assets/cyber/core.js?v={v('assets/cyber/core.js')}"></script><script src="/assets/cyber/year.js?v={v('assets/cyber/year.js')}"></script><script src="/assets/plan/plan.js?v={v('assets/plan/plan.js')}"></script></body></html>
"""
    (ROOT / 'plan').mkdir(exist_ok=True); (ROOT / 'plan/index.html').write_text(doc, encoding='utf-8')

if __name__ == '__main__': build()
