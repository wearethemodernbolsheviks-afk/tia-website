"""Capital in motion (/capital/): what every chapter shares. A chapter is a module (capital_10.py, capital_15.py, capital_25.py) with its words, figures and sources, and a file of scenes in tools/capital/.
Every quotation is looked up in the archive's own text of the chapter when the page is built, and the build stops if a word is different.
The whole chapter, German beside English, goes to assets/capital/NN.json (tools/align.py pairs the paragraphs)."""
import html
import json
import re
from pathlib import Path
import align
ROOT = Path(__file__).resolve().parents[1]
esc = html.escape
EN_P, DE_P = '/archive/marx/capital-volume-one/', '/archive/werke/23-000/'
VOLS = {1: (EN_P, DE_P), 2: ('/archive/marx/capital-volume-two/', '/archive/werke/24-000/')}                              # a module says VOL = 2 if it isn't from the first volume
CHAPTERS = [1, 2, 4, 10, 11, 15, 16, 23, 25, 26, 201, 207, 218]                                                                    # the first chapter of each page, as in capital_NN.py
ORDER = [('the-commodity', 'Chapter 1', 'The commodity'), ('money', 'Chapters 2 and 3', 'Money'), ('the-trick', 'Chapters 4 to 9', 'The trick'), ('the-working-day', 'Chapter 10', 'The working day'), ('many-hands', 'Chapters 11 to 14', 'Many hands'), ('machinery', 'Chapter 15', 'Machinery'),
         ('wages', 'Chapters 16 to 22', 'Wages'), ('accumulation', 'Chapters 23 and 24', 'Accumulate!'), ('the-reserve-army', 'Chapter 25', 'The reserve army'), ('blood-and-fire', 'Chapters 26 to 33', 'Blood and fire'),
         ('round-and-round', 'Volume two, chapters 1 to 6', 'Round and round'), ('fast-and-slow', 'Volume two, chapters 7 to 17', 'Fast and slow'), ('does-it-fit', 'Volume two, chapters 18 to 21', 'Does it fit?')]
WORDS = {}                                                                                                            # chapter: how many words its text has, for the hub
R, I, D, M = '#FF3038', '#F1E7D2', '#4A4740', '#8C8474'

CSS = """
.wd { position: relative; display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(320px, 430px); gap: 0 48px; align-items: start; }
.wd-view { position: sticky; top: 64px; height: calc(100vh - 84px); min-height: 420px; } .wd-view canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
.wd-key { position: absolute; left: 0; bottom: 4px; margin: 0; padding: 0; list-style: none; display: flex; flex-wrap: wrap; gap: 4px 20px; font: 400 15px/1.3 var(--mono); color: #B9B09E; } .wd-key i { display: inline-block; width: 11px; height: 11px; margin-right: 8px; background: var(--wk) !important; }
.wd-step { min-height: 96vh; display: flex; flex-direction: column; justify-content: center; padding: 40px 0; box-sizing: border-box; } .wd-step:last-child { min-height: 110vh; }
.wd-step h2 { margin: 0 0 16px !important; font-size: clamp(26px, 2.5vw, 40px) !important; line-height: 1.08 !important; color: #F1E7D2 !important; } .wd-step p { margin: 0 0 14px; font-size: 18px; line-height: 1.58; color: #F1E7D2; }
.wd blockquote, .wd-lost blockquote { margin: 4px 0 18px; padding: 0 0 0 16px; border-left: 2px solid #FF3038; } .wd blockquote p { margin: 0 0 6px; color: #F1E7D2; } .wd blockquote a { font-size: 15px; color: #B9B09E; }
.wd .n { font-size: 15.5px; color: #B9B09E; } .wd b.r { font-weight: 400; color: #FF5A55; } .wd b.i { font-weight: 400; color: #FFFFFF; }
.wd-b { display: flex; flex-wrap: wrap; gap: 8px; margin: 2px 0 16px; } .wd button, .wd-read button, .wd-read select { font: 400 16px/1.25 var(--mono); color: #F1E7D2; background: #0D1012; border: 1px solid rgba(241,231,210,.42); min-height: 44px; padding: 8px 13px; cursor: pointer; } .wd button:hover, .wd-read button:hover, .wd [aria-pressed="true"], .wd-read [aria-pressed="true"] { background: #F1E7D2; color: #040607; }
.wd label { display: block; margin: 0 0 12px; font-size: 16px; color: #F1E7D2; } .wd label output { color: #FF5A55; } .wd input[type="range"] { display: block; width: 100%; height: 44px; margin: 0; accent-color: #FF3038; cursor: pointer; }
.wd-out { min-height: 3.2em; } .wd-w h3 { margin: 0; font: 400 21px/1.25 var(--mono); color: #FF5A55; } .wd-w > p:first-of-type { color: #B9B09E; font-size: 16px; margin-bottom: 12px; } .wd-ws { min-height: 21em; }
.wd-now { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 34px 40px; } .wd-now > div { border-top: 1px solid rgba(241,231,210,.3); padding-top: 14px; } .wd-now h3 { margin: 0 0 8px !important; font: 500 clamp(26px, 2.6vw, 40px)/1.05 var(--display, "Invariance Orbit", Invariance Text, monospace) !important; color: #FF3038 !important; } .wd-now p { margin: 0 0 8px; font-size: 17px; line-height: 1.55; } .wd-now small { display: block; font-size: 14.5px; line-height: 1.5; color: #B9B09E; } .wd-now small a { color: inherit; }
.wd-lost > div { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1.25fr); gap: 10px 36px; border-top: 1px solid rgba(241,231,210,.3); padding: 18px 0; } .wd-lost p { margin: 0; font-size: 17px; line-height: 1.55; } .wd-lost p:first-child { color: #F1E7D2; font-size: 20px; } .wd-lost p:nth-child(2) { color: #FF5A55; font-size: 20px; }
.wd-read { scroll-margin-top: 80px; } .wd-bar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 0 0 22px; } .wd-bar select { flex: 1; min-width: 220px; max-width: 420px; } .wd-rows h3 { margin: 34px 0 14px; font: 400 21px/1.3 var(--mono); color: #FF5A55; }
.wd-row { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0 44px; padding: 8px 0; } .wd-row p { margin: 0 0 12px; font-size: 17px; line-height: 1.62; } .wd-row > div:last-child p { color: #CFC4AF; } .wd-rows.en .wd-row, .wd-rows.de .wd-row { grid-template-columns: minmax(0, 78ch); } .wd-rows.en .wd-row > div:last-child, .wd-rows.de .wd-row > div:first-child { display: none; } .wd-rows.de .wd-row > div:last-child p { color: #F1E7D2; }
.wd-turn { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 20px 40px; } .wd-turn a { border-top: 1px solid rgba(241,231,210,.3); padding: 16px 0; text-decoration: none !important; color: #F1E7D2; } .wd-turn small { display: block; font: 400 15px/1.4 var(--mono); color: #B9B09E; } .wd-turn b { display: block; margin-top: 4px; font: 500 clamp(24px, 2.8vw, 44px)/1.1 var(--display, "Invariance Orbit", Invariance Text, monospace); } .wd-turn a:hover b { color: #FF5A55; } .wd-turn .nx { text-align: right; grid-column: 2; }
.wd-txt p { max-width: 74ch; font-size: 17px; line-height: 1.6; }
@media (max-width: 980px) { .wd { grid-template-columns: minmax(0, 1fr); } .wd-view { top: 0; height: 47vh; min-height: 0; z-index: 2; background: rgb(11, 8, 6) !important; margin: 0 calc(var(--pad, 20px) * -1); } .wd-key { left: var(--pad, 20px); right: var(--pad, 20px); font-size: 14px; gap: 2px 14px; } .wd-step { min-height: 92vh; justify-content: flex-start; padding: 26px 0 40px; } .wd-step p { font-size: 17px; } .wd-now { grid-template-columns: minmax(0, 1fr); } .wd-lost > div { grid-template-columns: minmax(0, 1fr); } }
@media (min-width: 621px) and (max-width: 980px) { .wd-now { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 760px) { .wd-turn { grid-template-columns: minmax(0, 1fr); } .wd-turn .nx { text-align: left; grid-column: 1; } .wd-row { grid-template-columns: minmax(0, 1fr); border-top: 1px solid rgba(241,231,210,.18); padding-top: 14px; } }
"""



def join(num):
    """head + kit, if the chapter asks for it + chapter + tail = one script"""
    d = ROOT / 'tools/capital'; kit = ('kit',) if '/* kit' in (d / f'{num}.js').read_text(encoding='utf-8')[:80] else (); (ROOT / f'assets/capital-{num}.js').write_text(''.join((d / f'{n}.js').read_text(encoding='utf-8') for n in ('head', *kit, str(num), 'tail')), encoding='utf-8')


def buttons(label, attr, *o): return f'<div class="wd-b" role="group" aria-label="{label}">' + ''.join(f'<button type="button" data-{attr}="{k}" aria-pressed="{"true" if k == 0 else "false"}">{t}</button>' for k, t in enumerate(o)) + '</div>'
def slider(label, name, lo, hi, val, step=1): return f'<label>{label} <output data-o="{name}">{val}</output><input type="range" id="wd-{name}" min="{lo}" max="{hi}" step="{step}" value="{val}"></label>'
def out(name, h=4.8): return f'<p class="wd-out" id="wd-t-{name}" aria-live="polite" style="min-height: {h}em"></p>'


def cut(L, start, end, heads, lang):
    """the paragraphs of a run of chapters without their notes: from the one that matches start up to the one that matches end; heads opens a new chapter"""
    a = find(L, lambda t: re.search(start, t[:140])); b = find(L, lambda t: re.search(end, t[:140]), a + 1); got = []; on = True; en = lang == 'en'
    for p, t in L[a:b]:
        if re.match(heads, t): on = True
        elif re.match(r'\[\d+\] ' if en else r'\(\d{1,3}[a-z]?\) ', t): on = False
        if on and '| Inhalt |' not in t and not re.fullmatch(r'[_\s]+', t): got.append((p, re.sub(r'\s?\^', '', t) if en else re.sub(r'\s?\([1-9]\)', '', t)))
    return got


def find(L, test, start=0): return next(i for i in range(start, len(L)) if test(L[i][1]))


class Text:
    """One chapter in both languages. c.english() and c.german() give [(paragraph id, text)] without notes and tables; heads are the patterns that open each section."""
    def __init__(self, c):
        self.c = c; self.ep, self.dp = VOLS[getattr(c, 'VOL', 1)]; self.en = c.english(align.paragraphs(self.ep)); self.de = [(p, re.sub(r'\s?\(\d{2,3}a?\)', '', t)) for p, t in c.german(align.paragraphs(self.dp))]
        self.ent, self.det = ' '.join(t for p, t in self.en), ' '.join(t for p, t in self.de); self.words = sum(len(t.split()) for p, t in self.en)

    def quote(self, *parts):
        hit = [p for p, t in self.en if all(x in t for x in parts)]
        assert hit, ('not in the chapter', self.c.NUM, parts)
        inner = lambda x: x.strip('“”').replace('“', '‘').replace('”', '’')                                     # quotation marks inside ours become single
        return '<blockquote><p>“' + ' … '.join(esc(inner(x)) for x in parts) + f'”</p><a href="{self.ep}#{hit[0]}">Read it in place</a></blockquote>'

    def has(self, *words):
        """figures and phrases a step leans on; the build stops if one isn't in the chapter"""
        for w in words: assert w in self.ent, ('not in the chapter', self.c.NUM, w)
        return ''

    def write(self):
        c = self.c; n = len(c.SECT); es = [find(self.en, lambda t, h=h: re.search(h, t[:90])) for h in c.EN_HEADS] + [len(self.en)]; ds = [find(self.de, lambda t, h=h: re.match(h, t)) for h in c.DE_HEADS] + [len(self.de)]
        assert len(es) == len(ds) == n + 1 and es == sorted(es) and ds == sorted(ds), (es, ds); rows = []; pairs = 0
        for s in range(n):
            e, d = self.en[es[s] + 1:es[s + 1]], self.de[ds[s] + 1:ds[s + 1]]; out = []
            for A, B in align.align_work(e, d): out.append([[list(e[i]) for i in A], [list(d[j]) for j in B]]); pairs += 1
            rows.append(dict(en=c.SECT[s][0], de=c.SECT[s][1], rows=out))
        (ROOT / 'assets/capital').mkdir(exist_ok=True); (ROOT / f'assets/capital/{c.NUM}.json').write_text(json.dumps(rows, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); return pairs


def build(page, dm, ABOUT_CSS, _v, c):
    x = Text(c); pairs = x.write(); join(c.NUM); label = getattr(c, 'LABEL', f'Chapter {c.NUM}')
    for g, e, _ in c.LOST: assert g in x.det and e in x.ent, (g, e)
    S = c.steps(x); steps = ''.join(f'<section class="wd-step" id="s-{i}" data-s="{i}" data-key="{esc(json.dumps(k), quote=True)}"><h2>{t}</h2>{h}</section>' for i, k, t, h in S)
    now = ''.join(f'<div><h3>{esc(n)}</h3><p>{esc(t)}</p><small>' + '; '.join(f'<a href="{u}">{esc(s)}</a>' for s, u in src) + '</small></div>' for n, t, src in c.NOW)
    lost = ''.join(f'<div><p lang="de">{esc(g)}</p><p>{esc(e if not e.isupper() else e.capitalize())}</p><p>{esc(t)}</p></div>' for g, e, t in c.LOST)
    opts = ''.join(f'<option value="{i}">{i + 1}. {esc(e)}</option>' for i, (e, d) in enumerate(c.SECT)); url = f'/capital/{c.SLUG}/'; js = f'assets/capital-{c.NUM}.js'
    k = next(i for i, o in enumerate(ORDER) if o[0] == c.SLUG); turn = ''.join(f'<a class="{n}" href="/capital/{o[0]}/"><small>{w}: {o[1]}</small><b>{o[2]}</b></a>' for n, w, o in (('pv', 'Before', ORDER[k - 1] if k else None), ('nx', 'Next', ORDER[k + 1] if k + 1 < len(ORDER) else None)) if o)
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap"><p class="dk-kick" style="color: #F2C14E">{dm('#F2C14E')}<a href="/capital/" style="color: inherit">Capital in motion</a> · {label}{dm('#F2C14E')}</p><h1 class="dk-h1">{c.TITLE}</h1>
    <p class="dk-lede">{c.LEDE}</p>
    <p><a class="dk-btn alt" href="#read">Go straight to the text →</a></p></section>
  <section class="dk-sec ab-wrap"><div class="wd" id="wd"><div class="wd-view"><canvas id="wd-cv" role="img" aria-label="{c.ALT}"></canvas><ul class="wd-key" id="wd-key" aria-hidden="true"></ul></div><div class="wd-steps">{steps}</div></div></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>{getattr(c, 'NOWHEAD', 'The same fight now')}</h2></div><div class="wd-now">{now}</div></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>What happened in translation</h2></div><div class="wd-lost">{lost}</div></section>
  <section class="dk-sec ab-wrap wd-read" id="read" data-src="/assets/capital/{c.NUM}.json?v={_v(f'assets/capital/{c.NUM}.json')}"><div class="dk-sh"><h2>{'The whole text' if hasattr(c, 'LABEL') else 'The whole chapter'}</h2></div>
    <div class="wd-bar"><select id="wd-sec" aria-label="Section">{opts}</select><button type="button" data-lang="both" aria-pressed="true">Both</button><button type="button" data-lang="en" aria-pressed="false">English</button><button type="button" data-lang="de" aria-pressed="false">Deutsch</button></div>
    <div class="wd-rows" id="wd-rows"><p>The text loads when you get here. You can also read it <a href="{x.ep}#{x.en[0][0]}">in English</a> or <a href="{x.dp}#{x.de[0][0]}">in German</a> in the archive.</p></div></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>About this version</h2></div><div class="wd-txt">{c.about(f'{x.ep}#{x.en[0][0]}')}</div></section>
  <section class="dk-sec ab-wrap"><nav class="wd-turn" aria-label="Chapters">{turn}</nav></section>
</div>"""
    out = page(f'{c.TITLE} · Capital, {label.lower()} · TIA', c.DESC, url, body, css=ABOUT_CSS + CSS + getattr(c, 'CSS', ''), script=False, active='Archive', scripts=f'<script src="/{js}?v={_v(js)}" defer></script>\n')
    d = ROOT / 'capital' / c.SLUG; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8'); WORDS[c.NUM] = x.words; return len(S), pairs, x.words


HUB_CSS = """
.cm { display: grid; gap: 0; } .cm a { display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: 20px 48px; align-items: center; padding: 34px 0; border-top: 1px solid rgba(241,231,210,.3); text-decoration: none !important; color: inherit; } .cm a:last-child { border-bottom: 1px solid rgba(241,231,210,.3); }
.cm svg { width: 100%; height: auto; display: block; } .cm h2 { margin: 0 0 10px !important; font-size: clamp(28px, 3.6vw, 56px) !important; line-height: 1.05 !important; } .cm a:hover h2 { color: #FF5A55 !important; } .cm p { margin: 0 0 8px; font-size: 18px; line-height: 1.55; max-width: 62ch; } .cm .n { color: #B9B09E; font-size: 16px; }
@media (max-width: 760px) { .cm a { grid-template-columns: 96px minmax(0, 1fr); gap: 12px 20px; } }
"""


def hub(page, dm, ABOUT_CSS):
    from math import cos, sin, tau
    ring = ''.join(f'<circle cx="{110 + cos(k / 72 * tau - tau / 4) * r:.1f}" cy="{110 + sin(k / 72 * tau - tau / 4) * r:.1f}" r="2.1" style="fill: {R if 18 <= k < 54 else D}"/>' for k in range(72) for r in (60, 71, 82, 93))
    warp = ''.join(f'<circle cx="{20 + k * 12}" cy="{18 + j * 9.2 + (k % 3) * 3:.1f}" r="1.7" style="fill: {I}"/>' for k in range(16) for j in range(18)) + ''.join(f'<rect x="{18 + k * 12}" y="188" width="4" height="16" style="fill: {R}"/>' for k in range(16))
    crowd = ''.join(f'<circle cx="{20 + k % 16 * 12}" cy="{18 + k // 16 * 11}" r="2.3" style="fill: {I}"/>' for k in range(144) if k % 16 * 7 % 5 or k // 16 % 3) + ''.join(f'<circle cx="{20 + (sin(k * 127.1 + 3) * 43758.5) % 1 * 180:.0f}" cy="{138 + (sin(k * 311.7 + 9) * 43758.5) % 1 * 66:.0f}" r="2.3" style="fill: {R}"/>' for k in range(70))
    drip = ''.join(f'<circle cx="{110 + cos(k * 2.4) * (k + .5) ** .5 * 4.6:.1f}" cy="{74 + sin(k * 2.4) * (k + .5) ** .5 * 4.6:.1f}" r="1.9" style="fill: {I}"/>' for k in range(160)) + ''.join(f'<circle cx="{58 + c * 9.5:.1f}" cy="{74 + (1 - (abs(c - 5.5) / 5.9) ** 2) ** .5 * 60 + j * 8:.1f}" r="2.1" style="fill: {R}"/>' for c in range(12) for j in range(2 + int((sin(c * 12.9 + 2) * 43758.5) % 1 * 7)))
    TB = [(x, y) for x in range(20, 201, 12) for y in (150, 162)] + [(x, y) for x in (32, 44, 176, 188) for y in range(66, 145, 12)]
    head = ''.join(f'<circle cx="{x}" cy="{y}" r="3" style="fill: #C79A62"/>' for x, y in TB) + ''.join(f'<circle cx="{110 + cos(k * .42) * (4 + k * .75):.1f}" cy="{178 + k * .7 - abs(sin(k * .42)) * 3:.1f}" r="2" style="fill: {R}"/>' for k in range(46))
    stack = ''.join(f'<circle cx="{38 + k % 6 * 11}" cy="{196 - k // 6 * 11}" r="2.6" style="fill: {M if k < 72 else I}"/>' for k in range(90)) + ''.join(f'<circle cx="{128 + k % 6 * 11}" cy="{196 - k // 6 * 11}" r="2.6" style="fill: {M if k < 72 else I if k < 84 else R}"/>' for k in range(102))
    dot = lambda x, y, r, c: f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" style="fill: {c}"/>'
    coin = ''.join(dot(110 + cos(k * 2.4) * (k + .5) ** .5 * 6, 110 + sin(k * 2.4) * (k + .5) ** .5 * 6, 2.4, '#D9A93F' if k < 150 else D) for k in range(230))
    hands = ''.join(dot(30 + s * 13.6, 186 - s * 11.6 - a, 2.6, '#D9A93F') for s in range(13) for a in (17,)) + ''.join(dot(30 + s * 13.6 + dx, 186 - s * 11.6 + dy, 2.2, I) for s in range(13) for dx, dy in ((0, -6), (-3, 0), (3, 0), (-3, 5), (3, 5), (0, 3))) + ''.join(dot(14 + k * 4.4, 210 - k * 3.75, 1.4, M) for k in range(44))
    slip = ''.join(dot(26 + h % 4 * 46 + j % 5 * 7.4, 40 + h // 4 * 52 + j // 5 * 7.4, 2.4, I if h < 6 else R) for h in range(12) for j in range(25))
    spiral = ''.join(dot(110 + cos(k * .17) * (6 + k * .245), 110 + sin(k * .17) * (6 + k * .245), 1.6 + k * .0036, I if k < 60 else R) for k in range(370))
    rows = [('the-commodity', head, 'The commodity', 'Chapter 1', 'A coat, a roll of linen, and what they’ve got in common. How things came to have a price, where money comes from, and the table that stands on its head.', '19 steps, and the 18,000 words of the chapter in English and German'),
            ('money', coin, 'Money', 'Chapters 2 and 3', 'Why swapping doesn’t work, what a price is made of, how a coin wears down to a piece of paper, and the day everybody wants cash.', '17 steps, and the 20,000 words of both chapters in English and German'),
            ('the-trick', stack, 'The trick', 'Chapters 4 to 9', 'He pays a fair price for everything and sells at a fair price, and there’s more money at the end. The riddle, the man who’s for sale, and twenty pounds of yarn.', '16 steps, and the 30,000 words of the six chapters in English and German'),
            ('the-working-day', ring, 'The working day', 'Chapter 10', 'How long can somebody else have you for? The boyar’s land, the stolen minutes, the witnesses, and ten hours won in a fight that lasted decades.', '16 steps, and the 22,000 words of the chapter in English and German'),
            ('many-hands', hands, 'Many hands', 'Chapters 11 to 14', 'What people can do together that none of them can do alone, and who gets it. The masons on the ladder, seventy-two people making a needle, and the 500 hammers of Birmingham.', '18 steps, and the 22,000 words of the four chapters in English and German'),
            ('machinery', warp, 'Machinery', 'Chapter 15', 'What happens when a machine learns your job. The mule, the broken looms, the 800,000 weavers, and who gets the time a machine saves.', '19 steps, and the 46,000 words of the chapter in English and German'),
            ('wages', slip, 'Wages', 'Chapters 16 to 22', 'How a day that’s half unpaid gets to look like a day that’s paid. The serf, the slave and you, pay by the hour, pay by the piece, and the people in between.', '15 steps, and the 18,000 words of the seven chapters in English and German'),
            ('accumulation', spiral, 'Accumulate!', 'Chapters 23 and 24', 'What he does with the profit, and why after five years none of it’s his. Abraham and Isaac, the invisible threads, and soup for sixty-four.', '15 steps, and the 15,000 words of both chapters in English and German'),
            ('the-reserve-army', crowd, 'The reserve army', 'Chapter 25', 'Why there are always people without work. The golden chain, the big capitals and the small ones, one room in Bradford, and Ireland after the famine.', '19 steps, and the 35,000 words of the chapter in English and German'),
            ('blood-and-fire', drip, 'Blood and fire', 'Chapters 26 to 33', 'Where people with nothing to sell but their work came from. The sheep, the branding irons, the slave ships, the national debt, and a rich man alone on a beach in Australia.', '21 steps, and the 19,000 words of the eight chapters in English and German')]
    loop_ = ''.join(dot(110 + cos(k / 90 * tau - tau / 4) * (70 + j * 8), 110 + sin(k / 90 * tau - tau / 4) * (70 + j * 8), 2.1, '#D9A93F' if k < 22 else I if k < 42 else R if k < 62 else '#B9A98A') for k in range(90) for j in range(3))
    fast = ''.join(dot(62 + cos(k * 1.31 + j) * (18 + j * 9), 110 + sin(k * 1.31 + j) * (18 + j * 9), 2.2, '#D9A93F') for k in range(24) for j in range(4)) + ''.join(dot(158, 40 + k * 7, 2.2, M) for k in range(21)) + ''.join(dot(136 + j * 11, 40 + k * 10, 2.2, M if k > 4 else D) for k in range(15) for j in range(5) if j != 2)
    fits = ''.join(dot(24 + k % 8 * 10, 196 - k // 8 * 10, 2.6, M if k < 72 else '#D9A93F' if k < 90 else R) for k in range(108)) + ''.join(dot(126 + k % 8 * 10, 196 - k // 8 * 10, 2.6, M if k < 36 else '#D9A93F' if k < 45 else R) for k in range(54))
    two = [('round-and-round', loop_, 'Round and round', 'Volume two, chapters 1 to 6', 'Money turns into cotton, the cotton turns into yarn, and the yarn had better turn back into money. The three places it can stick, the man at the counter, and who keeps the books after the revolution.', '8 steps, and the @201@ words of the six chapters in English and German'),
           ('fast-and-slow', fast, 'Fast and slow', 'Volume two, chapters 7 to 17', 'Why money likes yarn better than locomotives, why nobody plants a forest for a profit, where the ten-year crash comes from, and how you’d build a railway without one.', '11 steps, and the @207@ words of the eleven chapters in English and German'),
           ('does-it-fit', fits, 'Does it fit?', 'Volume two, chapters 18 to 21', 'Everything everybody makes in a year, in six numbers. Who has to buy what from whom, why it only works by accident, and whether higher wages would fix it.', '10 steps, and the @218@ words of the four chapters in English and German')]
    li2 = ''.join(f'<a href="/capital/{s}/"><svg viewBox="0 0 220 220" aria-hidden="true">{g}</svg><div><p class="n">{c}</p><h2>{t}</h2><p>{d}</p><p class="n">{re.sub("@([0-9]+)@", lambda m: f"{round(WORDS[int(m[1])], -3):,}", n)}</p></div></a>' for s, g, t, c, d, n in two)
    li = ''.join(f'<a href="/capital/{s}/"><svg viewBox="0 0 220 220" aria-hidden="true">{g}</svg><div><p class="n">{c}</p><h2>{t}</h2><p>{d}</p><p class="n">{n}</p></div></a>' for s, g, t, c, d, n in rows)
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap"><p class="dk-kick" style="color: #F2C14E">{dm('#F2C14E')}The archive{dm('#F2C14E')}</p><h1 class="dk-h1">Capital in motion</h1>
    <p class="dk-lede">The first two volumes of Marx’s Capital, 54 chapters, in pictures you can move. The numbers come from the book, every quotation is checked against it, and the full text is underneath in English and German.</p></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>Volume one</h2></div><div class="cm">{li}</div></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>Volume two</h2></div><div class="wd-txt"><p>Hardly anybody gets this far. It’s dry in places, and it’s where Marx explains how the whole thing hangs together and why it keeps coming apart.</p></div><div class="cm">{li2}</div></section>
  <section class="dk-sec ab-wrap"><div class="wd-txt"><p>If you’ve never read it, start with the working day. If you’d rather go in order, it’s thirteen pages and every one of them has a link to the next. The prefaces and Marx’s notes are in the archive: volume one <a href="{EN_P}">in English</a> and <a href="{DE_P}">in German</a>, volume two <a href="{VOLS[2][0]}">in English</a> and <a href="{VOLS[2][1]}">in German</a>.</p></div></section>
</div>"""
    out = page('Capital in motion · TIA', 'The first two volumes of Marx’s Capital in moving pictures, 54 chapters on thirteen pages: money, profit, the working day, machinery, wages, unemployment, how it all started and why it keeps crashing, with the full text in English and German.', '/capital/', body, css=ABOUT_CSS + HUB_CSS + '.wd-txt p { font-size: 17px; line-height: 1.6; }', script=False, active='Archive')
    (ROOT / 'capital').mkdir(exist_ok=True); (ROOT / 'capital/index.html').write_text(out, encoding='utf-8')
