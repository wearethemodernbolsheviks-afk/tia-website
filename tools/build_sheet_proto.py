"""Prototype of the sheet style: four pages under /proto/ built from the real archive data.
Run from the repo root: python3 tools/build_sheet_proto.py"""
import html, json, math, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_archive as b
import deco

esc = html.escape
TC = deco.TEND_C
TNAME = dict(b.CHIPS)
TODAY = '09.12.2026'

NAV = [('01', 'Archive', '/proto/archive/', 'A'), ('02', 'Atlas', '/atlas/', 'B'), ('03', 'Analysis', '/analysis/', 'C'),
       ('04', 'Dispatches', '/dispatches/', 'D'), ('05', 'About', '/about/', 'E')]


def frame():
    zt = ''.join(f'<span><i>{n}</i></span>' for n in range(1, 13))
    zl = ''.join(f'<span><i>{c}</i></span>' for c in 'ABCDEFGH')
    return (f'<div class="sh-frame" aria-hidden="true"><div class="sh-z t">{zt}</div><div class="sh-z b">{zt}</div>'
            f'<div class="sh-z l">{zl}</div><div class="sh-z r">{zl}</div><i class="sh-corner a"></i><i class="sh-corner b"></i></div>')


def rail(active):
    idx = ''.join(f'<a href="{h}"{" aria-current=page" if n == active else ""}><span class="n">{no}</span><span>{n}</span><span class="z">{z}</span></a>'
                  for no, n, h, z in NAV)
    legend = ''.join(f'<li style="--c: {TC.get(k, "#fff")}"><i></i>{esc(v.title())}</li>' for k, v in b.CHIPS if k not in ('all',) and k in TC)
    return f"""<header class="sh-rail" data-rail>
  <a class="sh-mark" href="/proto/"><img src="/assets/emblem_globe.webp" alt="" width="46" height="24"><b>Technical<br>Invariance<br>Authority</b></a>
  <button class="sh-menu" type="button" data-menu aria-expanded="false">Index</button>
  <nav class="sh-idx" aria-label="Index"><h2>INDEX OF SHEETS</h2>{idx}</nav>
  <a class="sh-find" href="/proto/archive/#q"><span>Search the archive</span><kbd>/</kbd></a>
  <div class="sh-legend"><p>LEGEND</p><ul>{legend}</ul></div>
</header>"""


def title_block(title, plate, subject, kick, lede='', scale='1 : 1', sheet='1 OF 1', extra=('Drawn', 'TIA')):
    cells = [('Plate', plate, True), ('Scale', scale, False), ('Sheet', sheet, False), ('Date', TODAY, False),
             ('Subject', subject, False), (extra[0], extra[1], False), ('Rev.', 'B', False), ('Status', 'Proto', True)]
    c = ''.join(f'<div><span class="lb">{l}</span><span class="v{" r" if r else ""}">{esc(v)}</span></div>' for l, v, r in cells)
    ld = f'<p class="lede">{lede}</p>' if lede else ''
    return f'<section class="tb"><div><div class="kick"><span class="lb">{esc(kick)}</span><i></i></div><h1>{title}</h1>{ld}</div>{c}</section>'


def fig_head(no, name, note='', href=''):
    n = f'<a class="note" href="{href}">{esc(note)} →</a>' if href else (f'<span class="note">{esc(note)}</span>' if note else '')
    return f'<div class="fh"><span class="no">FIG. {no}</span><h2>{esc(name)}</h2><span class="ld"></span>{n}</div>'


def foot():
    cols = [('Read the theory', [('Archive', '/proto/archive/'), ('Atlas', '/atlas/'), ('Reading paths', '/#start')]),
            ('See capital now', [('Analysis', '/analysis/'), ('Capital', '/spectre/capital/'), ('Chokepoints', '/spectre/chokepoints/')]),
            ('Act on it', [('Dispatches', '/dispatches/'), ('Calculators', '/calculators/'), ('Shop', '/shop/')])]
    c = ''.join(f'<div><p class="lb">{t}</p>' + ''.join(f'<a href="{h}">{n}</a>' for n, h in ls) + '</div>' for t, ls in cols)
    return (f'<footer class="sh-foot"><div><p class="lb">Technical Invariance Authority</p><p class="s">An archive of world Marxism, '
            f'numbers on capitalism today, and our own writing and films.</p></div>{c}</footer>')


def page(title, desc, active, body, extra=''):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="noindex">
<link rel="icon" href="/assets/favicon_32.png?v=3"><link rel="stylesheet" href="/assets/sheet.css?v={int(Path(ROOT / 'assets/sheet.css').stat().st_mtime)}">
</head><body>
{frame()}
{rail(active)}
<main class="sh-main">
{body}
{foot()}
</main>
{extra}<script src="/assets/sheet.js?v={int(Path(ROOT / 'assets/sheet.js').stat().st_mtime)}" defer></script>
</body></html>"""


def plate_svg(points, labels_side):
    """The construction drawing over a portrait: a circle with a degree scale, a square, the plumb line,
    and leader lines from points on the figure out to the labels. Coordinates in a 100 x 108 box."""
    cx, cy, r = 50, 52, 44
    ticks = ''.join(f'<line x1="{cx + r * math.cos(math.radians(a)):.2f}" y1="{cy + r * math.sin(math.radians(a)):.2f}" '
                    f'x2="{cx + (r + (2.6 if a % 30 == 0 else 1.3)) * math.cos(math.radians(a)):.2f}" y2="{cy + (r + (2.6 if a % 30 == 0 else 1.3)) * math.sin(math.radians(a)):.2f}"/>'
                    for a in range(0, 360, 10))
    leaders = ''
    for (px, py), (lx, ly) in zip(points, labels_side):
        mx = lx + (-6 if lx > px else 6)
        leaders += (f'<polyline class="draw" pathLength="1" points="{px},{py} {mx},{ly} {lx},{ly}" stroke="#F1EEEA" stroke-opacity=".7"/>'
                    f'<circle cx="{px}" cy="{py}" r=".9" fill="#FF2A2A" stroke="none"/>')
    return f"""<svg class="leaders" viewBox="0 0 100 108" preserveAspectRatio="none" fill="none" stroke-width="1">
<g stroke="#F1EEEA" stroke-opacity=".55"><circle class="draw" pathLength="1" cx="{cx}" cy="{cy}" r="{r}"/>{ticks}</g>
<circle cx="{cx}" cy="{cy}" r="{r + 3.6}" stroke="#F1EEEA" stroke-opacity=".22" stroke-dasharray=".4 1.6"/>
<rect class="draw" pathLength="1" x="{cx - 34}" y="{cy - 34}" width="68" height="68" stroke="#F1EEEA" stroke-opacity=".22"/>
<path d="M{cx} 2V106M2 {cy}H98" stroke="#F1EEEA" stroke-opacity=".14" stroke-dasharray="1.5 1"/>
<path d="M6 104H94M6 102.5V105.5M94 102.5V105.5" stroke="#F1EEEA" stroke-opacity=".5"/>
{leaders}</svg>"""


def callouts(items):
    """items: (x%, y%, label, value, side, red)"""
    out = ''
    for x, y, lab, val, side, red in items:
        pos = f'left: {x}%' if side == 'r' else f'right: {100 - x}%'
        al = 'left' if side == 'r' else 'right'
        out += f'<span class="co{" r" if red else ""}" style="{pos}; top: calc({y / 108 * 100:.2f}% - 22px); text-align: {al}">{esc(lab)}<b>{esc(val)}</b></span>'
    return out


SMALL = {'a', 'an', 'and', 'as', 'at', 'by', 'for', 'in', 'of', 'on', 'or', 'the', 'to', 'with', 'from', 'into'}
def tcase(t):
    t = re.sub(r'<[^>]+>', '', t).strip()
    if not t.isupper():
        return t
    ws = t.lower().split()
    out = [w if (i and w in SMALL) else (w[:1].upper() + w[1:] if not re.fullmatch(r'[ivxlc]+[.:]?', w) else w.upper()) for i, w in enumerate(ws)]
    return re.sub(r'(?<=[\'’])S\b', 's', ' '.join(out))


def words_of(path):
    p = ROOT / path.strip('/') / 'index.html'
    if not p.exists():
        return 0
    s = p.read_text(encoding='utf-8')
    return sum(len(re.sub(r'<[^>]+>', ' ', m).split()) for m in re.findall(r'<p id="p\d+">(.*?)</p>', s, re.S))


def main():
    authors, byslug, works, cols = b.load()
    hosted = [w for w in works.values() if w['kind'] == 'hosted']
    log = Path('/tmp/build.log').read_text() if Path('/tmp/build.log').exists() else ''
    m = re.search(r'(\d+) authors, (\d+) works \((\d+) full texts, ([\d,]+) words\)', log)
    n_auth, n_works, n_full, n_words = (m.groups() if m else (len(authors), len(works), len(hosted), '17,138,038'))
    words_m = f"{int(n_words.replace(',', '')) / 1e6:.1f}m"

    # ------------------------------------------------------------------ home
    marx = byslug['marx']
    pts = [(38, 30), (24, 70), (64, 88), (70, 42)]
    lab = [(-4, 14), (-4, 70), (104, 96), (104, 24)]
    co = callouts([(-4, 14, 'Born · Trier', '1818', 'l', False), (-4, 70, 'Manifesto', '1848', 'l', False),
                   (104, 96, 'Died · London', '1883', 'r', False), (104, 24, 'Capital, vol. I', '1867', 'r', True)])
    an = Path(ROOT / 'analysis/index.html').read_text(encoding='utf-8')
    def ops_rows(head, n=4):
        i = an.find(f'>{head} ')
        seg = an[i:i + 9000]
        txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '|', seg))
        return txt
    cap = [('Microsoft', '$134bn'), ('Apple', '$132bn'), ('Alphabet', '$132bn'), ('Nvidia', '$120bn')]
    stk = [('Big Three auto', '53,700'), ('State of California', '5,200'), ('Portland schools', '4,000'), ('HCA hospitals', '2,400')]
    chk = [('Mining, oil, gas · RoW', '$80bn'), ('Mining, oil, gas · CHN', '$42bn'), ('Wholesale · CHN', '$32bn'), ('Farming · CHN', '$29bn')]
    def r3(label, href, big, unit, rows, src, th, bars):
        li = ''.join(f'<li><span>{esc(a)}</span><span>{esc(v)}</span></li>' for a, v in rows)
        bs = ''.join(f'<i style="height: {h}%"></i>' for h in bars)
        return (f'<a href="{href}"><span class="lb"><span>{label} ↗</span><span>{src}</span></span><span class="big">{big}<small>{unit}</small></span>'
                f'<span class="bars">{bs}</span><ol>{li}</ol><span class="th">{th}</span></a>')
    read3 = (r3('Capital', '/spectre/capital/', '$2.4tn', 'S&amp;P 500 profit', cap, 'SEC filings', 'Read with <em>Capital III</em>, on the rate of profit.', [100, 98, 98, 90, 63, 58, 44, 40, 38, 35, 30, 28, 26, 22, 20, 18])
             + r3('Strikes', '/spectre/strikes/', '83', 'major stoppages', stk, 'BLS · ILOSTAT', 'Read with <em>Wage Labour and Capital</em>.', [100, 10, 7, 4, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1])
             + r3('Chokepoints', '/spectre/chokepoints/', '1,448', 'industry pairs', chk, 'WIOD', 'Read with <em>Imperialism</em>, on monopoly.', [100, 53, 40, 36, 36, 26, 22, 20, 18, 15, 13, 12, 10, 9]))
    tendencies = []
    for a in authors:
        if a['tendency'] not in tendencies:
            tendencies.append(a['tendency'])
    parts = ''.join(f'<a href="/proto/lenin/" style="--c: {TC.get(a["tendency"], "#fff")}" title="{esc(a["display"])}"><span class="bal">{i:02d}</span>'
                    f'<img class="lit" src="{a["img"]}" alt="" loading="lazy"><i></i><span>{esc(a["short"])}</span></a>'
                    for i, a in enumerate([a for a in authors if a.get('nm') not in (True, 'True')][:12], 1))
    home = f"""{title_block('An open archive of <em>world Marxism</em>', '00', 'Marx to the communist left', 'Sheet 00 · General arrangement',
        sheet=f'1 OF {len(NAV) + 1}')}
<section class="hm">
  <div class="hm-fig"><div class="hm-plate"><img class="lit" src="{marx['img']}" alt="Hex-mosaic bust of Karl Marx" width="470">{plate_svg(pts, lab)}{co}
    <span class="fl">FIG. 1 · K. MARX · 1818–1883</span></div></div>
  <div class="hm-spec">
    <div class="blk"><p style="margin: 0; font-size: 21px; color: var(--pen)">Marx, Engels, Lenin and the communist left in full, in the order they were written. Next to them, maps and models of capitalism as it stands today, and our own writing and films on what to make of it.</p></div>
    <div class="blk"><div class="hm-act"><a class="bk r" href="/proto/reader/">Start reading <span class="ar">→</span></a><a class="bk" href="/analysis/">See capital now <span class="ar">→</span></a></div></div>
    <div class="blk"><form class="sh-q" action="/proto/archive/" role="search"><label class="sr" for="q0">Search the archive</label><input id="q0" name="q" type="search" placeholder="Name, work, year or phrase"><button>SEARCH</button></form></div>
    <div class="blk"><div class="stats"><div><b>{n_full}</b><span>Full texts</span></div><div><b>{words_m}</b><span>Words</span></div><div><b>{n_auth}</b><span>Writers</span></div><div><b>1776</b><span>Atlas from</span></div></div></div>
    <div class="blk"><div class="flow">
      <a href="/proto/archive/"><span class="bal r">1</span><b>Read</b><span>The theory, whole and in order.</span></a>
      <a href="/analysis/"><span class="bal">2</span><b>Analyse</b><span>Capital as it stands, in numbers.</span></a>
      <a href="/dispatches/"><span class="bal">3</span><b>Act</b><span>Our writing and films on what to do.</span></a>
    </div></div>
  </div>
</section>
<section class="fig">{fig_head(2, 'Capital now', 'All analysis', '/analysis/')}<p class="cap">Three readings of the present, each with the text it rests on.</p><div class="read3">{read3}</div></section>
<section class="fig">{fig_head(3, 'The writers', 'Full parts list', '/proto/archive/')}<div class="parts">{parts}</div></section>"""
    out = ROOT / 'proto'
    (out).mkdir(exist_ok=True)
    (out / 'index.html').write_text(page('TIA · sheet prototype', 'Prototype of the sheet style.', None, home), encoding='utf-8')

    # ------------------------------------------------------------------ archive
    nfull = {a['slug']: sum(1 for w in hosted if w['author'] == a['slug']) for a in authors}
    rows = ''
    for i, a in enumerate(authors, 1):
        c = TC.get(a['tendency'], '#F1EEEA')
        rows += (f'<tr data-href="/proto/lenin/" data-t="{a["tendency"]}" data-s="{esc((a["display"] + " " + a["role"]).lower())}" style="--c: {c}">'
                 f'<td class="d n">{i:02d}</td><td class="pic"><img class="lit" src="{a["img"]}" alt="" loading="lazy"></td>'
                 f'<td class="nm"><a href="/proto/lenin/">{esc(a["display"])}</a><small>{esc(a["role"])}</small></td>'
                 f'<td class="hide-s"><span class="tag"><i></i>{esc(TNAME.get(a["tendency"], a["tg"]).title())}</span></td>'
                 f'<td class="d hide-s">{esc(a["yr"].split(" · ")[0].replace("—", "–"))}</td><td class="n">{nfull[a["slug"]]}</td><td class="go">→</td></tr>')
    counts = {t: sum(1 for a in authors if a['tendency'] == t) for t in tendencies}
    tabs = f'<button type="button" aria-pressed="true" data-tab="all" style="--c: var(--red)">All <sup>{len(authors)}</sup></button>' + ''.join(
        f'<button type="button" aria-pressed="false" data-tab="{t}" style="--c: {TC.get(t, "#F1EEEA")}"><i></i>{esc(TNAME.get(t, t).title())} <sup>{counts[t]}</sup></button>'
        for t in tendencies)
    arch = f"""{title_block('Archive', '01', 'Writers and works', 'Sheet 01 · Schedule of writers',
        lede=f'Every writer’s works listed by date, and the full text of {n_full} of them to read, hear and download.', sheet='2 OF 6')}
<section class="fig" style="border-top: 0">
  <div class="qrow"><form class="sh-q" role="search" onsubmit="return false"><label class="sr" for="q">Filter the writers</label><input id="q" type="search" placeholder="Name, work, year or phrase" data-q><button>SEARCH</button></form><span class="lb" data-count>{len(authors)} writers shown</span></div>
  <div class="tabs" role="group" aria-label="Tendency">{tabs}</div>
  <table class="sch" data-sch><thead><tr><th>Item</th><th></th><th>Writer</th><th class="hide-s">Tendency</th><th class="hide-s">Life</th><th>Texts</th><th></th></tr></thead><tbody>{rows}</tbody></table>
</section>"""
    (out / 'archive').mkdir(exist_ok=True)
    (out / 'archive' / 'index.html').write_text(page('Archive · TIA sheet prototype', 'Prototype.', 'Archive', arch), encoding='utf-8')

    # ------------------------------------------------------------------ author: Lenin
    le = byslug['lenin']
    lw = sorted([w for w in hosted if w['author'] == 'lenin'], key=lambda w: w['year'])
    au_html = (ROOT / 'archive/lenin/index.html').read_text(encoding='utf-8')
    m = re.search(r'<b>([\d,]+)</b>\s*<span>Items filed', au_html) or re.search(r'([\d,]+)\s*</[^>]+>\s*<[^>]+>\s*Items filed', au_html)
    items = m.group(1) if m else '3,350'
    wrows = ''
    for i, w in enumerate(lw, 1):
        wd = words_of(w['path'])
        wrows += (f'<tr data-href="/proto/reader/"><td class="d n">L-{i:02d}</td><td class="t"><a href="/proto/reader/">{esc(w["title"])}</a>'
                  f'{"<small>" + esc(w["subtitle"]) + "</small>" if w.get("subtitle") else ""}</td><td class="d n">{esc(w["year"])}</td>'
                  f'<td class="d n hide-s">{wd:,}</td><td class="d n hide-s">{max(1, round(wd / 240 / 60))} h</td><td class="go">Read →</td></tr>')
    y0, y1 = 1870, 1924
    def xp(y): return (y - y0) / (y1 - y0) * 100
    ticks = ''.join(f'<span class="tk" style="left: {xp(y):.2f}%"><span>{y}</span></span>' for y in range(1870, 1925, 10)) + f'<span class="tk" style="left: 100%"><span>1924</span></span>'
    evs = [(1870, 'Born · Simbirsk', '#F1EEEA', '')] + [(int(re.match(r'\d{4}', w['year']).group(0)), w['title'].split(':')[0][:22] + ('…' if len(w['title'].split(':')[0]) > 22 else ''), TC['bolsheviks'], '/proto/reader/') for w in lw] + [(1924, 'Died · Gorki', '#F1EEEA', '')]
    tl = ''
    for k, (y, t, c, h) in enumerate(evs):
        tag = 'a' if h else 'span'
        hi = 14 + (k % 4) * 18 if xp(y) < 60 else 14 + (len(evs) - 1 - k) * 15
        rt = ' rt' if xp(y) > 60 else ''
        tl += f'<{tag} class="ev{rt}"{f" href=\"{h}\"" if h else ""} style="left: {xp(y):.2f}%; --c: {c}"><b>{y} · {esc(t)}</b><i style="height: {hi}px"></i></{tag}>'
    lpts = [(36, 34), (62, 60), (40, 92)]
    llab = [(-4, 18), (104, 46), (-4, 96)]
    lco = callouts([(-4, 18, 'Item', 'No. 05', 'l', True), (104, 46, 'Tendency', 'Bolshevik', 'r', False), (-4, 96, 'Life', '1870–1924', 'l', False)])
    author = f"""{title_block('V. I. Lenin', '05', 'Bolshevik', 'Sheet 05 · Writer', sheet='3 OF 6', extra=('Filed', 'BOL-05'))}
<section class="au">
  <div class="au-fig"><div class="au-plate"><img class="lit" src="{le['img']}" alt="{esc(le['alt'])}">{plate_svg(lpts, llab)}{lco}</div></div>
  <div class="au-side">
    <div class="blk"><p class="lede">{esc(le['role'])}</p></div>
    <div class="blk"><div class="kv"><div><span class="lb">Items filed</span><b>{items}</b></div><div><span class="lb">Full texts here</span><b class="r">{len(lw)}</b></div>
      <div><span class="lb">Born</span><b>1870 · Simbirsk</b></div><div><span class="lb">Died</span><b>1924 · Gorki</b></div></div></div>
    <div class="blk"><div class="hm-act"><a class="bk r" href="/proto/reader/">Read The State and Revolution <span class="ar">→</span></a><a class="bk" href="/archive/lenin/works/">Complete works <span class="ar">→</span></a></div></div>
  </div>
</section>
<section class="fig" style="border-top: 0">{fig_head(2, 'Life and works', '1870 – 1924')}<div class="tl"><span class="ax"></span>{ticks}{tl}</div></section>
<section class="fig">{fig_head(3, 'Schedule of full texts', f'{len(lw)} texts')}
  <table class="sch"><thead><tr><th>Ref.</th><th>Title</th><th>Year</th><th class="hide-s">Words</th><th class="hide-s">Time</th><th></th></tr></thead><tbody>{wrows}</tbody></table></section>"""
    (out / 'lenin').mkdir(exist_ok=True)
    (out / 'lenin' / 'index.html').write_text(page('V. I. Lenin · TIA sheet prototype', 'Prototype.', 'Archive', author), encoding='utf-8')

    # ------------------------------------------------------------------ reader: The State and Revolution
    src = (ROOT / 'archive/lenin/the-state-and-revolution/index.html').read_text(encoding='utf-8')
    blocks = re.findall(r'<(h2|p) id="p(\d+)">(.*?)</\1>', src, re.S)
    heads = [(n, re.sub(r'<[^>]+>', '', t)) for tag, n, t in blocks if tag == 'h2']
    total_words = sum(len(re.sub(r'<[^>]+>', ' ', t).split()) for tag, n, t in blocks if tag == 'p')
    body_html, fig, pn, shown = '', 0, 0, 0
    for tag, n, t in blocks:
        if tag == 'h2':
            if shown > 46:
                break
            fig += 1
            body_html += f'<h2 id="p{n}" data-fig="§ {fig:02d}">{esc(tcase(t))}</h2>'
        else:
            pn += 1; shown += 1
            body_html += f'<p id="p{n}" data-n="¶ {pn}">{t}</p>'
    toc = ''.join(f'<li><a href="#p{n}"><span>§{i:02d}</span>{esc(tcase(h))}</a></li>' for i, (n, h) in enumerate(heads[:16], 1))
    reader = f"""{title_block('The State and <em>Revolution</em>', 'L-04', 'V. I. Lenin, 1917', 'Sheet L-04 · Text', scale='1 : 1', sheet='4 OF 6', extra=('Words', f'{total_words:,}'))}
<section class="rd">
  <aside class="rd-m"><div class="rd-toc"><p class="lb" style="color: var(--mid)">Contents</p><ol>{toc}</ol></div></aside>
  <article class="rd-t" data-text>{body_html}<p style="font-family: var(--mono); font-size: 12px; letter-spacing: .1em; color: var(--mid)">PROTOTYPE · THE FULL TEXT CONTINUES IN THE ARCHIVE</p></article>
  <aside class="rd-m r"><div class="rd-note"><p class="lb" style="color: var(--mid); margin: 0 0 12px">Specification</p><div class="kv">
    <div><span class="lb">Written</span><b>Aug–Sep 1917</b></div><div><span class="lb">Length</span><b>{total_words:,} words</b></div>
    <div><span class="lb">Reading time</span><b>{round(total_words / 240 / 60, 1)} h</b></div><div><span class="lb">Writer</span><b class="r">Lenin</b></div></div>
    <div style="margin-top: 20px; display: grid; gap: 8px"><a class="bk" href="/archive/lenin/the-state-and-revolution/">Listen <span class="ar">→</span></a><a class="bk" href="/archive/lenin/the-state-and-revolution/">Download <span class="ar">→</span></a></div></div></aside>
</section>
<div class="rd-scale" aria-hidden="true"><span class="lb">Scale of reading</span><span class="bar"><span class="fill" data-fill></span></span><span class="lb" data-pct><b>0</b>% read</span></div>"""
    (out / 'reader').mkdir(exist_ok=True)
    (out / 'reader' / 'index.html').write_text(page('The State and Revolution · TIA sheet prototype', 'Prototype.', 'Archive', reader), encoding='utf-8')
    print('proto written')


if __name__ == '__main__':
    main()
