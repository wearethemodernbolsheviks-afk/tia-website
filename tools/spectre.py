"""Spectre: one graph of everything the site knows, for the investigation board (/spectre/).

Entities: people (writers, thinkers, leaders), works, events, parties, wars, places, uprisings, states, concepts.
Links: who wrote what; the influence map's relations; where things happened; which state each place lay in at the time
(from the borders data, by point in polygon); which people events name; which works name which people and use which
concepts most (counted in the full texts). Only public, historical and published material: no private individuals.
Writes assets/spectre/graph.json. Called from build_archive.py.
"""
import json, re, html
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parents[1]
TYPES = {'person': ['Person', '#FF2A2A'], 'work': ['Work', '#EDE6DC'], 'event': ['Event', '#F2C14E'], 'party': ['Party', '#34CFB0'],
         'war': ['War', '#FF9F43'], 'place': ['Place', '#4DA3FF'], 'uprising': ['Uprising', '#FF4FA3'], 'state': ['State', '#B48CFF'], 'concept': ['Concept', '#9CE37D']}
REL = {'wrote': 'Wrote', 'influence': 'Shaped', 'partner': 'Worked with', 'polemic': 'Wrote against', 'debate': 'Debated', 'break': 'Broke with',
       'at': 'Took place in', 'born': 'Born in', 'founded': 'Founded in', 'within': 'Inside', 'site': 'Took place in', 'read': 'Recommended reading',
       'names': 'Names', 'uses': 'Uses the idea of', 'naming': 'Names often', 'involves': 'Involves'}
# surnames that are also ordinary words or shared by several people: match the full name only
AMBIG = {'Smith', 'Owen', 'Bauer', 'Hess', 'Mill', 'Xi', 'Deng', 'Mao', 'Minh', 'Ho', 'Tito', 'Lafargue', 'Liebknecht', 'Bernstein', 'Zetkin', 'Plato', 'Kant', 'Goldman', 'Gorter'}
ALWAYS_SHORT = {'Plato', 'Kant', 'Mao', 'Tito'}   # unambiguous as written, though short


def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:48]


def strip(h): return html.unescape(re.sub(r'<[^>]+>', '', h or '')).strip()


def build(atlas_items, authors, byslug, nm, log=print):
    nodes, edges = {}, []
    def node(i, t, n, **kw):
        if i in nodes: nodes[i].update({k: v for k, v in kw.items() if v not in (None, '')}); return i
        nodes[i] = dict(i=i, t=t, n=n, **{k: v for k, v in kw.items() if v not in (None, '')}); return i
    def edge(a, b, k, note=None, w=None):
        if a in nodes and b in nodes and a != b: edges.append([a, b, k] + ([note] if note or w else []) + ([w] if w else []))

    atlas = json.loads((ROOT / 'content' / 'atlas.json').read_text(encoding='utf-8'))
    places = atlas['places']
    def place_node(name, lat=None, lon=None):
        if not name: return None
        base = name.split(' to ')[0].split('→')[0].strip()
        key = next((k for k in places if k.lower() == base.lower()), None)
        if key: lat, lon = places[key][:2]
        elif lat is None: return None
        nice = base if base != base.upper() else base.title()
        return node('pl:' + slug(base), 'place', nice, la=lat, lo=lon)

    # people, events, parties, wars from the atlas (already merged from the archive's writers and the non-Marxists)
    for it in atlas_items:
        k = it['k']
        if k == 'person':
            node(it['id'], 'person', it['t'], y=it.get('y'), d=it.get('d'), u=it.get('u'), g=it.get('tg'), la=it.get('lat'), lo=it.get('lon'), c=it.get('c'))
            p = place_node(it.get('p'), it.get('lat'), it.get('lon')); edge(it['id'], p, 'born')
        else:
            node(it['id'], k, it['t'], y=it.get('y'), d=it.get('d'), la=it.get('lat'), lo=it.get('lon'), u='/atlas/#' + it['id'])
            p = place_node(it.get('p'), it.get('lat'), it.get('lon')); edge(it['id'], p, 'founded' if k == 'party' else 'at')

    # works, from the archive's writers and the non-Marxists
    allworks = []
    for a in authors: allworks += a['works']
    for p in (nm['people'] if nm else []): allworks += p['works']
    seenw = set()
    for w in allworks:
        if w['id'] in seenw: continue
        seenw.add(w['id'])
        y = re.match(r'-?\d+', str(w.get('year', '')))
        url = w.get('path') or w.get('url')
        i = node('w:' + w['id'], 'work', w['title'], y=int(y.group()) if y else None, d=w.get('subtitle'), u=url, g='Full text here' if w['kind'] == 'hosted' else 'Link')
        for au in w.get('authors', [w.get('author')]): edge(au, i, 'wrote')

    # the influence map's relations
    for e in json.loads((ROOT / 'content' / 'network.json').read_text(encoding='utf-8')):
        edge(e[0], e[1], e[2], e[3] if len(e) > 3 else None)

    # uprisings
    uprisings = json.loads((ROOT / 'content' / 'uprisings.json').read_text(encoding='utf-8'))
    for u in uprisings:
        yrs = [int(x) for x in re.findall(r'\b1[6-9]\d\d\b', u['dates'])]
        pl = list(u['places'].values())
        i = node('u:' + u['slug'], 'uprising', u['title'], y=min(yrs) if yrs else None, y2=max(yrs) if yrs else None, d=u['lede'], u='/uprisings/' + u['slug'] + '/',
                 la=pl[0][1] if pl else None, lo=pl[0][2] if pl else None)
        for nm_, lat, lon in pl[:6]:
            j = node('pl:' + slug(nm_), 'place', nm_, la=lat, lo=lon); edge(i, j, 'site')
        for title, href in u.get('read', []):
            w = next((n for n in nodes.values() if n['t'] == 'work' and n.get('u') == href), None)
            if w: edge(i, w['i'], 'read')

    # states, and which state each dated place lay in (the borders snapshot nearest before, or the first one)
    bmeta = json.loads((ROOT / 'assets' / 'borders' / 'polities.json').read_text(encoding='utf-8'))
    for p in bmeta['polities']:
        ys = [int(y) for y, e in p['years'].items() if e]
        node('s:' + p['key'], 'state', p['title'], y=min(ys) if ys else None, y2=max(ys) if ys else None, u='/atlas/borders/#p=' + p['key'],
             d='Followed through ' + ', '.join(dict.fromkeys(e['label'] for e in p['years'].values() if e)) + '.')
    years = bmeta['years']
    world = {}
    def snapshot(y):
        cand = [s for s in years if s <= y] or [years[0]]
        s = cand[-1]
        if s not in world:
            d = json.loads((ROOT / 'assets' / 'borders' / f'world-{s}.json').read_text(encoding='utf-8'))
            feats = []
            for f in d['f']:
                if not f['r']: continue
                for poly in f['p']:
                    ring = np.array(poly[0], float).reshape(-1, 2) / 100
                    feats.append((ring.min(0), ring.max(0), MPath(ring), f['r']))
            world[s] = feats
        return s
    # the point itself, then a ring of nearby points: islands and coastal towns can fall just outside simplified borders
    probes = [(0, 0)] + [(dx, dy) for r_ in (0.15, 0.3, 0.45) for dx, dy in ((r_, 0), (-r_, 0), (0, r_), (0, -r_), (r_, r_), (-r_, -r_), (r_, -r_), (-r_, r_))]
    joined = 0
    for n in list(nodes.values()):
        if n['t'] not in ('event', 'party', 'war', 'person', 'uprising') or n.get('la') is None or n.get('y') is None: continue
        s = snapshot(n['y'])
        hit = None
        for dx, dy in probes:
            x, y = n['lo'] + dx, n['la'] + dy
            for lo_, hi, path, roles in world[s]:
                if lo_[0] <= x <= hi[0] and lo_[1] <= y <= hi[1] and path.contains_point((x, y)): hit = roles; break
            if hit: break
        if hit:
            for key, r in hit.items():
                if key == 'socialist' and r != 1: continue
                edge(n['i'], 's:' + key, 'within', f'in the {s} borders' + ('' if r == 1 else ' (colony or occupied)')); joined += 1

    # name patterns for people
    people = [n for n in nodes.values() if n['t'] == 'person']
    pats = []
    for p in people:
        name = p['n']; parts = name.split(); last = parts[-1]
        forms = {name}
        if len(parts) > 1 and (last not in AMBIG and len(last) > 3 or last in ALWAYS_SHORT): forms.add(last)
        if len(parts) == 1 and (len(name) > 4 or name in ALWAYS_SHORT): forms.add(name)
        pats.append((p['i'], re.compile(r'\b(?:' + '|'.join(re.escape(x) for x in sorted(forms, key=len, reverse=True)) + r')\b')))
    # events, parties, wars and uprisings: the people they name
    involved = 0
    for n in list(nodes.values()):
        if n['t'] not in ('event', 'party', 'war', 'uprising'): continue
        txt = n['n'] + ' ' + (n.get('d') or '')
        for pid, rx in pats:
            if rx.search(txt): edge(n['i'], pid, 'involves'); involved += 1
    for u in uprisings:
        txt = ' '.join(e[3] for e in u['events'] if len(e) > 3) + ' ' + u.get('lesson', '')
        for pid, rx in pats:
            c = len(rx.findall(txt))
            if c: edge('u:' + u['slug'], pid, 'involves', f'named {c} times in its timeline' if c > 1 else None); involved += 1

    # read the full texts: which works name which people, and use which concepts most
    texts = {}
    for w in allworks:
        if w['kind'] != 'hosted' or w.get('lang', 'en') != 'en': continue
        f = ROOT / 'content' / 'texts' / f"{w['id']}.txt"
        if f.exists(): texts['w:' + w['id']] = (w.get('authors', [w.get('author')]), f.read_text(encoding='utf-8', errors='ignore'))
    gloss = json.loads((ROOT / 'content' / 'glossary.json').read_text(encoding='utf-8'))
    cpats = []
    for term, variants, desc in gloss:
        i = node('c:' + slug(term), 'concept', term, d=desc, u='/archive/glossary/')
        cpats.append((i, re.compile(r'\b(?:' + '|'.join(re.escape(v) for v in sorted(set(variants) | {term}, key=len, reverse=True)) + r')s?\b', re.I)))
    pair = Counter(); crate = defaultdict(list)
    for wid, (auths, txt) in texts.items():
        words = max(1, len(txt.split()))
        for pid, rx in pats:
            if pid in auths: continue
            c = len(rx.findall(txt))
            if c >= 3:
                edge(wid, pid, 'names', f'{c} times', c)
                for a in auths: pair[(a, pid)] += c
        for cid, rx in cpats:
            c = len(rx.findall(txt))
            if c >= 3: crate[cid].append((c / words * 1e4, c, wid))
    for (a, b), c in pair.items():
        if c >= 8: edge(a, b, 'naming', f'{c} times across their works here', c)
    for cid, lst in crate.items():
        for rate, c, wid in sorted(lst, reverse=True)[:6]: edge(wid, cid, 'uses', f'{c} times', c)

    # tidy: drop places nobody points at, round coordinates, trim text, one edge per pair and kind
    used = {e[0] for e in edges} | {e[1] for e in edges}
    out = []
    for n in nodes.values():
        if n['t'] == 'place' and n['i'] not in used: continue
        if n.get('d'): n['d'] = strip(n['d'])[:320]
        for k in ('la', 'lo'):
            if n.get(k) is not None: n[k] = round(n[k], 3)
        out.append(n)
    keep = {n['i'] for n in out}
    seen, uniq = set(), []
    for e in edges:
        k = (e[0], e[1], e[2])
        if e[0] in keep and e[1] in keep and k not in seen: seen.add(k); uniq.append(e)
    g = {'types': TYPES, 'rel': REL, 'nodes': out, 'edges': uniq}
    d = ROOT / 'assets' / 'spectre'; d.mkdir(parents=True, exist_ok=True)
    (d / 'graph.json').write_text(json.dumps(g, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    tc = Counter(n['t'] for n in out); ec = Counter(e[2] for e in uniq)
    log(f'  spectre: {len(out)} entities {dict(tc)}; {len(uniq)} links {dict(ec)}; {joined} placed inside states; {involved} people-in-events links; {len(texts)} texts read')
    return g
