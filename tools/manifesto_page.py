"""The Manifesto in motion (/manifesto/). One dot for every word of it, and the dots act it out as you scroll; underneath, the whole text with each paragraph in plain words beside it.
The words are the archive's own page, the plain words are content/plain/communist-manifesto.txt, and every quotation here is looked up in the text when the page is built: the build stops if a word is different. Scenes: assets/manifesto.js."""
import html, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
esc = html.escape
SRC = '/archive/marx/communist-manifesto/'
# id, ground (the site's own section colours), the paragraphs it's about, their words, ours, 'big' sets theirs as a headline
STEPS = [
    ('ghost', 'map', (1, 3), 'A spectre is haunting Europe—the spectre of Communism.', 'The Pope, the Tsar and the police are all after it. It was a good joke to open with. The people who’d ordered this were a small league of exiles, and they’d asked two young men to write down what they stood for.', ''),
    ('ranks', 'read', (8, 10), 'The history of all hitherto existing societies is the history of class struggles.', 'Rome had patricians, knights, plebeians and slaves. The Middle Ages had lords, vassals, guild-masters, journeymen and serfs. There were a lot of steps, and everybody was standing on somebody.', ''),
    ('camps', 'act', (11, 19), 'splitting up into two great hostile camps', 'Capitalism clears the ladder away. You own the place, or you work there.', ''),
    ('cash', 'build', (20, 23), 'no other nexus between man and man than naked self-interest, than callous "cash payment."', 'Lords used to have duties and priests made promises, on paper anyway. Now there’s a price, and that’s all there is between people. They nearly sound pleased about it. At least nobody’s pretending any more.', ''),
    ('melt', 'talk', (24, 24), 'All that is solid melts into air', 'People forget that the Manifesto admires the capitalists. They can’t sit still. They have to keep tearing up the way things are made, and whatever you thought would last goes up with it.', 'big'),
    ('globe', 'map', (25, 31), 'It must nestle everywhere, settle everywhere, establish connexions everywhere.', 'When this was written most countries didn’t have a railway. Cheap goods, they say, are the heavy artillery that knocks down every wall.', ''),
    ('crash', 'analyse', (32, 33), 'the epidemic of over-production', 'People go without because too much has been made. Any earlier age would’ve thought you were mad. And the way out of each crash, they say, prepares a bigger one.', 'big'),
    ('machine', 'build', (34, 40), 'He becomes an appendage of the machine', 'The worker is the red tooth. The job’s been cut down to one small movement, so anybody can do it, so it’s paid like something anybody can do.', ''),
    ('union', 'act', (41, 47), 'The real fruit of their battles lies, not in the immediate result, but in the ever-expanding union of the workers.', 'First it’s one person, then one factory, then a trade in one town. Most of the time they lose. What they get to keep is each other.', ''),
    ('grave', 'read', (48, 57), 'its own grave-diggers', 'Industry needs workers, puts them under one roof and teaches them to move together. Nobody else could have done it so thoroughly.', 'big'),
    ('nine', 'map', (59, 86), 'private property is already done away with for nine-tenths of the population', 'They don’t mean your coat. They mean owning the things other people have to work with. Here are ten people, and the dots are what there is.', ''),
    ('past', 'about', (80, 108), 'In bourgeois society, therefore, the past dominates the present', 'The past is that block: everything earlier work has piled up. Today it hires you and sends you home. They want the living to decide what it’s for.', ''),
    ('borders', 'talk', (109, 123), 'The working men have no country. We cannot take from them what they have not got.', 'These are today’s borders. Every one of them was drawn by somebody, and the Manifesto expects them to matter less and less.', ''),
    ('ten', 'build', (124, 140), '', '', ''),
    ('each', 'analyse', (141, 141), 'the free development of each is the condition for the free development of all', 'That’s the whole promise in one line. Nobody has to be the same as anybody. Move something through them and see.', ''),
    ('others', 'read', (142, 203), 'deserted with loud and irreverent laughter', '', ''),
    ('spring', 'map', (204, 214), 'that country is on the eve of a bourgeois revolution', 'They meant Germany, and they were right within weeks. Paris rose in the same month the Manifesto came off the press, and Berlin in March. Almost all of it was beaten inside eighteen months.', ''),
    ('chains', 'act', (215, 215), 'The proletarians have nothing to lose but their chains. They have a world to win.', '', ''),
    ('unite', 'open', (216, 216), 'WORKING MEN OF ALL COUNTRIES, UNITE!', '', 'end'),
]
TEN = [(130, 'No private land'), (131, 'Tax the rich, steeply'), (132, 'No inheritance'), (133, 'Seize what emigrants and rebels own'), (134, 'One public bank'), (135, 'Public transport and communications'), (136, 'Public factories, one common plan'), (137, 'Everybody works'), (138, 'Join town and country'), (139, 'Free schools, no child labour')]
OTHERS = [((143, 154), 'Nobles who hate capitalists', 'They waved the workers’ begging bowl as a flag. Then the workers saw the coats of arms on their backsides.'), ((155, 162), 'Shopkeepers who want the old days back', 'Good at saying what’s wrong. The cure is to go backwards.'), ((163, 179), 'German philosophers', 'They took the French ideas and turned them into talk about Human Nature.'),
          ((180, 188), 'Kind-hearted capitalists', 'They want to keep everything, only without the workers being angry.'), ((189, 203), 'Dreamers with a plan', 'Owen, Fourier and Saint-Simon saw a lot. But they thought the rich would pay for it.')]
LINES = {'text': 'text'}


def plain(): return dict(l.split('|', 1) for l in (ROOT / 'content/plain/communist-manifesto.txt').read_text(encoding='utf-8').splitlines() if l.strip())


def inside(x, y, ring):
    r = False; n = len(ring) // 2; j = n - 1
    for i in range(n):
        xi, yi, xj, yj = ring[2 * i], ring[2 * i + 1], ring[2 * j], ring[2 * j + 1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: r = not r
        j = i
    return r


def europe():
    """dots for the land between Ireland and the Urals' edge, and the ones that stand on a border"""
    W = json.loads((ROOT / 'assets/worldiso.json').read_text()); box = (-1100, 3500, 3400, 6200); R = []
    for k, v in W.items():
        for r in v:
            xs, ys = r[0::2], r[1::2]
            if max(xs) > box[0] and min(xs) < box[2] and max(ys) > box[1] and min(ys) < box[3]: R.append((k, r, min(xs), max(xs), min(ys), max(ys)))
    step = 52; grid = {}
    for gy in range(box[1], box[3], int(step * .66)):
        for gx in range(box[0], box[2], step):
            for k, r, a, b, c, d in R:
                if a <= gx <= b and c <= gy <= d and inside(gx, gy, r): grid[gx, gy] = k; break
    land, line = [], []
    for (x, y), k in grid.items():
        nb = [grid.get((x + dx * step, y + dy * int(step * .66))) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))]; (line if any(q and q != k for q in nb) else land).append([x, y])
    return {'box': box, 'land': [v for p in land for v in p], 'line': [v for p in line for v in p]}


def build(B):
    s = (ROOT / SRC.strip('/') / 'index.html').read_text(encoding='utf-8'); T = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip()
    P = {int(i): T(t) for i, t in re.findall(r'id="p(\d+)"[^>]*>(.*?)</(?:p|h\d)>', s, re.S)}; N = sum(len(t.split()) for t in P.values()); pl = plain(); L = []
    for cid, g, (a, b), q, ours, kind in STEPS:
        where = next((i for i in range(a, b + 1) if q in P[i]), None) if q else a
        if where is None: raise SystemExit(f'The Manifesto doesn’t say: {q}')
        show = q.replace('"cash payment."', '‘cash payment’'); show = show[0].upper() + show[1:] if kind == 'big' else show
        if kind == 'end': body = f'<h2 class="sr">{esc(q.capitalize())}</h2><p class="mf-o">That was every word of it. The text is below, with each paragraph in plain words next to it.</p><p class="mf-go"><a href="#read">Read it all</a><a href="/circle/#ci-first">Read it with somebody</a></p>'
        elif cid == 'ten': body = f'<h2 class="mf-h">Ten things to do first</h2><p class="mf-o" aria-live="polite">It isn’t all smoke. This is the programme, “pretty generally applicable” in the most advanced countries of 1848. Some of it you live with. Some of it you don’t.</p><ol class="mf-ten">' + ''.join(f'<li><button type="button" data-ten="{i}" aria-pressed="false"><b>{i + 1}</b>{esc(n)}</button></li>' for i, (p, n) in enumerate(TEN)) + '</ol>'
        elif cid == 'others':
            share = sum(len(P[i].split()) for i in range(142, 204)) / N; body = f'<h2 class="mf-h">{share:.0%} of it is about other socialists</h2><p class="mf-o" aria-live="polite">This is the whole Manifesto as it’s printed, one dot a word. Five kinds of socialist get it in the neck. Tap one.</p><ol class="mf-ten five">' + ''.join(f'<li><button type="button" data-five="{i}" aria-pressed="false">{esc(n)}</button></li>' for i, (r, n, d) in enumerate(OTHERS)) + '</ol>'
        else: body = f'<blockquote class="{kind or "q"}"><p>{esc(show)}</p></blockquote>' + (f'<p class="mf-o">{esc(ours)}</p>' if ours else '') + f'<p class="mf-at"><a href="#r{where}">Read that paragraph</a></p>'
        L.append(f'<section class="mf-s" id="{cid}" data-scene="{cid}" data-on="{g}" data-from="{a}" data-to="{b}"><div class="mf-t">{body}</div></section>')
    if 'pretty generally applicable' not in P[129]: raise SystemExit('p129')
    rows = []
    for i, t in P.items():
        if f'p{i}' not in pl: rows.append(f'<h3 id="r{i}">{esc(re.sub(r"(LITERATURE)(1)", r"\1 · \2", t))}</h3>')
        else: rows.append(f'<div class="mf-row" id="r{i}"><p>{esc(t)}</p><p>{esc(pl["p" + str(i)])}</p></div>')
    words, at = [], []
    for i, t in P.items(): w = t.split(); words += w; at += [i] * len(w)
    rev = next(x for x in json.loads((ROOT / 'assets/revolutions.json').read_text(encoding='utf-8'))['revs'] if x['id'] == 'europe-1848')['e']
    cnt = [0] * (max(P) + 1)
    for i in at: cnt[i] += 1
    data = {'words': ' '.join(words), 'count': cnt, 'eu': europe(), 'spring': [[e[1], e[2], e[3], e[4]] for e in rev if e[0] < '1848-04' and e[2] != 'Venice'], 'ten': [pl[f'p{p}'] for p, _ in TEN], 'five': [[*r, d] for r, _, d in OTHERS]}
    (ROOT / 'assets/manifesto.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    v = lambda f: B._v(f)
    body = f"""<div class="mf" data-data="/assets/manifesto.json?v={v('assets/manifesto.json')}"><div class="mf-view"><canvas aria-hidden="true"></canvas><p class="mf-word" aria-hidden="true" hidden></p></div>
<div class="mf-run"><section class="mf-s mf-top" id="top" data-scene="page" data-on="read" data-from="1" data-to="0"><div class="mf-t"><h1>The Communist Manifesto</h1><p class="mf-o">London, February 1848. Marx was 29 and Engels was 27. It’s about {round(N, -2):,} words long, and every dot on this page is one of them. Point at one and see. Then scroll, and they’ll act it out.</p><p class="mf-go"><a href="#read">Go straight to the text</a></p></div></section>
{chr(10).join(L)}</div>
<section class="mf-read" id="read" data-on="read"><div class="mf-rh"><h2>All of it, in plain words</h2><p>On one side the English translation of 1888, which Engels went over himself. On the other, the same paragraph the way you’d say it to a friend. The plain words are ours, so if something sounds odd, trust the other side.</p><div class="mf-pick" role="group" aria-label="What to show"><button type="button" data-show="both" aria-pressed="true">Both</button><button type="button" data-show="ours" aria-pressed="false">Only plain words</button><button type="button" data-show="theirs" aria-pressed="false">Only the Manifesto</button></div></div>
<div class="mf-rows">{chr(10).join(rows)}</div>
<p class="mf-go"><a href="{SRC}">Listen to it or download it</a><a href="/press/?t={SRC}">Print it as a booklet</a><a href="/capital/">Go on to Capital</a></p></section></div>
<script src="/assets/manifesto.js?v={v('assets/manifesto.js')}" defer></script>"""
    out = B.page('The Communist Manifesto in motion · TIA', f'The Communist Manifesto acted out by its own words: one dot for each of them. Then the whole text, with every paragraph in plain words beside it.', '/manifesto/', body, script=False, active='Archive', head=f'<link rel="stylesheet" href="/assets/manifesto.css?v={v("assets/manifesto.css")}">')
    (ROOT / 'manifesto').mkdir(exist_ok=True); (ROOT / 'manifesto/index.html').write_text(out, encoding='utf-8'); print(f'  the Manifesto in motion: {N:,} words, {len(STEPS)} scenes')


if __name__ == '__main__':
    import sys; sys.path.insert(0, str(ROOT / 'tools')); import build_archive as B; build(B)
