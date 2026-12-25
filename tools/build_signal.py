"""The default look's header, menu and home page, and the pictures they cut between (assets/signal.css, assets/signal.js).

The site in five doors and an About. This list is the only place the menu is written: the bar, the row of pages under it,
the full index and the home page are all made from it."""
import html
import re
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'cut'
esc = html.escape

# id, name, first page, what it is, [(page, address, what it is)]
DOORS = [
    ('read', 'Read', '/archive/', 'Marx to the communist left, in full', [
        ('Writers', '/archive/', 'Everyone in the archive'), ('All texts', '/archive/all/', 'Sort, filter, search inside'), ('Study circles', '/circle/', 'A plan for reading together'),
        ('Ask the archive', '/librarian/', 'A question in, passages out'), ('Galaxy of texts', '/archive/galaxy/', 'Every subject as a star map'),
        ('Translators’ choices', '/archive/translation/', 'One German sentence, many Englishes'), ('Plates', '/plates/', 'The pictures on this site')]),
    ('map', 'Map', '/atlas/', 'Where it happened, year by year', [
        ('The atlas', '/atlas/', 'Struggle on one globe since 1776'), ('Uprisings', '/uprisings/', 'Four revolutions, day by day'), ('Borders', '/atlas/borders/', 'How the states were drawn')]),
    ('analyse', 'Analyse', '/analysis/', 'Capital today, in numbers', [
        ('Overview', '/analysis/', 'The latest readings'), ('Map of capital', '/spectre/capital/', 'Who made the profit'), ('Strikes', '/spectre/strikes/', 'Who stopped work'),
        ('Chokepoints', '/spectre/chokepoints/', 'What depends on what'), ('Calculators', '/calculators/', 'Your own hours and wages')]),
    ('build', 'Build', '/lab/', 'Planning, machines and futures', [
        ('All of the lab', '/lab/', 'Everything in one place'), ('The cybernetic plan', '/plan/', 'An economy run on hours'), ('Models', '/models/', 'Marx’s theory, running'),
        ('Futures', '/futures/', 'What planning could build'), ('Cybersyn', '/experiments/cybersyn/', 'A control room for co-ops'), ('Build a drone', '/experiments/drone/', 'A camera drone, part by part')]),
    ('act', 'Act', '/act/', 'Tools for organising', [
        ('All the tools', '/act/', 'Everything in one place'), ('Going to a protest', '/safety/', 'Before, during and after'), ('Digital security', '/safety/digital/', 'Phones, chats, accounts'), ('Council rooms', '/rooms/', 'Encrypted group chat'),
        ('Photo cleaner', '/safety/photos/', 'Strip a picture before posting'), ('Samizdat press', '/press/', 'Print a text as a booklet'), ('Read offline', '/app/', 'Take the archive with you')]),
    ('about', 'About', '/about/', 'Who we are', [
        ('About', '/about/', 'Who we are and what we want'), ('Writing', '/dispatches/', 'Essays on the crisis and the war'), ('Films', '/dispatches/#video', 'Our videos')]),
]
MORE = {'/spectre/': 'analyse', '/experiments/': 'build', '/models/': 'build', '/safety/': 'act', '/rooms/': 'act', '/archive/': 'read', '/share/': 'act', '/tendencies/': 'read'}


def door_of(path):
    if path == '/':
        return None
    best = ('', None)
    for k, _, _, _, subs in DOORS:
        for _, u, _ in subs:
            u = u.split('#')[0]
            if path.startswith(u) and len(u) > len(best[0]):
                best = (u, k)
    for u, k in MORE.items():
        if path.startswith(u) and len(u) > len(best[0]):
            best = (u, k)
    return best[1]


GLASS = '<svg aria-hidden="true" viewBox="0 0 24 24" width="17" height="17"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2"/></svg>'


def header(path, plate=''):
    if path == '/' or path == '/archive/' or path in HUB_PATH:
        plate = ''
    cur = door_of(path)
    bar = ''.join(f'<a href="{u}"{" aria-current=true" if k == cur else ""}>{n}</a>' for k, n, u, _, _ in DOORS)
    subs = next((s for k, _, _, _, s in DOORS if k == cur), [])
    best = max((u for _, u, _ in subs if path.startswith(u)), key=len, default='')
    row = ''.join(f'<a href="{u}"{" aria-current=page" if u == best else ""}>{esc(n)}</a>' for n, u, _ in subs)
    row = f'<nav class="sg-row" aria-label="Pages in this section">{row}</nav>' if row else ''
    cols = ''.join(f'<section><h2><a href="{u}">{n}</a></h2><p>{esc(t)}</p><ul>' + ''.join(f'<li><a href="{h}"><b>{esc(a)}</b><span>{esc(d)}</span></a></li>' for a, h, d in s) + '</ul></section>' for _, n, u, t, s in DOORS)
    return f"""<header class="sg-head" data-door="{cur or ''}" data-pic="{plate}"><div class="sg-bar">
  <a class="sg-logo" href="/"><img src="/assets/emblem_globe.webp" alt="" width="40" height="20"><span>Technical Invariance Authority</span></a>
  <nav class="sg-nav" aria-label="Main">{bar}</nav>
  <button type="button" class="sg-find" data-find aria-haspopup="dialog">{GLASS}<span>Search</span></button>
  <button type="button" class="sg-menu" aria-expanded="false" aria-controls="sg-index"><i></i><span>Menu</span></button></div>
  <div class="sg-rule" aria-hidden="true"><i></i></div>{row}</header>
<div class="sg-index" id="sg-index" role="dialog" aria-modal="true" aria-label="Every page" hidden><div class="sg-cols">{cols}</div>
  <p class="sg-util"><a href="#do-settings" data-settings>Display and language</a><a href="https://technicalinvariance.substack.com" rel="noopener">Newsletter ↗</a><a href="https://www.youtube.com/@Invariance_Tech" rel="noopener">YouTube ↗</a><a href="https://x.com/Invariance_Tech" rel="noopener">X ↗</a></p></div>"""


# ---------------------------------------------------------------- the pictures
# backgrounds: file, where the middle of the crop is (across, down), 0 to 1
BACK = {'read': ('bgp/p_mon_marx_chemnitz', 0.5, 0.36), 'map': ('bgp/p_mon_motherland_sunset', 0.5, 0.42), 'analyse': ('bgp/p_mon_towers', 0.5, 0.45),
        'build': ('plates/dam', 0.5, 0.5), 'act': ('bgp/p_mon_worker_kolkhoz', 0.5, 0.3)}
# two panels for each door: file, crop middle, words, address
PAIRS = {'read': [('plates/marx-silhouette', 0.5, 0.27, 'The Communist Manifesto', '/archive/marx/communist-manifesto/'), ('plates/imagined-meeting', 0.5, 0.42, 'All the writers', '/archive/')],
         'map': [('bgp/p_audit_no_country', 0.5, 0.5, 'The atlas', '/atlas/'), ('bgp/p_mon_motherland_bw', 0.5, 0.36, 'Uprisings, day by day', '/uprisings/')],
         'analyse': [('plates/night-towers', 0.5, 0.3, 'The map of capital', '/spectre/capital/'), ('plates/red-fog', 0.5, 0.7, 'Strikes', '/spectre/strikes/')],
         'build': [('plates/control-room', 0.5, 0.52, 'The cybernetic plan', '/plan/'), ('plates/probe', 0.5, 0.5, 'Futures', '/futures/')],
         'act': [('plates/red-rider', 0.5, 0.5, 'Going to a protest', '/safety/'), ('plates/window-neon', 0.5, 0.55, 'Council rooms', '/rooms/')]}
# the round ones, cut so that every circle sits in the same place at the same size: file, circle (x, y, radius in pixels), words, address
RINGS = [('plates/eye-bomb', 655, 577, 150, 'Wars and revolutions', '/atlas/', 'map'), ('plates/icarus', 525, 897, 448, 'Study circles', '/circle/', 'read'),
         ('plates/ship-sun', 504, 189, 164, 'Futures', '/futures/', 'build'), ('plates/oort-cloud', 450, 447, 345, 'The galaxy of texts', '/archive/galaxy/', 'read'),
         ('plates/orbit-sphere', 300, 297, 250, 'Models you can run', '/models/', 'build')]
RING = 0.34      # the circle's radius, as a share of the picture's height


def cut_pictures():
    from PIL import Image, ImageOps
    import numpy as np
    OUT.mkdir(parents=True, exist_ok=True)

    def save(im, name, sizes, q):
        for tag, w in sizes:
            p = OUT / f'{name}{tag}.webp'
            if not p.exists():
                im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).save(p, quality=q, method=6)

    def crop(f, cx, cy, ar):
        im = ImageOps.exif_transpose(Image.open(ROOT / 'assets' / f'{f}.webp')).convert('RGB')
        w, h = im.size
        cw, ch = (w, w / ar) if w / h < ar else (h * ar, h)
        x, y = min(max(cx * w - cw / 2, 0), w - cw), min(max(cy * h - ch / 2, 0), h - ch)
        return im.crop((round(x), round(y), round(x + cw), round(y + ch)))
    for k, (f, x, y) in BACK.items():
        save(crop(f, x, y, 16 / 10), f'bg-{k}', [('', 1440), ('-s', 800)], 66)
    for k, two in PAIRS.items():
        for n, (f, x, y, *_) in enumerate(two):
            save(crop(f, x, y, 16 / 9), f'{k}-{n}', [('', 900), ('-s', 520)], 74)
    for n, (f, x, y, r, *_) in enumerate(RINGS):
        im = np.asarray(Image.open(ROOT / 'assets' / f'{f}.webp').convert('RGB'))
        H = r / RING; W = H * 16 / 9; q = int(max(2, W / 2 - x, W / 2 - (im.shape[1] - x), H / 2 - y, H / 2 - (im.shape[0] - y))) + 2
        rim = np.concatenate([im[:, :6].reshape(-1, 3), im[:, -6:].reshape(-1, 3)]); base = np.median(rim, 0); rng = np.random.default_rng(7)
        big = np.clip(base + rng.normal(0, max(1.5, min(9, rim.std(0).mean() / 3)), (im.shape[0] + 2 * q, im.shape[1] + 2 * q, 1)), 0, 255)   # past its own edges a picture goes on as plain ground
        m = np.minimum(np.minimum(np.arange(im.shape[1]), np.arange(im.shape[1])[::-1]) / (im.shape[1] * 0.05), 1)[None, :, None] if q > 40 else 1
        big[q:q + im.shape[0], q:q + im.shape[1]] = im * m + base * (1 - m); big = big.astype('uint8')
        x0, y0 = round(x + q - W / 2), round(y + q - H / 2)
        save(Image.fromarray(big[y0:y0 + round(H), x0:x0 + round(W)]), f'ring-{n}', [('', 1000), ('-s', 560)], 74)


def home(f):
    """f: counts and readings. The stage, then three ways in, then the newest writing, then every page."""
    data = {'doors': [{'id': k, 'pair': [[w, u] for *_, w, u in PAIRS[k]]} for k in ('read', 'map', 'analyse', 'build', 'act')], 'rings': [[w, u, k] for *_, w, u, k in RINGS]}
    line = {'read': f'{f["texts"]} complete texts', 'map': f'{f["events"]} uprisings and turning points', 'analyse': 'Profits, strikes, weak points', 'build': '71 industries, planned in hours', 'act': 'Guides, tools, encrypted rooms'}
    doors = ''.join(f'<li data-k="{k}"><a href="{u}"><b>{n}</b><span>{esc(line[k])}</span></a></li>' for k, n, u, _, _ in DOORS if k in line)
    ways = [('ring-1', 'New to Marx?', 'Start with the Manifesto. It takes about an hour, and you can listen to it instead.', 'Read the Manifesto', '/archive/marx/communist-manifesto/', 'Read it with a group', '/circle/'),
            ('analyse-0', 'Want the numbers?', 'Profits, strikes and supply chains, worked out from company filings and official statistics.', 'See capital now', '/analysis/', 'Run the plan', '/plan/'),
            ('act-1', 'Already organising?', 'A protest sheet, a security guide, a photo cleaner and chat rooms that nobody owns.', 'Open the tools', '/act/', 'Open a room', '/rooms/')]
    cards = ''.join(f'<article><a class="p" href="{u}" tabindex="-1" aria-hidden="true"><img src="/assets/cut/{i}-s.webp" alt="" width="520" height="292" loading="lazy"></a><h2>{t}</h2><p>{d}</p><p class="g"><a class="sg-b" href="{u}">{a}</a><a href="{u2}">{b}</a></p></article>'
                    for i, t, d, a, u, b, u2 in ways)
    index = ''.join(f'<section><h3><a href="{u}">{n}</a></h3><ul>' + ''.join(f'<li><a href="{h}">{esc(a)}</a></li>' for a, h, _ in s) + '</ul></section>' for _, n, u, _, s in DOORS)
    return f"""<div class="sg-home" data-reel='{esc(json.dumps(data, ensure_ascii=False), quote=True).replace("&quot;", "&#34;")}'>
<section class="sg-stage" aria-label="Start"><canvas class="sg-gl" aria-hidden="true"></canvas><div class="sg-shade"></div><div class="sg-panels"></div>
  <div class="sg-title"><h1>An organization for world revolution</h1><p>Read the theory. Look at capital as it is. Organise.</p></div>
  <button type="button" class="sg-pause" aria-pressed="false"><i></i><span>Pause</span></button>
  <ol class="sg-doors">{doors}</ol></section>
<section class="sg-ways" aria-label="Three ways in">{cards}</section>
<section class="sg-all" aria-label="Every page"><h2>Everything here</h2><div class="sg-ix">{index}</div></section>
</div>"""



# ---------------------------------------------------------------- the pages the doors open on
# a list of names down the left, and one screen on the right that cuts to whatever is under the hand
HUBS = {
    'analyse': ('Capital, now', 'Who owns what, who has stopped work, and where production is weak. All of it from company filings and official statistics.', [
        ('The map of capital', '/spectre/capital/', 'The 500 biggest US companies and what they earned. Ten of them took more than a third of the profit.', '500 companies', 'capital'),
        ('Strikes', '/spectre/strikes/', 'Strikes in 127 countries since 1969, on a map you can play year by year.', '127 countries', 'strikes'),
        ('Chokepoints', '/spectre/chokepoints/', 'If one industry in one country stopped for a week, what would be lost down the line?', '44 economies', 'chokepoints'),
        ('Calculators', '/calculators/', 'How much of your day goes unpaid, what a price is made of, how long a strike can hold out.', 'Your own numbers', 'calculators')]),
    'build': ('Build', 'What production for use would take, tried on real numbers. Run it, break it, or build it yourself.', [
        ('The cybernetic plan', '/plan/', 'An economy planned in hours of labour, paid in vouchers, steered by feedback.', '71 industries', 'plan'),
        ('Models', '/models/', 'Marx’s schemes of value and reproduction, with the numbers in your hands.', 'Theory, running', 'models'),
        ('Futures', '/futures/', 'Mars, Europa, fusion, a rail line round the world: what a planned humanity could attempt.', 'Worked out in full', 'futures'),
        ('Cybersyn', '/experiments/cybersyn/', 'Chile’s control room of 1973, rebuilt for co-ops and union branches.', 'Free to use', 'cybersyn'),
        ('Build a drone', '/experiments/drone/', 'A camera drone you can print and solder, part by part.', 'Plans and parts', 'drone')]),
    'act': ('Act', 'Things a group needs. They’re free to use, copy and hand on.', [
        ('Going to a protest', '/safety/', 'What to bring, what to leave at home, and what to do if somebody is arrested.', 'One sheet', 'safety'),
        ('Digital security', '/safety/digital/', 'Phones, chats and accounts, for people who organise.', 'Guide', 'security'),
        ('Council rooms', '/rooms/', 'Encrypted group chat that nobody owns. The members vote on everything.', 'In your browser', 'rooms'),
        ('Photo cleaner', '/safety/photos/', 'Take the place, time and phone out of a picture before you post it.', 'In your browser', 'photos'),
        ('Samizdat press', '/press/', 'Turn any text in the archive into a booklet you can print and fold.', 'Print at home', 'press'),
        ('Study circles', '/circle/', 'A reading plan for a group, week by week, with questions.', 'For two or more', 'circle'),
        ('Read offline', '/app/', 'Put the archive on a phone that has no signal.', 'Free app', 'app')]),
}
HUB_PATH = {'/analysis/': 'analyse', '/lab/': 'build', '/act/': 'act'}


def split(k, head, items, cls=''):
    """items: html of the list. The screen beside it is filled in by signal.js from each entry's data."""
    return f"""<div class="sg-hub {cls}" data-door="{k}"><div class="sg-list">{head}{items}</div>
<div class="sg-view" aria-hidden="true"><canvas></canvas><div class="sg-shade"></div><div class="sg-screen"></div></div></div>"""


def hub(k):
    t, lede, items = HUBS[k]
    li = ''.join(f'<li><a href="{u}" data-p="/assets/cut/pg-{im}.webp"><img src="/assets/cut/pg-{im}-s.webp" alt="" width="560" height="350" loading="lazy"><b>{esc(n)}</b><em>{esc(fact)}</em><span>{esc(d)}</span></a></li>' for n, u, d, fact, im in items)
    return split(k, f'<h1>{t}</h1><p class="sg-lede">{esc(lede)}</p>', f'<ol class="sg-big">{li}</ol>')


def read(groups, facts):
    """The writers, by name. groups: [(name, [(name, address, years, texts, portrait, plate, words to search)])]"""
    out = []
    for g, ws in groups:
        out.append(f'<section data-g><h2>{esc(g)}</h2><ul>' + ''.join(
            f'<li data-s="{esc(s)}"><a href="{u}" data-p="{im}" data-bg="{pl}" data-l="{esc(y)}"><b>{esc(n)}</b><em>{t or "–"}</em></a></li>' for n, u, y, t, im, pl, s in ws) + '</ul></section>')
    head = (f'<h1>Read</h1><p class="sg-lede">{facts["texts"]} complete texts by {facts["writers"]} writers, {facts["words"]} words. Read them, listen to them or download them.</p>'
            '<form class="sg-q" role="search" action="/archive/all/"><label class="sr" for="sgq">Find a writer, or press Enter to search inside every text</label><input id="sgq" name="q" type="search" placeholder="A writer, or any phrase" autocomplete="off"><button>Search the texts</button></form>'
            '<p class="sg-quick"><a href="/archive/marx/communist-manifesto/">Start with the Manifesto</a><a href="/archive/marx/capital-volume-one/">Capital, volume I</a><a href="/archive/all/">Every text by date</a></p>')
    return split('read', head, f'<div class="sg-names">{"".join(out)}</div><p class="sg-none" hidden>No writer by that name. Press Enter to search inside the texts.</p>', 'sg-writers')



def author(name, role, when, plate, face, here, away, links, prev, nxt, note=''):
    """One writer: what can be read here, large, and everything else in a smaller list. The screen shows the face, then the covers."""
    vol = sorted(((int(m.group(1)), y, u) for t, y, u, im, s in here if (m := re.match(r'Collected Works, Volume (\d+)$', t))))
    here = [x for x in here if not re.match(r'Collected Works, Volume \d+$', x[0])]
    vols = ('<h2 class="sg-sub">Collected Works, by volume</h2><p class="sg-vols">' + ''.join(f'<a href="{u}" title="{esc(y)}" aria-label="Volume {n}, {esc(y)}">{n}</a>' for n, y, u in vol) + '</p>') if vol else ''
    when = when.replace(' — ', '–')
    if ' · ' in when and when.split(' · ', 1)[1].isupper():
        a, b = when.split(' · ', 1); when = f'{a} · {b.title()}'
    big = ''.join(f'<li><a href="{u}" data-p="{im}"><b>{esc(t)}</b><em>{esc(y)}</em>' + (f'<span>{esc(s)}</span>' if s else '') + '</a></li>' for t, y, u, im, s in here)
    small = ''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener"><b>{esc(t)}</b><em>{esc(y)}</em></a></li>' for t, y, u in away)
    more = ''.join(f'<a href="{esc(u)}"{" download" if u.startswith("/assets") else ""}>{esc(t)}</a>' for t, u in links)
    head = (f'<p class="sg-crumb"><a href="/archive/">Read</a></p><h1>{esc(name)}</h1><p class="sg-lede">{role}</p><p class="sg-when">{esc(when)}</p><p class="sg-quick">{more}</p>{note}')
    items = (f'<h2 class="sg-sub">Read here</h2><ol class="sg-big">{big}</ol>' if big else '<p class="sg-none">We don’t have a full text by this writer yet. These links go to other sites.</p>') + (f'<h2 class="sg-sub">Elsewhere</h2><ol class="sg-small">{small}</ol>' if small else '')
    items = items.replace('<h2 class="sg-sub">Elsewhere', vols + '<h2 class="sg-sub">Elsewhere', 1) if small else items + vols
    items += f'<p class="sg-pn"><a href="{prev[1]}">← {esc(prev[0])}</a><a href="{nxt[1]}">{esc(nxt[0])} →</a></p>'
    return split('read', head, items, 'sg-one').replace('<div class="sg-hub sg-one"', f'<div class="sg-hub sg-one" data-bg="{plate}" data-face="{face}"', 1)


if __name__ == '__main__':
    cut_pictures()
    fs = sorted(OUT.glob('*.webp')); print(len(fs), 'pictures', sum(f.stat().st_size for f in fs) // 1024, 'KB')
