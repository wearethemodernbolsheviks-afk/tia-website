"""The sheet layout: every page as a drafting sheet. Title blocks, figure heads with leader lines, portraits in
construction circles with callouts, ruled schedules. Used by build_archive for the home page, the archive index
and every writer's page; the frame and the index down the left come from the Communist Palantir theme."""
import datetime, html, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
esc = html.escape
TODAY = datetime.date.today().strftime('%d.%m.%Y')


def assets():
    v = lambda p: str(int((ROOT / p).stat().st_mtime))
    return (f'<link rel="stylesheet" href="/assets/sheet.css?v={v("assets/sheet.css")}">\n'
            f'<script src="/assets/lens.js?v={v("assets/lens.js")}" defer></script>\n'
            f'<script src="/assets/sheet.js?v={v("assets/sheet.js")}" defer></script>\n')


FAKE_FIELDS = {'Plate', 'Scale', 'Sheet', 'Date', 'Rev.', 'Status', 'Drawn', 'Updated', 'Section'}


def title_block(title, plate, subject, kick, lede='', sheet='', extra=('Drawn', 'TIA'), scale='1 : 1', art='', facts=None):
    cells = facts or [('Plate', plate, True), ('Scale', scale, False), ('Sheet', sheet, False), ('Date', TODAY, False),
             ('Subject', subject, False), (extra[0], extra[1], False), ('Rev.', 'B', False), ('Status', 'Filed', True)]
    # real facts only: the drawing-office fields (plate, scale, sheet, date, revision...) are decoration, so they go
    cells = [x for x in cells if x[0] not in FAKE_FIELDS]
    if len(cells) % 2:
        cells = cells[:-1]
    c = ''.join(f'<div><span class="s-lb">{l}</span><span class="s-v{" s-r" if r else ""}">{esc(str(v))}</span></div>' for l, v, r in cells)
    if kick.startswith('Sheet '):
        kick = subject
    ld = f'<p class="s-lede">{lede}</p>' if lede else ''
    if art:
        return (f'<section class="s-tb s-tb-art"><div><div class="s-kick"><span class="s-lb">{esc(kick)}</span><i></i></div><h1>{title}</h1>{ld}</div>'
                f'<div class="s-art">{art}</div></section>')
    return f'<section class="s-tb"><div><div class="s-kick"><span class="s-lb">{esc(kick)}</span><i></i></div><h1>{title}</h1>{ld}</div>{c}</section>'


def fig_head(no, name, note='', href='', tag='h2'):
    n = f'<a class="s-note" href="{href}">{esc(note)} →</a>' if href else (f'<span class="s-note">{esc(note)}</span>' if note else '')
    num = str(no).zfill(2) if str(no).isdigit() else str(no)
    return f'<div class="s-fh"><span class="s-no">{num}</span><{tag}>{esc(name)}</{tag}><span class="s-ld"></span>{n}</div>'


def plate_svg(points, labels):
    """Construction lines over a portrait, in a 100 x 108 box: a circle with a degree scale, a square, the plumb
    line, a dimension rule, and leader lines from points on the figure out to the labels."""
    cx, cy, r = 50, 52, 44
    def pt(a, rr):
        return f'{cx + rr * math.cos(math.radians(a)):.2f}', f'{cy + rr * math.sin(math.radians(a)):.2f}'
    ticks = ''
    for a in range(0, 360, 10):
        x1, y1 = pt(a, r); x2, y2 = pt(a, r + (2.6 if a % 30 == 0 else 1.3))
        ticks += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
    leaders = ''
    for (px, py), (lx, ly) in zip(points, labels):
        mx = lx + (-6 if lx > px else 6)
        leaders += (f'<polyline class="s-draw" pathLength="1" points="{px},{py} {mx},{ly} {lx},{ly}" stroke="#F1EEEA" stroke-opacity=".7"/>'
                    f'<circle cx="{px}" cy="{py}" r=".9" fill="#FF2A2A" stroke="none"/>')
    return f"""<svg class="leaders" viewBox="0 0 100 108" preserveAspectRatio="none" fill="none" stroke-width="1" aria-hidden="true">
<g stroke="#F1EEEA" stroke-opacity=".55"><circle class="s-draw" pathLength="1" cx="{cx}" cy="{cy}" r="{r}"/>{ticks}</g>
<circle cx="{cx}" cy="{cy}" r="{r + 3.6}" stroke="#F1EEEA" stroke-opacity=".22" stroke-dasharray=".4 1.6"/>
<rect class="s-draw" pathLength="1" x="{cx - 34}" y="{cy - 34}" width="68" height="68" stroke="#F1EEEA" stroke-opacity=".22"/>
<path d="M{cx} 2V106M2 {cy}H98" stroke="#F1EEEA" stroke-opacity=".14" stroke-dasharray="1.5 1"/>
<path d="M6 104H94M6 102.5V105.5M94 102.5V105.5" stroke="#F1EEEA" stroke-opacity=".5"/>
{leaders}</svg>"""


def callouts(items):
    """items: (x %, y in the 0-108 box, label, value, side the text runs to: 'l' or 'r', red)"""
    out = ''
    for x, y, lab, val, side, red in items:
        pos = f'left: {x}%' if side == 'r' else f'right: {100 - x}%'
        out += (f'<span class="s-co{" s-r" if red else ""}" style="{pos}; top: calc({y / 108 * 100:.2f}% - 22px); text-align: {"left" if side == "r" else "right"}">'
                f'{esc(lab)}<b>{esc(val)}</b></span>')
    return out


_WORDS = {}
def words_of(path):
    if path in _WORDS:
        return _WORDS[path]
    p = ROOT / path.strip('/') / 'index.html'
    n = 0
    if p.exists():
        s = p.read_text(encoding='utf-8')
        n = sum(len(re.sub(r'<[^>]+>', ' ', m).split()) for m in re.findall(r'<p id="p\d+">(.*?)</p>', s, re.S))
    _WORDS[path] = n
    return n


def life(yr):
    """'1870 — 1924 · SIMBIRSK → GORKI' -> (1870, 1924, 'Simbirsk', 'Gorki'); None where it can't be read."""
    dates, _, places = yr.partition('·')
    ys = [int(y) for y in re.findall(r'\d{3,4}', dates)]
    if len(ys) < 2 or 'BC' in dates.upper() or ys[0] >= ys[1]:
        return None
    pl = [p.strip().title() for p in places.split('→')] if places else []
    return ys[0], ys[1], (pl[0] if pl else ''), (pl[1] if len(pl) > 1 else '')


def timeline(a, hosted, colour):
    lf = life(a['yr'])
    if not lf:
        return ''
    y0, y1, born, died = lf
    def xp(y): return (y - y0) / (y1 - y0) * 100
    step = 10 if y1 - y0 <= 90 else 20
    first = (y0 // step + 1) * step
    ticks = f'<span class="s-tk" style="left: 0"><span>{y0}</span></span>' + ''.join(
        f'<span class="s-tk" style="left: {xp(y):.2f}%"><span>{y}</span></span>' for y in range(first, y1, step) if xp(y) > 4 and xp(y) < 96)
    ticks += f'<span class="s-tk" style="left: 100%"><span>{y1}</span></span>'
    evs = [(y0, 'Born' + (f' · {born}' if born else ''), '#F1EEEA', '')]
    for w in hosted:
        m = re.match(r'\d{4}', str(w['year']))
        if m and y0 <= int(m.group(0)) <= y1:
            t = w['title'].split(':')[0]
            evs.append((int(m.group(0)), t[:22] + ('…' if len(t) > 22 else ''), colour, w['path']))
    evs.append((y1, 'Died' + (f' · {died}' if died else ''), '#F1EEEA', ''))
    evs.sort(key=lambda e: e[0])
    out = ''
    for k, (y, t, c, h) in enumerate(evs):
        right = xp(y) > 60
        hi = (14 + (len(evs) - 1 - k) * 15) if right else (14 + (k % 4) * 18)
        tag = 'a' if h else 'span'
        out += (f'<{tag} class="s-ev{" s-rt" if right else ""}"{f" href=\"{h}\"" if h else ""} style="left: {xp(y):.2f}%; --c: {c}">'
                f'<b>{y} · {esc(t)}</b><i style="height: {min(hi, 92)}px"></i></{tag}>')
    return f'<div class="s-tl"><span class="s-ax"></span>{ticks}{out}</div>'


def schedule_of_texts(hosted, prefix):
    rows = ''
    for i, w in enumerate(hosted, 1):
        wd = words_of(w['path'])
        sub = f'<small>{esc(w["subtitle"])}</small>' if w.get('subtitle') else ''
        rows += (f'<tr data-href="{w["path"]}"><td class="s-d s-n">{prefix}-{i:02d}</td><td class="s-t"><a href="{w["path"]}">{esc(w["title"])}</a>{sub}</td>'
                 f'<td class="s-d s-n">{esc(str(w["year"]))}</td><td class="s-d s-n s-hide-s">{wd:,}</td><td class="s-d s-n s-hide-s">{max(1, round(wd / 240 / 60)) if wd else "–"} h</td><td class="s-go">Read →</td></tr>')
    return (f'<table class="s-sch"><thead><tr><th>Ref.</th><th>Title</th><th>Year</th><th class="s-hide-s">Words</th><th class="s-hide-s">Time</th><th></th></tr></thead>'
            f'<tbody>{rows}</tbody></table>')


def _peak(bib_years):
    n = {}
    for y in bib_years:
        try:
            n[int(y)] = n.get(int(y), 0) + 1
        except (TypeError, ValueError):
            pass
    if not n:
        return '–'
    y = max(n, key=n.get)
    return f'{y} · {n[y]:,}'


def comet(a, lf, bib_years):
    if not lf or not bib_years:
        return ''
    n = {}
    for y in bib_years:
        try:
            y = int(y)
        except (TypeError, ValueError):
            continue
        if lf[0] - 5 <= y <= lf[1] + 80:
            n[y] = n.get(y, 0) + 1
    if not n:
        return ''
    data = ','.join(f'{y}:{c}' for y, c in sorted(n.items()))
    return ('<div style="padding: 0 32px">' + figure('comet', f'{html.unescape(a["display"])} as a comet',
            'Each point is a year of the complete works, brighter the more was written in it; the comet crosses the life from birth to death.',
            f' data-born="{lf[0]}" data-died="{lf[1]}" data-n="{data}"', '2A').replace('class="s-figx"', 'class="s-figx s-sub"', 1) + figs_assets() + '</div>')


def author_top(a, hosted, n_items, nh, links_html, mia_html, crumbs_html, colour, plate, subject, sheet_no, bib_years=()):
    lf = life(a['yr'])
    life_s = f'{lf[0]}–{lf[1]}' if lf else a['yr'].split('·')[0].strip()
    pts, lab = [(36, 34), (62, 60), (40, 92)], [(-4, 18), (104, 46), (-4, 96)]
    co = callouts([(-4, 18, 'Item', f'No. {plate}', 'l', True), (104, 46, 'Tendency', subject, 'r', False), (-4, 96, 'Life', life_s, 'l', False)])
    born = f'{lf[0]} · {lf[2]}' if lf and lf[2] else (str(lf[0]) if lf else '–')
    died = f'{lf[1]} · {lf[3]}' if lf and lf[3] else (str(lf[1]) if lf else '–')
    prefix = re.sub(r'[^A-Z]', '', a.get('short', a['slug']).upper())[:1] or 'T'
    tl = timeline(a, hosted, colour)
    tbl = schedule_of_texts(hosted, prefix) if hosted else ''
    return f"""<div style="padding: 14px 32px 0">{crumbs_html}</div>
{title_block(esc(a['display']), plate, subject, f'Sheet {plate} · Writer', facts=[('Plate', plate, True), ('Tendency', subject, False), ('Items filed', f'{n_items:,}', False), ('Full texts', str(nh), False),
             ('Life', life_s, False), ('Most written', _peak(bib_years), False), ('Bibliography', 'marxists.org', False), ('Updated', TODAY, False)])}
<section class="s-au">
  <div class="s-au-fig"><div class="s-au-plate"><img class="s-lit" src="{a['img']}" alt="{esc(a.get('alt', ''))}">{plate_svg(pts, lab)}{co}<span class="s-fl">FIG. 1 · {esc(html.unescape(a['display']).upper())} · {esc(life_s)}</span></div></div>
  <div class="s-au-side">
    <div class="s-blk"><p class="s-lede">{a['role']}</p></div>
    <div class="s-blk"><div class="s-kv"><div><span class="s-lb">Items filed</span><b>{n_items:,}</b></div><div><span class="s-lb">Full texts here</span><b class="s-r">{nh}</b></div>
      <div><span class="s-lb">Born</span><b>{esc(born)}</b></div><div><span class="s-lb">Died</span><b>{esc(died)}</b></div></div></div>
    <div class="s-blk"><div class="s-hm-act">{links_html}</div>{mia_html}</div>
  </div>
</section>
{(plate_fig('lenin-moon') + plates_assets()) if a['slug'] == 'lenin' else ''}
{f'<section class="s-fig" style="border-top: 0">{fig_head(2, "Life and works", (f"{lf[0]} – {lf[1]}" if lf else ""))}{comet(a, lf, bib_years)}{tl}</section>' if tl else ''}
{f'<section class="s-fig">{fig_head(3 if tl else 2, "Schedule of full texts", f"{len(hosted)} texts")}{tbl}</section>' if tbl else ''}"""


def home_body(authors, hosted, n_auth, tc, analysis_html, paths=(), posters=''):
    total = sum(words_of(w['path']) for w in hosted)
    words_m = f'{total / 1e6:.1f}m'
    marx = next(a for a in authors if a['slug'] == 'marx')
    pts, lab = [(38, 30), (24, 70), (64, 88), (70, 42)], [(-4, 14), (-4, 70), (104, 96), (104, 24)]
    co = callouts([(-4, 14, 'Born · Trier', '1818', 'l', False), (-4, 70, 'Manifesto', '1848', 'l', False),
                   (104, 96, 'Died · London', '1883', 'r', False), (104, 24, 'Capital, vol. I', '1867', 'r', True)])

    # the three readings come from the boards on the analysis page, so the home page always matches it
    def r3(label, href, big, unit, rows, src, th, bars):
        li = ''.join(f'<li><span>{esc(x)}</span><span>{esc(v)}</span></li>' for x, v in rows)
        bs = ''.join(f'<i style="height: {h}%"></i>' for h in bars)
        return (f'<a href="{href}"><span class="s-lb"><span>{label} ↗</span><span>{src}</span></span><span class="s-big">{big}<small>{unit}</small></span>'
                f'<span class="s-bars">{bs}</span><ol>{li}</ol><span class="s-th">{th}</span></a>')
    if 'class="ops-col"' not in analysis_html:
        analysis_html = board_html()
    cap, stk, chk = ops_rows(analysis_html)
    def bars(vals):
        vals = vals[:14]
        m = max(vals) if vals else 1
        return [max(2, round(v / m * 100)) for v in vals]
    read3 = (r3('Capital', '/spectre/capital/', cap['big'], 'S&amp;P 500 profit, last annual reports', cap['rows'][:4], 'SEC filings', 'Read with <em>Capital III</em>, on the rate of profit.', bars(cap['vals']))
             + r3('Strikes', '/spectre/strikes/', stk['big'], 'major US stoppages', stk['rows'][:4], 'BLS · ILOSTAT', 'Read with <em>Wage Labour and Capital</em>.', bars(stk['vals']))
             + r3('Chokepoints', '/spectre/chokepoints/', chk['big'], 'industry pairs', chk['rows'][:4], 'WIOD', 'Read with <em>Imperialism</em>, on monopoly.', bars(chk['vals'])))
    parts = ''.join(f'<a href="{a["url"]}" style="--c: {tc.get(a["tendency"], "#F1EEEA")}" title="{esc(a["display"])}"><span class="s-bal">{i:02d}</span>'
                    f'<img class="s-lit" src="{small_img(a["img"])}" alt="" loading="lazy" decoding="async"><i></i><span>{esc(a["short"])}</span></a>'
                    for i, a in enumerate([a for a in authors if not a.get('nm')], 1))
    return f"""<div class="sh-wrap">
{title_block('An Organization for <em>World Revolution</em>', '00', 'Marx to the communist left', 'Sheet 00 · General arrangement', sheet='1 OF 6',
             art='<canvas class="s-orbit" data-orbit role="img" aria-label="An animation: the Sun moves in a straight line through the galaxy while the Earth circles it, so the Earth traces a coil along the Sun&#8217;s path"></canvas><span class="s-artcap"><b>FIG. 0</b> The Sun and the Earth through the galaxy · one turn a year</span><span class="s-yr" data-yr aria-hidden="true"></span>')}
<section class="s-hm">
  <div class="s-hm-fig s-hero-red"><div class="s-hm-plate"><img class="s-lit s-red" src="{marx['img']}" alt="Hex-mosaic bust of Karl Marx" width="470">{plate_svg(pts, lab)}{co}
    <span class="s-fl">FIG. 1 · K. MARX · 1818–1883</span></div></div>
  <div class="s-hm-spec">
    <div class="s-blk"><p style="margin: 0; font-size: 21px; color: var(--pen)">Marx, Engels, Lenin and the communist left in full, in the order they were written. Next to them, maps and models of capitalism as it stands today, and our own writing and films on what to make of it.</p></div>
    <div class="s-blk"><div class="s-hm-act"><a class="s-bk s-r" href="/archive/marx/communist-manifesto/">Start reading <span class="s-ar">→</span></a><a class="s-bk" href="/analysis/">See capital now <span class="s-ar">→</span></a></div></div>
    <div class="s-blk"><form class="s-sh-q" action="/archive/all/" role="search"><label class="s-sr" for="q0">Search the archive</label><input id="q0" name="q" type="search" placeholder="Name, work, year or phrase"><button>SEARCH</button></form></div>
    <div class="s-blk"><div class="s-stats"><div><b>{len(hosted)}</b><span>Full texts</span></div><div><b>{words_m}</b><span>Words</span></div><div><b>{n_auth}</b><span>Writers</span></div><div><b>1776</b><span>Atlas from</span></div></div></div>
    <div class="s-blk"><div class="s-flow">
      <a href="/archive/"><span class="s-bal s-r">1</span><b>Read</b><span>The theory, whole and in order.</span></a>
      <a href="/analysis/"><span class="s-bal">2</span><b>Analyse</b><span>Capital as it stands, in numbers.</span></a>
      <a href="/dispatches/"><span class="s-bal">3</span><b>Act</b><span>Our writing and films on what to do.</span></a>
    </div></div>
  </div>
</section>
{plates_assets()}
<section class="s-fig">{fig_head(1, 'Capital now', 'All analysis', '/analysis/')}<p class="s-cap">Three readings of the present, each with the text it rests on.</p><div class="s-read3">{read3}</div></section>
<section class="s-fig">{fig_head(2, 'Reading paths', 'All texts', '/archive/all/#texts')}<p class="s-cap">{ {1:'One',2:'Two',3:'Three',4:'Four',5:'Five',6:'Six',7:'Seven',8:'Eight'}.get(sum(1 for x in paths if x[3]), 'Several')} ways in, each a short run of whole texts in the order they were written.</p><div class="s-paths">{paths_html(paths)}</div></section>
<section class="s-fig">{fig_head(3, 'The writers', 'Full parts list', '/archive/')}<div class="s-parts">{parts}</div></section>
<div class="s-railglobe" data-atlas data-hero aria-hidden="true"><div class="at-globe hm-rev"></div><span class="s-rgcap"><b>FIG. R</b> The world revolution, imagined</span></div>
{f'<section class="s-fig s-posters">{fig_head(4, "Posters")}<p class="s-cap">Free to share.</p>{posters}</section>' if posters else ''}
</div>"""


def paths_html(paths):
    """Reading paths as numbered schedules: a letter, the path's name and line, its texts in order, and a way in."""
    out = ''
    for k, (title, colour, blurb, ws) in enumerate(paths):
        if not ws:
            continue
        li = ''.join(f'<li><a href="{w["path"]}"><span class="s-pn">{i:02d}</span><span class="s-pt">{esc(w["title"])}</span><span class="s-py">{esc(str(w["year"]))[:4]}</span></a></li>'
                     for i, w in enumerate(ws, 1))
        out += (f'<article class="s-path" style="--c: {colour}"><div class="s-ph"><span class="s-bal">{"ABCDEFGH"[k]}</span><h3>{esc(title)}</h3></div>'
                f'<p>{esc(blurb)}</p><ol>{li}</ol><a class="s-bk" href="{ws[0]["path"]}">Begin <span class="s-ar">→</span></a></article>')
    return out


def board_html():
    """The same three boards as markup ops_rows can read, built straight from the data files."""
    import json
    import spectre_page as SP
    def col(c, counts, rows):
        n = ''.join(f'<div><b>{esc(v)}</b><span>{esc(k)}</span></div>' for v, k in counts)
        li = ''.join(f'<li><b>{esc(t)}<time></time></b><span>{esc(sub)}</span></li>' for t, sub in rows)
        return f'<section class="ops-col"><div class="ops-n">{n}</div><ul>{li}</ul></section>'
    out = ''
    try:
        cap = json.loads((ROOT / 'assets' / 'spectre' / 'capital.json').read_text(encoding='utf-8'))
        co = []
        for nd in cap['nodes']:
            if nd.get('t') == 'company':
                p = SP._money(dict(nd.get('facts', [])).get('Net profit'))
                if p is not None:
                    co.append((p, nd['n']))
        co.sort(reverse=True)
        tot = sum(p for p, _ in co if p > 0)
        out += col('', [(str(len(co)), 'firms'), (SP._bn(tot).replace(' billion', 'bn').replace(' trillion', 'tn'), 'profit')], [(n, f'{SP._bn(p)} net profit') for p, n in co[:6]])
    except Exception as e:
        print('  sheet board: capital skipped', e)
    try:
        st = json.loads((ROOT / 'assets' / 'strikes' / 'data.json').read_text(encoding='utf-8'))
        mj = st['majors']
        out += col('', [(str(len(mj)), 'major')], [(m['e'], f"{m.get('w', 0):,} workers") for m in mj])
    except Exception as e:
        print('  sheet board: strikes skipped', e)
    try:
        ck = json.loads((ROOT / 'assets' / 'chokepoints' / 'data.json').read_text(encoding='utf-8'))
        rows = sorted(ck['rows'], key=lambda r: -r['r'])
        def nm(r):
            cn = ck['countries'].get(r['c'], [r['c']])[0] if r['c'] != 'RoW' else 'Rest of world'
            return f"{ck['sectors'][r['s']]}, {cn}"
        out += col('', [(f'{len(rows):,}', 'pairs')], [(nm(r), f"${r['r']:.0f} bn lost downstream") for r in rows[:6]])
    except Exception as e:
        print('  sheet board: chokepoints skipped', e)
    return out


def ops_rows(an):
    """Read the three boards (capital, strikes, chokepoints) off the built analysis page."""
    out = []
    short = {'Ford Motor Co., General Motors Co., Mack Trucks, and Stellantis': 'Big Three auto and Mack', 'Hospital Corporation of America': 'HCA hospitals'}
    for col in re.findall(r'<section class="ops-col".*?</section>', an, re.S)[:3]:
        big = re.search(r'<div class="ops-n"><div><b>([^<]+)</b>', col)
        big2 = re.findall(r'<div><b>([^<]+)</b><span>([^<]+)</span></div>', col)
        rows, vals = [], []
        for name, val in re.findall(r'<li><b>(.*?)<time>.*?</time></b><span>(.*?)</span>', col, re.S):
            name = html.unescape(re.sub(r'<[^>]+>', '', name)).strip()
            name = short.get(name, name).replace(', Rest of world', ' · RoW').replace(', China', ' · CHN').replace(', United States', ' · USA').replace(' Inc.', '')
            m = re.search(r'\$?([\d,.]+)\s*(billion|bn)', val)
            if m:
                rows.append((name, f'${m.group(1)}bn')); vals.append(float(m.group(1).replace(',', '')))
                continue
            m = re.search(r'([\d,]+) workers', val)
            if m:
                rows.append((name, m.group(1))); vals.append(float(m.group(1).replace(',', '')))
        if 'workers' in col:   # strikes: biggest first
            z = sorted(zip(vals, rows), key=lambda t: -t[0]); vals = [a for a, b in z]; rows = [b for a, b in z]
        out.append({'big': (big2[1][0] if ('net profit' in col and len(big2) > 1) else big.group(1)) if big else '–', 'rows': rows, 'vals': vals})
    while len(out) < 3:
        out.append({'big': '–', 'rows': [], 'vals': []})
    return out


def archive_body(authors, hosted, tc, tname, n_texts, others=(), group_c=None):
    """The schedule of writers: the Marxists by tendency, then the other thinkers by group."""
    group_c = group_c or {}
    marx = [a for a in authors if not a.get('nm')]
    nfull = {}
    for w in hosted:
        nfull[w['author']] = nfull.get(w['author'], 0) + 1
    def row(i, slug, url, img, name, role, yrs, key, colour, label, kind):
        lf = life(yrs)
        when = f"{lf[0]}–{lf[1]}" if lf else esc(yrs.split("·")[0].strip())
        pic = f'<img class="s-lit" src="{small_img(img)}" alt="" loading="lazy" decoding="async">' if img else '<span class="s-nopic"></span>'
        pk = author_plate(slug)
        pic = f'<i class="s-plx-card s-plx-au" aria-hidden="true" data-lbg="/assets/plates/thumbs/{pk}.webp"></i>' + pic   # the plate loads as the card comes into view (study.js)
        n = nfull.get(slug, 0)
        return (f'<a class="s-card" href="{url}" data-row data-t="{key}" data-k="{kind}" data-s="{esc(html.unescape(name + " " + role + " " + yrs).lower())}" style="--c: {colour}" title="{esc(html.unescape(re.sub(r"<[^>]+>", "", role)))}">'
                f'<span class="s-bal">{i:02d}</span><span class="s-cn">{n} {"text" if n == 1 else "texts"}</span>{pic}'
                f'<b>{esc(name)}</b><span class="s-cy">{when}</span><span class="s-tag"><i></i>{esc(label)}</span></a>')
    rows = ''.join(row(i, a['slug'], a['url'], a['img'], a['display'], a['role'], a['yr'], a['tendency'], tc.get(a['tendency'], '#F1EEEA'),
                       tname.get(a['tendency'], a['tg']).title(), 'm') for i, a in enumerate(marx, 1))
    seen, uniq, order = set(), [], {}
    for p in others:
        if p.get('n'):
            order[p['slug']] = p['n']
        q = p.get('author') or p
        if q['slug'] in seen or q['slug'] in {a['slug'] for a in marx} or not q.get('grp'):
            continue
        seen.add(q['slug']); uniq.append(q)
    oth = sorted(uniq, key=lambda p: (p['grp']['code'], order.get(p['slug'], 0)))
    def yrs_of(p):
        return p.get('yr') or (p.get('years', '') + (f" · {p['place']}" if p.get('place') else ''))
    def gname(g):
        return re.sub(r'^The ', '', g['title'])
    orows = ''.join(row(i, p['slug'], p['url'], p.get('img', ''), p['display'], p['role'], yrs_of(p), 'g-' + p['grp']['slug'],
                        group_c.get(p['grp']['slug'], '#F1EEEA'), gname(p['grp']), 'o') for i, p in enumerate(oth, len(marx) + 1))
    hdr = lambda t, n, k: f'<div class="s-hdr" data-hdr="{k}"><span>{t}</span><b>{n}</b></div>'
    if orows:
        rows = hdr('The Marxists', len(marx), 'm') + rows + hdr('Other thinkers', len(oth), 'o') + orows
    tend, groups = [], []
    for a in marx:
        if a['tendency'] not in tend:
            tend.append(a['tendency'])
    for p in oth:
        if p['grp']['slug'] not in [g['slug'] for g in groups]:
            groups.append(p['grp'])
    cnt = lambda key: sum(1 for a in marx if a['tendency'] == key)
    gcnt = lambda slug: sum(1 for p in oth if p['grp']['slug'] == slug)
    tabs = (f'<button type="button" aria-pressed="true" data-tab="all" style="--c: var(--red)">All <sup>{len(marx) + len(oth)}</sup></button>'
            f'<button type="button" aria-pressed="false" data-tab="m" style="--c: #F1EEEA">Marxists <sup>{len(marx)}</sup></button>'
            + ''.join(f'<button type="button" aria-pressed="false" data-tab="{t}" style="--c: {tc.get(t, "#F1EEEA")}"><i></i>{esc(tname.get(t, t).title())} <sup>{cnt(t)}</sup></button>' for t in tend)
            + (f'<button type="button" aria-pressed="false" data-tab="o" style="--c: #F1EEEA">Other thinkers <sup>{len(oth)}</sup></button>' if oth else '')
            + ''.join(f'<button type="button" aria-pressed="false" data-tab="g-{g["slug"]}" style="--c: {group_c.get(g["slug"], "#F1EEEA")}"><i></i>{esc(gname(g))} <sup>{gcnt(g["slug"])}</sup></button>' for g in groups))
    global WRITERS   # the same people, by group, for the default look's list of names (build_signal.read)
    def entry(p, g):
        lf = life(p['yr'] if g is None else yrs_of(p)); y = f'{lf[0]}–{lf[1]}' if lf else (p.get('yr') or yrs_of(p)).split('·')[0].strip()
        return (html.unescape(p['display']), p['url'], html.unescape(re.sub(r'<[^>]+>', '', y)), nfull.get(p['slug'], 0), p.get('img') or '', f'/assets/plates/{author_plate(p["slug"])}.webp',
                html.unescape(re.sub(r'<[^>]+>', '', p['display'] + ' ' + p['role'])).lower())
    WRITERS = [(tname.get(t, t).title(), [entry(a, None) for a in marx if a['tendency'] == t]) for t in tend] + [(html.unescape(gname(g)), [entry(p, g) for p in oth if p['grp']['slug'] == g['slug']]) for g in groups]
    authors = marx + oth
    more = [('Search inside the full texts', '/archive/all/#ar-form', 'Every word of every text here'), ('Word trends', '/archive/all/#trends', 'How often a word was used, year by year'),
('Lifespans', '/archive/all/#lifespans', 'Every writer on one time scale'),
            ('Reading room', '/archive/all/#texts', 'All the full texts, by date'), ('Collections', '/archive/all/#collections', 'Works grouped by period and current'),
            ('The galaxy', '/archive/galaxy/', 'The whole archive as a map of words')]
    mrows = ''.join(f'<tr data-href="{h}"><td class="s-d s-n">S-{i:02d}</td><td class="s-t"><a href="{h}">{esc(t)}</a><small>{esc(s)}</small></td><td class="s-go">Open →</td></tr>' for i, (t, h, s) in enumerate(more, 1))
    return f"""<div class="sh-wrap s-c0">
{title_block('Archive', '01', 'Writers and works', 'Sheet 01 · Schedule of writers', lede=f'Every writer’s works listed by date, and the full text of {n_texts} of them to read, hear and download.',
             facts=[('Writers', str(len(marx) + len(oth)), True), ('Full texts', f'{n_texts:,}', False), ('Words', f'{sum(words_of(w["path"]) for w in hosted) / 1e6:.1f}m', False), ('Updated', TODAY, False),
                    ('Marxists', str(len(marx)), False), ('Other thinkers', str(len(oth)), False), ('Tendencies', str(len(tend)), False), ('Groups', str(len(groups)), False)])}
{figure('stars', 'Light from old stars', 'Every full text here is a point at the year it was written, and its light is still arriving: written in 1848, read today. Older texts sit at the left edge.', f' data-years="{",".join(str(int(re.match(r"-?[0-9]+", str(w["year"])).group(0))) for w in hosted if re.match(r"-?[0-9]+", str(w["year"])))}"')}{figs_assets()}
<section class="s-fig" style="border-top: 0">
  <div class="s-qrow"><form class="s-sh-q" role="search" action="/archive/all/"><label class="s-sr" for="q">Filter the writers, or press Enter to search every text</label><input id="q" name="q" type="search" placeholder="Filter writers, or Enter to search every text" data-q autocomplete="off"><button>SEARCH</button></form><span class="s-lb" data-count>{len(authors)} writers shown</span></div>
  <div class="s-tabs" role="group" aria-label="Tendency">{tabs}</div>
  <div class="s-cards" data-sch>{rows}</div>
</section>
<section class="s-fig">{fig_head(2, 'Other sheets', 'The full index', '/archive/all/')}
  <table class="s-sch"><thead><tr><th>Ref.</th><th>Sheet</th><th></th></tr></thead><tbody>{mrows}</tbody></table></section>
</div>
<script>(function(){{var s=location.search,h=location.hash;if(document.documentElement.getAttribute('data-theme')==='palantir'&&(/[?&](q|w)=/.test(s)||(h.length>1&&!/^#(writers|start|scientists)?$/.test(h))))location.replace('/archive/all/'+s+h)}})()</script>"""


# figures that move, one per section: a physical picture of the section's argument, under the page's heading
FIGX = {
    '/calculators/': ('hourglass', 'The working day as an hourglass',
                      'For part of the day you make the value of your wage; the sand that falls after that is unpaid, and it is where profit comes from. After Marx, Capital, Volume I, Part III. The glass follows your numbers in the calculator below.'),
    '/timeline/': ('mole', 'The old mole',
                   '\u201cWell grubbed, old mole!\u201d Marx, The Eighteenth Brumaire, 1852. Revolution works out of sight for years, then breaks the surface.'),
    '/spectre/chokepoints/figures/': ('pressure', 'A pressure wave',
                              'Shut one valve and the stoppage runs down every pipe that depends on it. That is what this map measures: how far the loss from one stopped industry spreads, and how fast.'),
    '/spectre/capital/files/': ('gravity', 'Gravity',
                          'The heavy pull in the light until a few bodies hold most of the mass: the concentration and centralisation of capital, Capital, Volume I, chapter 25. The real share for the S&P 500 is beside it.'),
}


def figs_assets():
    v = lambda p: str(int((ROOT / p).stat().st_mtime))
    return (f'<link rel="stylesheet" href="/assets/sheet.css?v={v("assets/sheet.css")}"><script src="/assets/lens.js?v={v("assets/lens.js")}" defer></script>'
            f'<script src="/assets/figs.js?v={v("assets/figs.js")}" defer></script>')


def figure(kind, title, cap, attrs='', no='0'):
    return (f'<figure class="s-figx" data-fig="{kind}"{attrs}><canvas role="img" aria-label="{esc(title)}: {esc(cap)}"></canvas>'
            f'<figcaption><b>FIG. {no}</b><span>{esc(title)}</span><small>{esc(cap)}</small></figcaption></figure>')


def capital_top10():
    """The share of S&P 500 profit taken by the ten most profitable firms: the same figure the capital page shows."""
    import json
    try:
        st = json.loads((ROOT / 'assets' / 'spectre' / 'capital-stats.json').read_text(encoding='utf-8'))
        return round(next(p for k, p in st['curve'] if k == 10))
    except Exception:
        return 0


def with_figure(path, body):
    f = FIGX.get(path)
    if not f:
        return body
    kind, title, cap = f
    attrs = f' data-top="{capital_top10()}"' if kind == 'gravity' else ''
    fig = figure(kind, title, cap, attrs) + figs_assets()
    i = body.find('dk-hero')
    j = body.find('</section>', i) if i >= 0 else -1
    if j < 0:
        return fig + body
    j += len('</section>')
    return body[:j] + fig + body[j:]


# ---------------------------------------------------------------- title blocks for every other page
def _num(n):
    return f'{n:,}'


SPECIAL_ARC = {'all', 'galaxy', 'network', 'non-marxists', 'trends', 'werke', 'works'}


def small_img(src):
    """The small copy of a hex portrait, for lists and grids (tools: assets/hexl/sm/)."""
    m = re.fullmatch(r'/assets/hexl/([\w-]+)\.webp', src or '')
    return f'/assets/hexl/sm/{m.group(1)}.webp' if m and (ROOT / 'assets' / 'hexl' / 'sm' / f'{m.group(1)}.webp').exists() else src


def _facts_for(path):
    """Real facts for a page's title block: what it covers, where the data comes from, when it was built."""
    import json
    upd = ('Updated', TODAY, False)
    try:
        if path == '/spectre/capital/files/':
            cap = json.loads((ROOT / 'assets' / 'spectre' / 'capital.json').read_text(encoding='utf-8'))
            import spectre_page as SP
            co = [p for p in (SP._money(dict(nd.get('facts', [])).get('Net profit')) for nd in cap['nodes'] if nd.get('t') == 'company') if p is not None]
            tot = sum(p for p in co if p > 0)
            return [('Firms', _num(len(co)), True), ('Net profit', SP._bn(tot).replace(' trillion', 'tn').replace(' billion', 'bn'), False),
                    ('Top ten hold', f'{capital_top10()}%', False), ('Source', 'SEC 10-K filings', False), upd, ('Sector groups', _num(sum(1 for nd in cap['nodes'] if nd.get('t') == 'sector')) or '–', False)]
        if path == '/spectre/strikes/figures/':
            st = json.loads((ROOT / 'assets' / 'strikes' / 'data.json').read_text(encoding='utf-8'))
            mj = st['majors']; yrs = sorted(m['end'][:4] for m in mj if m.get('end'))
            return [('Major strikes', _num(len(mj)), True), ('Workers', _num(sum(m.get('w', 0) for m in mj)), False),
                    ('Years', f'{yrs[0]}–{yrs[-1]}' if yrs else '–', False), ('Source', 'BLS · ILOSTAT', False), upd, ('States', _num(len({m.get("st") for m in mj if m.get("st")})), False)]
        if path == '/spectre/chokepoints/figures/':
            ck = json.loads((ROOT / 'assets' / 'chokepoints' / 'data.json').read_text(encoding='utf-8'))
            return [('Industry pairs', _num(len(ck['rows'])), True), ('Economies', _num(len(ck['countries'])), False), ('Industries', _num(len(ck['sectors'])), False),
                    ('Source', f'WIOD, {ck["year"]}', False), upd, ('Model', 'Input–output', False)]
    except Exception as e:
        print('  title block facts skipped for', path, e)
    # sections built from their own data
    try:
        if path.startswith('/futures/'):
            import build_futures as BF
            if path == '/futures/':
                return [('Projects', str(len(BF.PROJECTS)), True), ('Each has', 'Simulation · blueprint', False), ('Runs', 'In your browser', False), upd]
            p = next((q for q in BF.PROJECTS if f"/futures/{q['slug']}/" == path), None)
            if p:
                return [('Section', 'Futures', True), ('Field', p['kick'], False)] + [(k, v, False) for k, v in p['facts'][:3]] + [upd]
        if path.startswith('/models/'):
            import build_models as BM
            if path == '/models/':
                return [('Models', str(len(BM.MODELS)), True), ('Data', 'BEA · Fed · WIOD', False), ('Runs', 'In your browser', False), upd]
            m = next((q for q in BM.MODELS if f"/models/{q['slug']}/" == path), None)
            if m:
                return [('Section', 'Models', True), ('Field', m['kick'], False)] + [(k, v, False) for k, v in m['facts'][:3]] + [upd]
        if path in ('/archive/', '/archive/all/', '/archive/trends/', '/archive/network/', '/archive/non-marxists/'):
            arc = ROOT / 'archive'
            writers = sum(1 for d in arc.iterdir() if d.is_dir() and d.name not in SPECIAL_ARC and (d / 'index.html').exists())
            tool = {'/archive/trends/': ('Tool', 'Word trends'), '/archive/network/': ('Tool', 'Who shaped whom'), '/archive/non-marxists/': ('Shelf', 'Before and beside Marx')}.get(path, ('Order', 'By date'))
            return [('Section', 'Archive', True), ('Writers', _num(writers), False), (tool[0], tool[1], False), upd]
    except Exception as e:
        print('  title block facts skipped for', path, e)
    UPR = {'paris-commune-1871': ('Paris', '1871'), 'october-1917': ('Petrograd', '1917'), 'german-revolution-1918': ('Germany', '1918–19'), 'turin-1920': ('Northern Italy', '1920')}
    for k, (pl, yr) in UPR.items():
        if path == f'/uprisings/{k}/':
            return [('Section', 'Uprisings', True), ('Where', pl, False), ('When', yr, False), upd]
    run = ('Runs', 'In your browser', False)
    fixed = {
        '/uprisings/': [('Section', 'Uprisings', True), ('Uprisings', str(len(UPR)), False), ('From', '1871 to 1920', False), upd],
        '/archive/galaxy/': [('Section', 'Archive', True), ('Texts', '408', False), ('Arranged', 'By meaning', False), upd],
        '/app/': [('Section', 'The app', True), ('Opens', 'Full screen', False), ('Saved texts', 'Work offline', False), upd],
        '/arcade/': [('Section', 'Lab', True), ('Shelf', 'Games', False), run, upd],
        '/arcade/all-power/': [('Section', 'Lab', True), ('Kind', 'Game', False), run, upd],
        '/arcade/red-moon/': [('Section', 'Lab', True), ('Kind', 'Game', False), run, upd],
        '/arcade/where-would-you-stand/': [('Section', 'Lab', True), ('Kind', 'Test', False), run, upd],
        '/arcade/whose-line/': [('Section', 'Lab', True), ('Kind', 'Daily quiz', False), run, upd],
        '/capital/': [('Section', 'Archive', True), ('Book', 'Capital, volumes I and II', False), ('Chapters', 'All 54', False), upd],
        '/capital/round-and-round/': [('Section', 'Archive', True), ('Book', 'Capital, volume II', False), ('Chapters', '1 to 6', False), upd],
        '/capital/fast-and-slow/': [('Section', 'Archive', True), ('Book', 'Capital, volume II', False), ('Chapters', '7 to 17', False), upd],
        '/capital/does-it-fit/': [('Section', 'Archive', True), ('Book', 'Capital, volume II', False), ('Chapters', '18 to 21', False), upd],
        '/capital/the-commodity/': [('Section', 'Archive', True), ('Book', 'Capital, volume I', False), ('Chapter', '1', False), upd],
        '/capital/money/': [('Section', 'Archive', True), ('Book', 'Capital, volume I', False), ('Chapters', '2 and 3', False), upd],
        '/capital/many-hands/': [('Section', 'Archive', True), ('Book', 'Capital, volume I', False), ('Chapters', '11 to 14', False), upd],
        '/capital/wages/': [('Section', 'Archive', True), ('Book', 'Capital, volume I', False), ('Chapters', '16 to 22', False), upd],
        '/capital/accumulation/': [('Section', 'Archive', True), ('Book', 'Capital, volume I', False), ('Chapters', '23 and 24', False), upd],
        '/capital/the-trick/': [('Section', 'Archive', True), ('Book', 'Capital, volume I', False), ('Chapters', '4 to 9', False), upd],
        '/capital/machinery/': [('Section', 'Archive', True), ('Book', 'Capital, volume I', False), ('Chapter', '15', False), upd],
        '/capital/the-reserve-army/': [('Section', 'Archive', True), ('Book', 'Capital, volume I', False), ('Chapter', '25', False), upd],
        '/capital/blood-and-fire/': [('Section', 'Archive', True), ('Book', 'Capital, volume I', False), ('Chapters', '26 to 33', False), upd],
        '/capital/the-working-day/': [('Section', 'Archive', True), ('Book', 'Capital, volume I', False), ('Chapter', '10', False), upd],
        '/atlas/revolutions/': [('Section', 'Atlas', True), ('Map', 'Revolutions', False), ('Years', '1524 to 2008', False), upd],
        '/atlas/infrastructure/': [('Section', 'Atlas', True), ('Map', 'Straits, ports, plants, mines, headquarters', False), ('Models', '78, in 3D', False), upd],
        '/atlas/narrows/': [('Section', 'Atlas', True), ('Map', 'Straits, companies, strikes', False), ('Years', '2020 to 2026', False), upd],
        '/atlas/borders/': [('Section', 'Atlas', True), ('Map', 'Borders', False), ('Years', '1700 to 2010', False), upd],
        '/experiments/cybersyn/': [('Section', 'Lab', True), ('For', 'Co-operatives', False), ('Model', 'Planning network', False), upd],
        '/experiments/drone/': [('Section', 'Lab', True), ('Build', 'Camera drone', False), ('Carries', 'A camera only', False), upd],
        '/lab/': [('Section', 'Lab', True), ('Holds', 'Models and games', False), ('Status', 'Experimental', False), upd],
        '/librarian/': [('Section', 'Archive', True), ('Passages', '95,654', False), ('Runs', 'On your device', False), upd],
        '/make/': [('Section', 'Act', True), ('Makes', 'Posters, wallpapers', False), run, upd],
        '/offline/': [('Section', 'Act', True), ('Stored', 'On this device', False), ('Needs', 'No connection', False), upd],
        '/plates/': [('Section', 'Plates', True), ('Plates', str(len(PLATE_CAT)), False), ('Made', 'By us', False), upd],
        '/press/': [('Section', 'Act', True), ('Pamphlets', '5', False), ('Prints', 'At home', False), upd],
        '/safety/': [('Section', 'Act', True), ('Sources', 'EFF · Amnesty', False), ('Prints', 'On one sheet', False), upd],
        '/sovnet/': [('Section', 'Act', True), ('For', 'Windows, Mac, Linux', False), ('Price', 'Free', False), upd],
        '/rooms/how/': [('Section', 'Act', True), ('Encryption', 'End to end', False), ('Accounts', 'None', False), upd],
        '/safety/photos/': [('Section', 'Act', True), ('Runs', 'In your browser', False), ('Uploads', 'None', False), upd],
        '/share/': [('Section', 'Act', True), ('Needs', 'No connection', False), ('Uses', 'Screen and camera', False), upd],
        '/spectre/': [('Section', 'Analysis', True), ('Tools', '4', False), ('Data', 'SEC · BLS · WIOD', False), upd],
        '/timeline/': [('Section', 'Archive', True), ('Order', 'By year written', False), ('Beside', 'World events', False), upd],
        '/plan/engine/': [('Section', 'Analysis', True), ('Built on', 'Cybernetics', False), ('Counts', 'Hours of labour', False), upd],
        '/analysis/': [('Readings', '3', True), ('Sources', 'SEC · BLS · WIOD', False), ('Tools', 'Calculators · Lab', False), upd],
        '/calculators/': [('Calculators', '3', True), ('Data', 'Your own numbers', False), ('Stored', 'Nowhere', False), upd],
        '/dispatches/': [('Writing', 'Substack', True), ('Films', 'YouTube', False), ('Order', 'Newest first', False), upd],
        '/about/': [('Current', 'Communist left', True), ('Founded', '2025', False), ('Contact', 'See below', False), upd],
    }
    return fixed.get(path)


def hero_meta(path, body):
    """Retired: pages no longer carry a fact panel beside the title."""
    return body
    i = body.find('class="dk-hero')
    if i < 0 or 's-tbm' in body:
        return body
    facts = _facts_for(path)
    if not facts:
        m = re.search(r'class="dk-kick"[^>]*>(.*?)</p>', body[i:i + 3000], re.S)
        sect = re.sub(r'^[IVX]+ · ', '', html.unescape(re.sub(r'<[^>]+>', '', m.group(1)).strip())) if m else ''
        lede = re.search(r'class="dk-lede"[^>]*>(.*?)</p>', body[i:i + 4000], re.S)
        nums = re.findall(r'(\d[\d,]*) ([a-z]+)', html.unescape(re.sub(r'<[^>]+>', '', lede.group(1)))) if lede else []
        stop = {'and', 'to', 'of', 'in', 'the', 'a', 'an', 'or', 'on', 'at', 'by', 'for', 'from', 'with', 'years', 'year'}
        nums = [(n, w) for n, w in nums if w not in stop and not (len(n) == 4 and 1500 <= int(n.replace(',', '')) <= 2100)]
        facts = [('Section', sect or 'TIA', True)] + [(w.title(), n, False) for n, w in nums[:3]] + [('Updated', TODAY, False)]
    while len(facts) % 2:
        facts.append(('Language', 'English', False))
    cells = ''.join(f'<div><span class="s-lb">{esc(l)}</span><span class="s-v{" s-r" if r else ""}{" s-long" if len(str(v)) > 17 else ""}">{esc(str(v))}</span></div>' for l, v, r in facts)
    aside = f'<aside class="s-tbm" aria-label="About this page">{cells}</aside>'
    j = body.find('</section>', i)
    return body[:j] + aside + body[j:] if j > 0 else body


# ---------------------------------------------------------------- plates: the site's pictures, graded to ink and red
# one catalogue, so a picture keeps the same plate number wherever it appears
PLATE_CAT = [
    ('grave-diggers', 'Grave-diggers', 'What the bourgeoisie produces, above all, are its own grave-diggers. The Communist Manifesto, 1848.'),
    ('imagined-meeting', 'An imagined meeting', 'They never met. Marx died in 1883, when Lenin was twelve.'),
    ('butterfly-effect', 'Butterfly, smoke, bullet', 'Small causes, large effects.'),
    ('capitalism-ascii', 'Capital, set in type', 'A portrait of Marx built out of characters.'),
    ('dusk-train', 'Dusk line', 'Wires, rails and towers: the lines a stoppage runs along.'),
    ('red-fog', 'Red fog', 'A city at the end of the shift.'),
    ('flowers-towers', 'Towers and flowers', 'The blocks where the working day ends, and the hours that are still your own.'),
    ('flowers-wind', 'Wind', 'Flowers in front of the towers.'),
    ('window-neon', 'Window, night', 'A figure at a window over the city, a red sign in the glass.'),
    ('drone-sickle', 'Lights over the city', 'A hammer and sickle drawn in lights above the towers.'),
    ('marx-silhouette', 'Marx, in shadow', 'Only the light falls on him.'),
    ('marx-monument', 'Monument', 'A bust of Marx among housing blocks.'),
    ('sack-of-rome', 'The sack of Rome', 'After Joseph-Noël Sylvestre, The Sack of Rome by the Barbarians in 410, painted 1890. Empires end.'),
    ('sylvestre-eclipse', 'Eclipse', 'Sylvestre’s figures again, under a total eclipse.'),
    ('dam', 'The dam', 'A planned economy, imagined at the scale of a river.'),
    ('megastructure', 'The block', 'Housing, works and posters in one building, imagined.'),
    ('eye-bomb', 'In the eye', 'The bomb, seen in a pupil. What the century of capital looked like from inside it.'),
    ('lenin-moon', 'Over the curve of the Earth', 'Lenin\u2019s head as a moon, and people watching it rise.'),
    ('fallen-angel', 'Fallen', 'A dancer bowed under a wing, and a red wreath of wheat above.'),
    ('launch', 'Launch', 'A rocket climbing on its own fire.'),
    ('window-earth', 'The window', 'The Earth from orbit, with someone looking back at it.'),
    ('red-rider', 'The rider', 'A horseman with a burning head, out of an old film.'),
    ('icarus', 'Icarus', 'Too close to the sun, and still climbing.'),
    ('dore-angel', 'The angel with the sword', 'After Gustave Dor\u00e9\u2019s engravings.'),
    ('fallen-gaze', 'The look', 'After Alexandre Cabanel, The Fallen Angel, 1847 (detail).'),
    ('black-hole', 'The black hole', 'Light bent all the way round a mass too heavy to escape.'),
    ('control-room', 'The control room', 'Operators at their screens under red light.'),
    ('night-towers', 'Towers in the rain', 'A car climbing past lit towers at night.'),
    ('red-corridor', 'The corridor', 'One person in a hall built for thousands.'),
    ('pyramids', 'Dead labour', 'The pyramids at dusk: the work of generations, piled up and kept.'),
    ('night-flight', 'Night flight', 'A jet on full afterburner over a city.'),
    ('david-stars', 'David, in stars', 'After Michelangelo, David, 1504, filled with the night sky.'),
    ('self-made', 'Carving himself', 'A man cutting his own body out of the stone.'),
    ('python-wrestler', 'The python', 'After Frederic Leighton, Athlete Wrestling with a Python, 1877.'),
    ('two-heads', 'Two heads', 'Two marble faces turned up to the light.'),
    ('orbit-sphere', 'The inner planets', 'Mercury, Venus, Earth and Mars on their orbits, drawn inside a sphere two astronomical units across.'),
    ('luminet', 'The first black hole', 'After Jean-Pierre Luminet, the first computed image of a black hole, 1979, plotted by hand in dots.'),
    ('spiral-lines', 'Spirals', 'Threads of light wound into spirals.'),
    ('pioneer-plaque', 'The plaque', 'The plaque carried by Pioneer 10 and 11, 1972\u201373: who we are and where to find us.'),
    ('probe', 'The probe', 'A probe passing a planet, antennae out.'),
    ('ship-sun', 'Against the sun', 'People at a rail watching a ship cross a sun.'),
    ('oort-cloud', 'The Oort cloud', 'The shell of ice bodies around the solar system, with the planets\u2019 orbits a small disc at its centre.'),
    ('shuttle', 'Through the sound barrier', 'The Space Shuttle climbing, a collar of vapour around it.'),
    ('concorde-eclipse', 'Chasing the eclipse', 'Concorde 001 racing the shadow of the total eclipse of 30 June 1973.'),
    ('orbit-sketch', 'Orbits, sketched', 'Rings, rays and three small worlds, drawn in white line.'),
    ('red-orbits', 'Between two moons', 'Red lines folding between two half-lit bodies.'),
    ('torus-light', 'A delicate light', 'A torus of lines around one point of light.'),
]
_PC = {k: (i, t, c) for i, (k, t, c) in enumerate(PLATE_CAT, 1)}
# where the eye should rest when a tall picture is cropped into a wide frame (0 top, 1 bottom)
PLATE_FY = {'icarus': 0.45, 'dore-angel': 0.42, 'python-wrestler': 0.75, 'two-heads': 0.6, 'control-room': 0.45, 'red-corridor': 0.55, 'self-made': 0.3, 'lenin-moon': 0.36, 'sack-of-rome': 0.22, 'sylvestre-eclipse': 0.3, 'marx-monument': 0.5, 'capitalism-ascii': 0.42,
            'grave-diggers': 0.38, 'imagined-meeting': 0.45, 'fallen-angel': 0.5, 'marx-silhouette': 0.4}

# which plate opens which page (under the heading, after any moving figure)
PLATES = {
    '/analysis/': 'red-fog', '/spectre/capital/files/': 'capitalism-ascii', '/spectre/chokepoints/figures/': 'dusk-train',
    '/spectre/strikes/figures/': 'drone-sickle', '/calculators/': 'flowers-towers', '/plan/engine/': 'dam', '/atlas/': 'megastructure',
    '/timeline/': 'sack-of-rome', '/uprisings/': 'sylvestre-eclipse', '/dispatches/': 'window-neon', '/about/': 'grave-diggers',
    '/404': 'imagined-meeting', '/spectre/': 'eye-bomb',
    '/lab/': 'black-hole', '/experiments/cybersyn/': 'control-room', '/app/': 'window-earth', '/make/': 'self-made',
    '/press/': 'launch', '/share/': 'red-corridor', '/safety/': 'python-wrestler',
    '/archive/galaxy/': 'david-stars', '/atlas/borders/': 'night-flight', '/atlas/narrows/': 'night-flight', '/atlas/revolutions/': 'self-made', '/capital/the-commodity/': 'two-heads', '/capital/the-trick/': 'torus-light', '/capital/money/': 'black-hole', '/capital/many-hands/': 'pyramids', '/capital/wages/': 'megastructure', '/capital/accumulation/': 'orbit-sphere', '/capital/the-working-day/': 'spiral-lines', '/capital/': 'spiral-lines', '/capital/machinery/': 'control-room', '/capital/the-reserve-army/': 'fallen-gaze', '/capital/blood-and-fire/': 'fallen-angel', '/capital/round-and-round/': 'orbit-sphere', '/capital/fast-and-slow/': 'black-hole', '/capital/does-it-fit/': 'megastructure', '/atlas/infrastructure/': 'night-flight', '/uprisings/october-1917/': 'red-rider',
    '/uprisings/paris-commune-1871/': 'dore-angel', '/uprisings/german-revolution-1918/': 'fallen-gaze', '/uprisings/turin-1920/': 'night-towers',
    '/arcade/where-would-you-stand/': 'icarus', '/arcade/whose-line/': 'two-heads',
    '/offline/': 'torus-light', '/experiments/drone/': 'concorde-eclipse', '/archive/all/': 'orbit-sphere',
}


# pictures strong enough to stand as a block on their own; every other plate is used behind a page's text instead
STANDALONE = {'probe', 'lenin-moon', 'icarus', 'black-hole', 'dore-angel', 'sack-of-rome', 'imagined-meeting', 'red-corridor',
              'pioneer-plaque', 'eye-bomb', 'window-earth', 'fallen-angel', 'python-wrestler', 'concorde-eclipse', 'shuttle', 'launch',
              'grave-diggers', 'control-room'}
# plates that belong to a page but are drawn into its own body rather than through PLATES
OWN_BG = {'/archive/': 'marx-silhouette', '/archive/marx/': 'marx-monument'}


def plates_assets():
    v = lambda p: str(int((ROOT / p).stat().st_mtime))
    return (f'<link rel="stylesheet" href="/assets/sheet.css?v={v("assets/sheet.css")}">'
            f'<script src="/assets/plates.js?v={v("assets/plates.js")}" defer></script>')


def plate_fig(keys, cls=''):
    """One plate, or a sequence of plates that crossfade. Shown only under Communist Palantir."""
    keys = [keys] if isinstance(keys, str) else list(keys)
    rows = [(k,) + _PC[k] for k in keys if k in _PC]
    if not rows:
        return ''
    k0, n0, t0, c0 = rows[0]
    src = '|'.join(f'/assets/plates/{k}.webp' for k, *_ in rows)
    seq = (f' data-seq="{src}" data-caps="{esc("|".join(f"{t} — {c}" for _, _, t, c in rows))}" data-nos="{"|".join(f"{n:02d}" for _, n, _, _ in rows)}"'
           if len(rows) > 1 else f' data-src="{src}"')
    cap = f'{t0} — {c0}'
    seq += f' data-fy="{"|".join(str(PLATE_FY.get(k, 0.5)) for k, *_ in rows)}"'
    return (f'<figure class="s-plate{(" " + cls) if cls else ""}" data-plate{seq}>'
            f'<div class="s-pl-stage"><canvas aria-hidden="true"></canvas>'
            f'<img class="s-pl-fb" style="object-position: 50% {round(PLATE_FY.get(k0, 0.5) * 100)}%" src="/assets/plates/{k0}.webp" alt="{esc(t0)}" loading="lazy" decoding="async"></div>'
            f'<div class="s-pl-hud"><span class="s-pl-tl"><b>PLATE <span data-no>{n0:02d}</span></b></span>'
            f'<span class="s-pl-tr">TIA · INK / RED</span>'
            f'<span class="s-pl-bl" data-cap>{esc(cap)}</span><span class="s-pl-br"><b data-tc>00:00:00:00</b></span></div>'
            f'</figure>')


def with_plate(path, body):
    k = PLATES.get(path)
    if not k or 'data-plate' in body or k not in STANDALONE:     # a weaker picture goes behind the heading instead
        return body
    if False:
        return body
    pl = plate_fig(k) + plates_assets()
    i = body.find('class="s-figx"')
    if i >= 0:
        j = body.find('</figure>', i) + len('</figure>')
    else:
        i = body.find('dk-hero')
        j = body.find('</section>', i) if i >= 0 else -1
        if j < 0:
            return body
        j += len('</section>')
    return body[:j] + pl + body[j:]

HOME_STRIP = ['butterfly-effect', 'lenin-moon', 'icarus', 'flowers-wind', 'drone-sickle', 'black-hole', 'fallen-angel', 'grave-diggers', 'sylvestre-eclipse']


def plates_page():
    """The whole catalogue: one large plate through the grade, and a contact sheet of every picture under it."""
    k0, (n0, t0, c0) = PLATE_CAT[0][0], _PC[PLATE_CAT[0][0]]
    cells = ''.join(
        f'<button type="button" class="s-pc" data-show="/assets/plates/{k}.webp" data-no="{n:02d}" data-cap="{esc(t + " \u2014 " + c)}" data-fy="{PLATE_FY.get(k, 0.5)}"'
        f'{" aria-pressed=\"true\"" if k == k0 else ""}><img src="/assets/plates/thumbs/{k}.webp" alt="{esc(t)}" loading="lazy" decoding="async">'
        f'<span><b>{n:02d}</b> {esc(t)}</span></button>'
        for k, (n, t, c) in ((k, _PC[k]) for k, _, _ in PLATE_CAT))
    viewer = plate_fig(k0, 's-pl-view s-pl-always').replace('data-plate', 'data-plate data-fit="contain"', 1)
    return viewer + f'<div class="s-pcs" role="list" aria-label="Every plate">{cells}</div>' + plates_assets()


def index_grid():
    """The index of sheets on the home page: each section, what it is, and every page in it."""
    from deco import SECTIONS
    out = ''
    for i, (name, href, blurb, subs) in enumerate(SECTIONS, 1):
        li = ''.join(f'<li><a href="{h}">{n}</a></li>' for n, h in subs if not (len(subs) > 1 and h == href and n in ('Writers', 'Overview', 'The atlas', 'All of the lab', 'Writing', 'All futures')))
        ck = {'Archive': 'marx-silhouette', 'Atlas': 'megastructure', 'Analysis': 'capitalism-ascii', 'Lab': 'black-hole', 'Act': 'grave-diggers',
              'Dispatches': 'window-neon', 'About': 'imagined-meeting', 'Futures': 'window-earth'}.get(name, 'red-fog')
        out += (f'<div class="s-ixc"><i class="s-plx-card" aria-hidden="true" data-lbg="/assets/plates/thumbs/{ck}.webp"></i><a class="s-ixh" href="{href}"><span class="s-bal">{i:02d}</span><b>{name}</b><small>{esc(blurb)}</small></a>'
                f'{f"<ul>{li}</ul>" if len(subs) > 1 else ""}</div>')
    # after the last cell, filled by plates.css/js: the leftover of the last row shows a plate
    # the last cell: anything not listed is a search away
    out += ('<div class="s-ixc s-ixq"><span class="s-ixh"><span class="s-bal">?</span><b>Find</b><small>Any writer, work, year or phrase</small></span>'
            '<form action="/archive/all/" role="search"><label class="s-sr" for="ixq">Search the archive</label><input id="ixq" name="q" type="search" placeholder="Search"><button>Go</button></form></div>'
            '<div class="s-ixpl" aria-hidden="true"></div>')
    return out


# ---------------------------------------------------------------- plates through the whole site
# (on by default under Communist Palantir as html[data-plx]; ?plx=0 turns it off)
def _gr(k):
    return f'/assets/plates/graded/{k}.webp'


def _pick(path, avoid=(), n=1):
    """Plates for a page, chosen by a hash of its path so a page always gets the same ones, never repeating avoid."""
    import zlib
    keys = [k for k, _, _ in PLATE_CAT if k not in avoid]
    h = zlib.crc32(path.encode())
    return [keys[(h + i * 7) % len(keys)] for i in range(n)]


HERO_MAP = {}   # each page's heading plate, written to assets/plates/map.json for the cuts between pages (cine.js)


def with_more_plates(path, body):
    """The heading of every page sits on a plate (the page's own, if it is too quiet to stand alone), and the first
    sections of a long page each get another plate behind their text. On the home page the index's empty corner
    shows its plate in full."""
    import re
    own = PLATES.get(path) or OWN_BG.get(path)
    m = re.match(r'^/archive/([a-z0-9-]+)/$', path)
    if not own and m and m.group(1) not in ('all', 'galaxy', 'werke'):
        own = author_plate(m.group(1))
    mine = own if own and own not in STANDALONE else None
    hero = mine or _pick(path, {own} if own else set())[0]
    bgs = _pick(path + '#b', {own, hero}, 3)
    HERO_MAP[path] = hero
    n, t, _ = _PC[hero]
    lay = (f'<i class="s-plx{" s-plx-own" if mine else ""}" aria-hidden="true" style="background-image:url({_gr(hero)})" '
           f'title="Plate {n:02d}: {esc(t)}"><b>PL. {n:02d} \u00b7 {esc(t)}</b></i>')
    for tag in ('<section class="s-tb s-tb-art">', '<section class="s-tb">', '<section class="dk-hero"'):
        i = body.find(tag)
        if i >= 0:
            j = body.find('>', i) + 1
            body = body[:j] + lay + body[j:]
            break

    def layer(k):
        bn, bt, _ = _PC[k]
        return (f'<i class="s-plbg" aria-hidden="true" style="background-image:url({_gr(k)})"><b>PL. {bn:02d} \u00b7 {esc(bt)}</b></i>')

    # the containers that hold a section: the sheet's figures, or whatever directly wraps a page's h2
    spots = [m.start() for m in re.finditer(r'<section class="s-fig">', body)]
    if not spots:
        for m in re.finditer(r'<h2 class="dk-h2">', body):
            o = re.search(r'<(section|div)\b[^>]*>\s*$', body[:m.start()])
            if o:
                spots.append(o.start())
    k = 0
    for pos in sorted(set(spots), reverse=True)[::-1][:3][::-1]:      # the first three, inserted back to front
        idx = sorted(set(spots))[:3].index(pos)
        key = bgs[idx]
        end = body.find('>', pos)
        close_next = body.find('<section class="s-fig">', end)
        inside = body[end:close_next if close_next > 0 else end + 20000]
        if 'class="s-ixg"' in inside:          # the home index: its plate fills the grid's empty corner instead
            g = body.find('<div class="s-ixg"', pos)
            bn, bt, _ = _PC[key]
            body = body[:g] + f'<div class="s-ixg" style="--ixbg:url({_gr(key)})" data-ixpl="PL. {bn:02d} \u00b7 {esc(bt)}"' + body[g + len('<div class="s-ixg"'):]
            continue
        open_tag = body[pos:end]
        body = body[:pos] + open_tag.replace('<section', '<section data-plbg', 1).replace('<div', '<div data-plbg', 1) + '>' + layer(key) + body[end + 1:]
    return body

# each writer's plate: on their card in the archive and behind the heading of their page
AUTHOR_PL = {'marx': 'marx-monument', 'engels': 'grave-diggers', 'lenin': 'lenin-moon', 'trotsky': 'red-rider', 'luxemburg': 'fallen-gaze',
             'bordiga': 'orbit-sketch', 'pannekoek': 'oort-cloud', 'bukharin': 'control-room', 'lafargue': 'flowers-wind', 'hegel': 'david-stars',
             'plato': 'two-heads', 'aristotle': 'two-heads', 'kautsky': 'sack-of-rome', 'damen': 'luminet', 'icp': 'red-corridor'}
_NOT_OTHERS = {'marx-monument', 'marx-silhouette', 'lenin-moon', 'imagined-meeting', 'capitalism-ascii', 'drone-sickle', 'dam', 'megastructure'}


def author_plate(slug):
    if slug in AUTHOR_PL:
        return AUTHOR_PL[slug]
    import zlib
    keys = [k for k, _, _ in PLATE_CAT if k not in _NOT_OTHERS]
    return keys[zlib.crc32(slug.encode()) % len(keys)]
