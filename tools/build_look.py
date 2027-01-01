"""The Invariance look. This file writes its bar, its board of every page,
the home page, the section pages and the writers' pages. The styles are in tools/look, the moving pictures in assets/one.js.

DOORS is the only place the menu is written: everything that lists pages is made from it."""
import hashlib
import html
import re
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
esc = html.escape

# id, name, first page, what it is, [(page, address, what it is)]
DOORS = [
    ('talk', 'Apps', '/apps/', 'Things you can use today', [
        ('TIA', '/app/', 'This whole site as an app on your phone, and it works with no signal'), ('Pluribus', '/librarian/', 'Ask it anything. It answers from the texts, and you can argue with it'),
        ('Mass', '/mass/', 'A public board. Votes push a post up or down, and nothing else does'), ('Council rooms', '/rooms/', 'Private and encrypted group chat, with a secret ballot. The members vote on everything'),
        ('Sovnet', '/sovnet/', 'Our browser, and a computer on a USB stick that forgets everything'), ('Samizdat', '/samizdat/', 'Print a text, clean a photo, pass a book on')]),
    ('read', 'Read', '/archive/', 'Marx to the communist left, in full', [
        ('All texts', '/archive/all/', 'Sort, filter, search inside'),
        ('Pluribus', '/librarian/', 'Ask the archive, and check what it quotes'), ('Galaxy of texts', '/archive/galaxy/', 'Every subject as a star map'),
        ('Translators’ choices', '/archive/translation/', 'One German sentence, many Englishes')]),
    ('map', 'Map', '/atlas/', 'Where it happened, year by year', [
        ('The atlas', '/atlas/', 'Struggle on one globe since 1776'), ('Petrograd', '/petrograd/', 'Walk through one night in 1917, on the real streets'), ('Never Built', '/never-built/', 'Fly through the city Soviet architects drew in the 1920s'), ('Revolutions', '/atlas/revolutions/', 'Forty-eight of them on the map, eight of them day by day'), ('Night shift', '/night-shift/', 'Missiles on the screen, and you have eight minutes'), ('Who’s watching', '/watching/', 'The satellites that can photograph your street'), ('Borders', '/atlas/borders/', 'How the states were drawn')]),
    ('analyse', 'Capital', '/analysis/', 'The book, the theory and the world as it is', [
        ('Capital in motion', '/capital/', 'Volumes one and two in pictures you can move'), ('Models', '/models/', 'The theory, running on real numbers, or on yours'),
        ('Map of capital', '/spectre/capital/', 'Who made the profit'), ('What it runs on', '/atlas/infrastructure/', 'Ports, straits, oil and the industries everything waits for'), ('Strikes', '/spectre/strikes/', 'Who stopped work')]),
    ('build', 'Build', '/lab/', 'Planning, machines and futures', [
        ('The plan', '/plan/', 'An economy run on hours: for a country, the whole world, or your own co-op'),
        ('Futures', '/futures/', 'What planning could build'), ('Lights out', '/lights-out/', 'The stars are going out, one at a time'), ('Swarm', '/swarm/', 'Ring the sun with mirrors, if the council lets you'), ('Build a drone', '/experiments/drone/', 'A camera drone, part by part')]),
    ('act', 'Act', '/act/', 'How to do it and stay safe', [
        ('Going to a protest', '/safety/', 'Before, during and after'), ('Digital security', '/safety/digital/', 'Phones, chats, accounts'), ('Study circles', '/circle/', 'A plan for reading together')]),
    ('about', 'About', '/about/', 'Who we are', [
        ('About', '/about/', 'Who we are and what we want'), ('Writing', '/dispatches/', 'Essays on the crisis and the war'), ('Films', '/dispatches/#video', 'Our videos'), ('Plates', '/plates/', 'The pictures on this site')]),
]
MORE = {'/calculators/': 'analyse', '/sovnet/os/': 'talk', '/plan/world/': 'build', '/carry/': 'talk', '/press/': 'talk', '/samizdat/': 'talk', '/app/': 'talk', '/lights-out/': 'build', '/night-shift/': 'map', '/watching/': 'map', '/swarm/': 'build', '/spectre/': 'analyse', '/experiments/': 'build', '/models/': 'analyse', '/safety/': 'act', '/safety/photos/': 'talk', '/rooms/': 'talk', '/apps/': 'talk', '/mass/': 'talk', '/ballot/': 'talk', '/circle/': 'act', '/sovnet/': 'talk', '/archive/': 'read', '/share/': 'talk', '/tendencies/': 'read', '/uprisings/': 'map', '/atlas/narrows/': 'analyse', '/capital/': 'analyse'}

# Pages that are about one thing. The menu has the first; the rest hang from a line under it. (what they share, its line in the menu, [(name, address)])
FAMILIES = [
    ('What it runs on', '/atlas/infrastructure/', [('Places', '/atlas/infrastructure/'), ('Straits and oil', '/atlas/narrows/'), ('Industries', '/spectre/chokepoints/')]),
    ('Revolutions', '/atlas/revolutions/', [('All forty-eight', '/atlas/revolutions/'), ('Eight of them, day by day', '/uprisings/')]),
    ('The plan', '/plan/', [('Run it', '/plan/'), ('The whole world', '/plan/world/'), ('The science behind it', '/plan/theory/'), ('Cybersyn, for your own group', '/experiments/cybersyn/')]),
    ('Lenin', '/archive/', [('His page', '/archive/lenin/'), ('Day by day', '/archive/lenin/day-by-day/')]),
    ('Council rooms', '/rooms/', [('Open a room', '/rooms/'), ('How the rooms work', '/rooms/how/'), ('Secret ballot', '/ballot/')]),
    ('The working day', '', [('In the book', '/capital/the-working-day/'), ('As a model', '/models/working-day/'), ('With your own hours', '/calculators/#unpaid')]),
    ('Departments I and II', '', [('In the book', '/capital/does-it-fit/'), ('As a model', '/models/reproduction/')]),
    ('Models', '/models/', [('Models', '/models/'), ('Calculators', '/calculators/')]),
    ('Sovnet', '/sovnet/', [('The browser', '/sovnet/'), ('The USB computer', '/sovnet/os/')]),
    ('Samizdat', '/samizdat/', [('Print a booklet', '/press/'), ('Clean a photo', '/safety/photos/'), ('Pass a text on', '/share/'), ('Carry the archive', '/carry/')]),
]


def family(path):
    """the family a page belongs to: (what they share, its line in the menu, its pages, the address of this one)"""
    for t, top, pages in FAMILIES:
        for _, u in pages:
            if path == u or (path.startswith(u) and u == '/uprisings/'):
                return t, top, pages, u
    return None


def door_of(path):
    if path == '/':
        return None
    best = ('', None)
    for k, _, top, _, subs in DOORS:
        for u in [top] + [x[1] for x in subs]:
            u = u.split('#')[0]
            if path.startswith(u) and len(u) > len(best[0]):
                best = (u, k)
    for u, k in MORE.items():
        if path.startswith(u) and len(u) > len(best[0]):
            best = (u, k)
    return best[1]


def look_of(path):
    """the section whose colours a page wears. Capital in motion and Pluribus are in other sections and keep the paper of the books"""
    return 'read' if path.startswith(('/capital/', '/librarian/')) else door_of(path)


# the picture behind each section: a plate
FRONT = {'talk': 'orbit-sphere', 'read': 'marx-silhouette', 'map': 'lenin-moon', 'analyse': 'night-towers', 'build': 'megastructure', 'act': 'self-made', 'about': 'dusk-train'}


def board():
    """every page on the site, by section"""
    return ''.join(f'<section><h2><a href="{u}">{n}</a></h2><ul>' + ''.join(f'<li><a href="{h}">{esc(a)}</a></li>' for a, h, _ in s) + '</ul></section>' for k, n, u, _, s in DOORS)


def header(path, plate=''):
    cur = door_of(path)
    own = max(((u, im) for _, _, its in HUBS.values() for _, u, _, _, im in its if path.startswith(u)), key=lambda x: len(x[0]), default=('', ''))[1]   # the picture its line on the section page has
    plate = own or plate or FRONT.get(cur, 'red-corridor')
    subs = next((s for k, _, _, _, s in DOORS if k == cur), [])
    fam = family(path)
    best = fam[1] if fam and fam[1] else max((u for _, u, _ in subs if path.startswith(u)), key=len, default='')
    nav = ''.join(f'<a href="{u}"{" aria-current=true" if k == cur else ""}>{n}</a>' for k, n, u, _, _ in DOORS)
    row = ''.join(f'<a href="{u}"{" aria-current=page" if u == best else ""}>{esc(n)}</a>' for n, u, _ in subs)
    row = f'<nav class="nt-row" aria-label="Pages in this section">{row}</nav>' if row else ''
    if fam:
        row += f'<nav class="nt-row nt-fam" aria-label="{esc(fam[0])}"><span>{esc(fam[0])}</span>' + ''.join(f'<a href="{u}"{" aria-current=page" if u == fam[3] else ""}>{esc(n)}</a>' for n, u in fam[2]) + '</nav>'
    return f"""<header class="nt nt-shell" data-pic="{plate}"><div class="nt-bar"><a class="nt-logo" href="/">Technical Invariance Authority</a><nav class="nt-nav" aria-label="Main">{nav}</nav>
<button type="button" class="nt-snd" data-snd aria-pressed="false" aria-label="Music" hidden><i aria-hidden="true"><b></b><b></b><b></b><b></b></i><span>Music</span></button><button type="button" data-find aria-haspopup="dialog">Search</button><button type="button" class="nt-menu" aria-expanded="false" aria-controls="nt-board">All pages</button></div>{row}</header>
<div class="nt nt-board" id="nt-board" role="dialog" aria-modal="true" aria-label="Every page" hidden><button type="button" class="nt-close">Close</button><div class="nt-cols">{board()}</div>
<p class="nt-util"><a href="#do-settings" data-settings>Display and language</a><a href="https://technicalinvariance.substack.com" rel="noopener">Newsletter ↗</a><a href="https://www.youtube.com/@Invariance_Tech" rel="noopener">YouTube ↗</a><a href="https://x.com/Invariance_Tech" rel="noopener">X ↗</a></p></div>"""


def picture(name, first=True):
    """the picture that fills the screen: a plain one straight away, then the moving one drawn over it (assets/one.js)"""
    return f'<div class="nt-pic" aria-hidden="true"><img src="/assets/plates/{name}.webp" alt=""{" fetchpriority=high" if first else ""}><canvas></canvas><i></i></div>'


def word(t):
    """a heading that knows how wide its longest word is in the headline font, so that it can be set as wide as the page. The unit is one Invariance Text letter, .556 em"""
    return f'style="--n:{max(sum(ORBIT.get(c, 600) for c in w) for w in t.split()) / 556:.2f}"'


ORBIT = json.loads((ROOT / 'tools/fonts/orbit/widths.json').read_text(encoding='utf-8'))

def own_words(face):
    """the name of the file with a writer's own words, if there is one (one_data), from the address of their portrait"""
    m = re.search(r'/hexl/([\w-]+)\.webp', face or '')
    return m.group(1) if m and (ROOT / 'assets' / 'one' / 'words' / f'{m.group(1)}.txt').exists() else ''


# what each picture on the home page is made of, in the Invariance look
MADE = {'open': 'Scroll, and the photograph comes apart into points', 'talk': 'An old chart of the sky. Everybody goes round everybody', 'read': 'Karl Marx, typed in the words of the Manifesto', 'map': 'Every red needle is an event in the atlas', 'analyse': 'A year of profit at the 500 biggest US companies. Every point is the same amount of money. The ten in white took more than a third',
        'build': 'The same points, as strokes of an engraving', 'act': 'The same points, now a man with a hammer', 'about': 'Hammer, sickle and sword, out of the same points'}


def one_data(root=ROOT):
    """What the points of the Invariance look are arranged into (assets/one.js): the profits of the 500 companies, the places in the atlas,
    and for every writer a page of their own words, to print their face with."""
    import unicodedata
    out = root / 'assets' / 'one'; (out / 'words').mkdir(parents=True, exist_ok=True)
    cap = json.loads((root / 'assets' / 'spectre' / 'capital.json').read_text(encoding='utf-8'))
    rows = []
    for n in cap['nodes']:
        if n['t'] == 'company':
            v = dict(n.get('facts') or []).get('Net profit') or dict(n.get('facts') or []).get('Net loss') or ''
            m = re.search(r'(-|−|loss of )?\$([\d.,]+) (billion|million|trillion)', v)
            x = float(m.group(2).replace(',', '')) * {'million': .001, 'billion': 1, 'trillion': 1000}[m.group(3)] * (-1 if m.group(1) else 1) if m else 0
            rows.append([n.get('g', '').split(' · ')[0], round(x, 3)])
    order = {g: -sum(x for h, x in rows if h == g) for g in {g for g, _ in rows}}
    rows.sort(key=lambda r: (order[r[0]], r[0], -r[1]))
    # each company that made a profit is a disc, as big as the profit, packed round the biggest (the ten biggest come first)
    import math
    rs = [math.sqrt(x) for x in sorted((x for _, x in rows if x > 0), reverse=True)]; put = []
    for r in rs:
        if not put:
            put.append((0.0, 0.0, r)); continue
        best, g = None, max(.06, r * .05) + .05
        for a in range(0, 720):          # slide in from every side until it touches, and keep the place nearest the middle
            ux, uy = math.cos(a * math.pi / 360), math.sin(a * math.pi / 360); d = 0.0
            for x, y, q in put:
                s = q + r + g; along = x * ux + y * uy; off = x * x + y * y - along * along
                if off < s * s:
                    d = max(d, along + math.sqrt(s * s - off))
            if best is None or d < best[0]:
                best = (d, ux * d, uy * d)
        put.append((best[1], best[2], r))
    R = max(math.hypot(x, y) + r for x, y, r in put) * 2
    (out / 'profits.json').write_text(json.dumps([[round(x / R, 4), round(y / R, 4), round(r / R, 5)] for x, y, r in put]))
    atl = json.loads((root / 'archive' / 'atlas.json').read_text(encoding='utf-8'))
    (out / 'events.json').write_text(json.dumps([[round(e['lon'], 1), round(e['lat'], 1)] for e in atl if e['k'] == 'event']))

    def plain(p):
        s = p.read_text(encoding='utf-8'); i = s.find('<article class="text"')
        if i < 0:
            return ''
        t = ' '.join(re.findall(r'<p id="p\d+"[^>]*>(.*?)</p>', s[i:i + 60000], re.S)); t = html.unescape(re.sub(r'<[^>]+>', '', t)).replace('ß', 'ss').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('—', '-').replace('–', '-')
        t = unicodedata.normalize('NFKD', t); return re.sub(r'\s+', ' ', ''.join(c for c in t if 32 <= ord(c) < 127)).strip()
    n = 0
    for d in sorted((root / 'archive').iterdir()):
        if not d.is_dir():
            continue
        pages = sorted(d.glob('*/index.html'), key=lambda p: ('manifesto' not in p.parent.name, 'capital-volume-one' not in p.parent.name, 'collected' in p.parent.name or 'briefwechsel' in p.parent.name, p.parent.name))
        for p in pages[:6]:
            t = plain(p)
            if len(t) > 3000:
                (out / 'words' / f'{d.name}.txt').write_text(t[:12000]); n += 1; break
    return n, len(rows), sum(1 for _, x in rows if x)


def home(f):
    """f: counts. One picture at a time, cut to the next as you scroll: the title, then each section with its pages, then every page."""
    line = {'talk': 'Free, no account with anybody, nothing to buy.', 'read': f'{f["texts"]} complete texts by {f["writers"]} writers.', 'map': f'{f["events"]} uprisings, wars and turning points since 1776.', 'analyse': 'The book in moving pictures, and the figures for this year.',
            'build': '71 industries, planned in hours of labour.', 'act': 'Free to use, copy and hand on.', 'about': 'An organization for world revolution.'}
    secs = ''.join(f'<section class="nt-scene" id="s-{k}" data-pic="{FRONT[k]}"><ol class="nt-list">' + ''.join(f'<li><a href="{h}"><b>{esc(a)}</b><span>{esc(d)}</span></a></li>' for a, h, d in s) + f'</ol><div class="nt-foot"><h2 {word(n)}><a href="{u}">{n}</a></h2><p>{esc(line[k])}</p></div><p class="nt-cap" aria-hidden="true">{MADE[k]}</p></section>' for k, n, u, _, s in DOORS)
    return f"""<div class="nt nt-home">{picture('red-corridor')}
<section class="nt-scene nt-first" data-pic="red-corridor"><form class="nt-ask" data-ask action="/librarian/" role="search"><label for="nt-askq">Ask Pluribus</label><input id="nt-askq" type="text" maxlength="400" autocomplete="off" enterkeyhint="go" placeholder="Ask Pluribus: why do I hate my job?"><button aria-label="Ask">→</button></form><div class="nt-foot"><h1 {word('World revolution')}>World revolution</h1><p>Read the theory. Look at capital as it is. Organise.</p>
<p class="nt-row"><a class="nt-go" href="/archive/marx/communist-manifesto/">Start with the Manifesto →</a><a class="nt-go" href="/rooms/">Open a private room →</a><a class="nt-go" href="/mass/">Post something in public →</a><a class="nt-go nt-film" href="/assets/film/what-they-took.mp4" data-film>Watch the film, 1:06</a><button type="button" class="nt-hold" data-hold hidden>Pause</button></p></div></section>
{secs}</div>"""


# ---------------------------------------------------------------- the pages the doors open on
# a list, one word, and the picture of whatever is under the hand
HUBS = {
    'samizdat': ('Samizdat', 'Four tools for getting a text or a picture out of here and into somebody’s hands.', [
        ('Print a booklet', '/press/', 'Any text in the archive, laid out to print, fold and staple.', 'Print at home', 'marx-silhouette'),
        ('Clean a photo', '/safety/photos/', 'Take the place, the time and the phone out of a picture, and cover the faces.', 'In your browser', 'two-heads'),
        ('Pass a text on', '/share/', 'From one phone to another, with no internet at all.', 'Two phones', 'orbit-sphere'),
        ('Carry the archive', '/carry/', 'Keep every free text on your own device and pass them to whoever comes next.', 'Works without us', 'orbit-sphere')]),
    'talk': ('Apps', 'Six free apps. Nobody makes money from any of them, and you can copy them and hand them on.', [
        ('TIA', '/app/', 'This whole site as an app on your phone. Save a text and you can read it with no signal.', 'Free app', 'window-earth'),
        ('Pluribus', '/librarian/', 'Ask it anything. It answers in the writers’ own words, links to the paragraph, and you can write back if you don’t agree.', 'On your own device', 'orbit-sketch'),
        ('Mass', '/mass/', 'A public board. Votes move a post up or down, both numbers are there to see, and everything a moderator does is on record.', 'Anybody can read it', 'black-hole'),
        ('Council rooms', '/rooms/', 'Encrypted group chat that nobody owns. The members vote on who comes in and who goes.', 'Only the members can read it', 'orbit-sphere'),
        ('Secret ballot', '/ballot/', 'Hold a vote where nobody can tell who voted for what, not even you, and where anybody can check the count.', 'For a branch, a house or a co-op', 'spiral-lines'),
        ('Sovnet', '/sovnet/', 'A browser that blocks trackers, uses your own VPN and can wipe itself.', 'Windows, Mac, Linux, Android', 'sylvestre-eclipse'),
        ('Sovnet OS', '/sovnet/os/', 'A whole computer on a USB stick. Pull it out and everything you did is gone.', 'Any ordinary 64-bit computer', 'sylvestre-eclipse'),
        ('Photo cleaner', '/safety/photos/', 'Take the place, time and phone out of a picture before you post it.', 'In your browser', 'two-heads'),
        ('Samizdat press', '/press/', 'Turn any text in the archive into a booklet you can print and fold.', 'Print at home', 'marx-silhouette'),
        ('Carry the archive', '/carry/', 'Keep every free text on your own device and pass them to whoever comes next, so they’re still there if the site isn’t.', 'Works without us', 'orbit-sphere'),
        ('Pass a text on', '/share/', 'From one phone to another, with no internet at all.', 'Two phones', 'orbit-sphere')]),
    'analyse': ('Capital', 'The book first, then the same ideas with numbers you can change, then the world they describe, from company filings and official statistics.', [
        ('Capital in motion', '/capital/', 'Volumes one and two, 54 chapters, in pictures you can move, with the text underneath.', '54 chapters', 'marx-monument'),
        ('Models', '/models/', 'The working day, value and price, reproduction, the falling rate of profit, booms and slumps.', 'Theory, running', 'orbit-sphere'),
        ('Calculators', '/calculators/', 'How much of your day goes unpaid, what a price is made of, how long a strike can hold out.', 'Your own numbers', 'control-room'),
        ('The map of capital', '/spectre/capital/', 'The 500 biggest US companies and what they earned. Ten of them took more than a third of the profit.', '500 companies', 'night-towers'),
        ('What it runs on', '/atlas/infrastructure/', 'The ports, straits, mines and industries, and what’s lost down the line when one of them stops.', 'Three maps', 'dam'),
        ('Strikes', '/spectre/strikes/', 'Strikes in 127 countries since 1969, on a map you can play year by year.', '127 countries', 'dusk-train')]),
    'build': ('Build', 'What production for use would take, tried on real numbers. Run it, break it, or build it yourself.', [
        ('The cybernetic plan', '/plan/', 'An economy planned in hours of labour, paid in vouchers and steered by feedback.', '71 industries', 'control-room'),
        ('A plan for everybody', '/plan/world/', 'The whole world’s work, from the 2024 trade tables. Share it out, change the tools, end coal and oil, and see how long a week we’d all work.', '83 countries, 50 kinds of work', 'orbit-sphere'),
        ('Cybersyn', '/experiments/cybersyn/', 'The same idea at your size: Chile’s control room of 1973, rebuilt for co-ops and union branches.', 'Free to use', 'megastructure'),
        ('Futures', '/futures/', 'Mars, Europa, fusion, a rail line round the world: what a planned humanity could attempt.', 'Worked out in full', 'ship-sun'),
        ('Lights out', '/lights-out/', 'The stars are going out one by one, in a line that points at us. Nine people take twelve hundred years to find out why.', 'A game in nine chapters', 'sylvestre-eclipse'),
        ('Swarm', '/swarm/', 'Take Mercury apart and ring the sun with mirrors. It takes 300 years, and the people who build it can sack you.', 'A game, about 15 minutes', 'ship-sun'),
        ('Build a drone', '/experiments/drone/', 'A camera drone you can print and solder, part by part.', 'Plans and parts', 'drone-sickle')]),
    'act': ('Act', 'What to do before you go out, how to keep a group safe, and how to start one.', [
        ('Going to a protest', '/safety/', 'What to bring, what to leave at home, and what to do if somebody is arrested.', 'One sheet', 'red-rider'),
        ('Digital security', '/safety/digital/', 'Phones, chats and accounts, for people who organise.', 'Guide', 'eye-bomb'),
        ('Study circles', '/circle/', 'A reading plan for a group, week by week, with questions.', 'For two or more', 'imagined-meeting'),
        ('The apps', '/apps/', 'Something to argue with, a public board, private rooms, a secret ballot and a browser, all free to use, copy and hand on.', 'Seven of them', 'window-neon')]),
}
HUB_PATH = {'/samizdat/': 'samizdat', '/apps/': 'talk', '/analysis/': 'analyse', '/lab/': 'build', '/act/': 'act'}


def hub(k):
    """Apps, Capital, Build and Act: a card for each thing (hub_cards)"""
    import hub_cards
    v = lambda f: hashlib.md5((ROOT / 'assets' / f).read_bytes()).hexdigest()[:8]
    return hub_cards.page(k, HUBS[k][0], HUBS[k][1]).replace('__CARDS__', v('cards.js')).replace('<div class="cd-index"', f'<link rel="stylesheet" href="/assets/cards.css?v={v("cards.css")}">\n<div class="cd-index"', 1)


def read(groups, facts):
    """The writers by name. groups: [(name, [(name, address, years, texts, portrait, plate, words to search)])]"""
    out = ''.join(f'<section data-g><h2>{esc(g)}</h2><ul>' + ''.join(f'<li data-s="{esc(s)}"><a href="{u}" data-face="{im}" data-words="{own_words(im)}"><b>{badge(n, 26)}{esc(n)}</b><span>{esc(y.replace(' — ', '–').replace('TODAY', 'today'))}</span><em>{t or ""}</em></a></li>' for n, u, y, t, im, pl, s in ws) + '</ul></section>' for g, ws in groups)
    return f"""<div class="nt nt-hub nt-read">{picture(FRONT['read'])}<section class="nt-scene nt-short"><div class="nt-foot"><h1 {word('Read')}>Read</h1><p>{facts["texts"]} complete texts by {facts["writers"]} writers, {facts["words"]} words. Read them, listen to them or download them.</p></div>
<form class="nt-q" role="search" action="/archive/all/"><label class="sr" for="ntq">Find a writer, or press Enter to search inside every text</label><input id="ntq" name="q" type="search" placeholder="A writer, or any phrase" autocomplete="off"><button>Search the texts</button></form>
<p class="nt-quick"><a href="/archive/marx/communist-manifesto/">Start with the Manifesto</a><a href="/archive/marx/capital-volume-one/">Capital, volume I</a><a href="/archive/all/">Every text by date</a></p></section>
<div class="nt-names">{out}<p class="nt-none" hidden>No writer by that name. Press Enter to search inside the texts.</p></div><div class="nt-face" aria-hidden="true"></div></div>"""


# the writers who have a picture of their own among the plates
OWN = {'Karl Marx': 'marx-silhouette', 'V. I. Lenin': 'lenin-moon'}
EMBLEM = {'The Soviet Union': '/assets/archive/comintern.webp'}          # a badge in colour next to the name
START = {'Manifesto of the Communist Party', 'Capital, Volume I', 'Capital, Volume One', 'The Eighteenth Brumaire of Louis Bonaparte', 'The Civil War in France', 'Critique of the Gotha Programme', 'Wage Labour and Capital',
         'Imperialism, the Highest Stage of Capitalism', 'The State and Revolution', 'What Is to Be Done?', '"Left-Wing" Communism, an Infantile Disorder', 'Two Tactics of Social-Democracy in the Democratic Revolution', 'The April Theses', 'Marxism and the National Question', 'The Foundations of Leninism', 'Dialectical and Historical Materialism', 'On the Draft Constitution of the USSR', 'Marxism and Problems of Linguistics', 'Economic Problems of Socialism in the USSR', 'Report on an Investigation of the Peasant Movement in Hunan', 'On Practice', 'On Contradiction', 'On Protracted War', 'On New Democracy', 'On the Correct Handling of Contradictions Among the People'}


def badge(name, n): return f'<img class="nt-badge" src="{EMBLEM[name]}" alt="" width="{n}" height="{n}">' if name in EMBLEM else ''


def author(name, role, when, plate, face, here, away, links, prev, nxt, note=''):
    """One writer: a few texts to start with, the name, the face; under them every text, then what is elsewhere."""
    vol = sorted(((int(m.group(1)), y, u) for t, y, u, im, s in here if (m := re.match(r'Collected Works, Volume (\d+)$', t))))
    here = [x for x in here if not re.match(r'Collected Works, Volume \d+$', x[0])]
    years = [(re.sub(r'^(\w{3})\w* to (\w{3})\w*', r'\1–\2', t[10:]).replace('without a date', 'undated'), t, u) for t, y, u, im, s in here if t.startswith('Writings, ')]
    years.sort(key=lambda x: [w for w in x[2].split('/') if w.startswith('writings-')])
    here = [x for x in here if not x[0].startswith('Writings, ')]
    vol += sorted((int(m.group(2)), y, u) for t, y, u, im, s in here if (m := re.match(r'(Works|Selected Works), Volume (\d+)$', t)))
    here = [x for x in here if not re.match(r'(Works|Selected Works), Volume \d+$', x[0])]
    when = when.replace(' — ', '–')
    if ' · ' in when and when.split(' · ', 1)[1].isupper():
        a, b = when.split(' · ', 1); when = f'{a} · {b.title()}'
    row = lambda t, y, u, s='': f'<li><a href="{u}"><b>{esc(t)}</b><em>{esc(y)}</em>' + (f'<span>{esc(s)}</span>' if s else '') + '</a></li>'
    first = here if len(here) <= 7 else ([x for x in here if x[0] in START] or [x for x in here if not re.search(r'Band|Erster|Zweiter', x[0])])[:6]
    top = '<ol class="nt-list nt-works">' + ''.join(row(t, y, u) for t, y, u, im, s in first) + '</ol>' if first else ''
    rest = f'<h2 class="nt-h">All {len(here)} texts</h2><ol class="nt-list nt-works nt-two">' + ''.join(row(t, y, u, s) for t, y, u, im, s in here) + '</ol>' if len(here) > 7 else ''
    vols = f'<h2 class="nt-h">{"Selected Works" if name.startswith("Mao") else "Works" if name.endswith("Stalin") else "Collected Works"}, by volume</h2><p class="nt-vols">' + ''.join(f'<a href="{u}" title="{esc(y)}" aria-label="Volume {n}, {esc(y)}">{n}</a>' for n, y, u in vol) + '</p>' if vol else ''
    if years:
        vols += '<h2 class="nt-h">Everything, year by year</h2><p class="nt-vols nt-years">' + ''.join(f'<a href="{u}" title="{esc(t)}">{esc(n)}</a>' for n, t, u in years) + '</p>'
    small = '<h2 class="nt-h">On other sites</h2><ol class="nt-list nt-works nt-two nt-small">' + ''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener"><b>{esc(t)}</b><em>{esc(y)}</em></a></li>' for t, y, u in away) + '</ol>' if away else ''
    more = ''.join(f'<a href="{esc(u)}"{" download" if u.startswith("/assets") else ""}>{esc(t)}</a>' for t, u in links)
    pic = picture(OWN[name]) if name in OWN else f'<div class="nt-pic side nt-still" aria-hidden="true"><img class="face" src="{face}" alt="" fetchpriority="high"><i></i></div>'
    none = '' if here or vols else '<p class="nt-none">We don’t have a full text by this writer yet. The links below go to other sites.</p>'
    return f"""<div class="nt nt-hub nt-one" data-face="{face}" data-words="{own_words(face)}">{pic}<section class="nt-scene">{top}{none}<div class="nt-foot">{badge(name, 96)}<h1 {word(name)}>{esc(name)}</h1><p>{esc(when)}</p></div></section>
<div class="nt-under"><p class="nt-role">{role}</p><p class="nt-quick">{more}</p>{note}{rest}{vols}{small}<p class="nt-pn"><a href="{prev[1]}">← {esc(prev[0])}</a><a href="{nxt[1]}">{esc(nxt[0])} →</a></p></div></div>"""
