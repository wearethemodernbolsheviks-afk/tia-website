"""Atlas: revolutions, played out on their own maps (/atlas/revolutions/). Text: content/revolutions.txt. Land: content/revolution_maps.json. Imported by build_archive.py."""
import html
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
esc = lambda s: html.escape(s, quote=True)
KIND = {'peasants': 'A peasant war', 'bourgeois': 'A revolution against kings and lords', 'slaves': 'A revolution against slavery', 'national': 'A national revolution', 'workers': 'A workers’ revolution'}
ERA = [('1500s to 1700s', 1500, 1799), ('1800s', 1800, 1899), ('1900 to 1945', 1900, 1944), ('Since 1945', 1945, 2100)]
CITY = [('The Paris Commune, 1871', '/uprisings/paris-commune-1871/'), ('October 1917 in Petrograd', '/uprisings/october-1917/'), ('Germany, 1918', '/uprisings/german-revolution-1918/'), ('The factories of Turin, 1920', '/uprisings/turin-1920/'), ('Every uprising, day by day', '/uprisings/')]
MON = 'January February March April May June July August September October November December'.split()


def day(d): y, m, n = d.split('-'); return f'{int(n)} {MON[int(m) - 1]} {y}'


def ground(r):
    """What an event does to the colour of the map. r and c take the ground around their place. After the letter: x, a blow that takes nothing;
    w, that side now holds every place in the story that was ever taken; >r:A;B, places A and B change hands as well."""
    held = {}
    for e in r['events']:
        g, s = e['g'], {'r': 1, 'c': -1, 'n': 0}[e['k']]; e['c'] = []; head, _, tail = g.partition('>'); assert head[1:] in ('', 'x', 'w'), g
        if s and head[1:] != 'x': held[e['place']] = e['at']; e['c'] = [e['at'] + [s]] if head[1:] != 'w' else [a + [s] for p, a in held.items() if p != e['place']] + [e['at'] + [s]]
        if tail:
            t = 1 if tail[0] == 'r' else -1
            for p in tail[2:].split(';'): assert p in held, (r['id'], e['d'], p); e['c'].insert(0, held[p] + [t])


def read_all():
    out = []
    for n, l in enumerate((ROOT / 'content/revolutions.txt').read_text(encoding='utf-8').splitlines(), 1):
        if not l.strip() or l.startswith('#'): continue
        p = [x.strip() for x in l.lstrip('@ ').split('|')]
        if l.startswith('@'):
            assert len(p) == 8 and p[4] in KIND, (n, len(p)); out.append(dict(id=p[0], title=p[1], years=p[2], where=p[3], kind=p[4], about=p[5], after=p[6], read=p[7], events=[])); continue
        assert len(p) in (5, 6) and p[3][0] in 'rcn', (n, l[:60]); la, lo = map(float, p[2].split(',')); r = out[-1]; day(p[0]); f = None
        if len(p) == 6 and p[5]: f = next((e['at'] for e in r['events'] if e['place'] == p[5]), EXTRA.get(p[5])); assert f, (n, 'unknown origin', p[5])
        assert not r['events'] or p[0] >= r['events'][-1]['d'], (n, 'out of order', p[0]); r['events'].append(dict(d=p[0], place=p[1], at=[la, lo], k=p[3][0], g=p[3], t=p[4], f=f))
    for r in out: ground(r)
    return sorted(out, key=lambda r: r['events'][0]['d'])


# places things came from that have no event of their own before
EXTRA = {'London': [51.51, -.09], 'Paris': [48.86, 2.35], 'Marseille': [43.30, 5.37], 'Mendoza': [-32.89, -68.84], 'Berlin': [52.52, 13.40], 'Atlanta': [33.75, -84.39], 'Moscow': [55.75, 37.62], 'Rasht': [37.28, 49.58], 'Salonica': [40.64, 22.94], 'Shenyang': [41.80, 123.43], 'Catavi': [-18.41, -66.58], 'Guatemala': [14.6, -90.5], 'Lisbon': [38.71, -9.14],
         'Philadelphia': [39.95, -75.15], 'New York': [40.71, -74.01], 'Maipú': [-33.51, -70.76], 'Chihuahua': [28.63, -106.08], 'Rolpa': [28.37, 82.63], 'Washington': [38.90, -77.04], 'Anqing': [30.54, 117.05], 'Wuchang': [30.55, 114.31], 'Shanghai': [31.23, 121.47], 'Melilla': [35.29, -2.94], 'Vaasa': [63.10, 21.62]}

# events of the atlas's globe that have an animation here
LINK = {'The Paris Commune': 'commune-1871', 'The October Revolution': 'russia-1917', 'The Kronstadt rising': 'russia-1917', 'The German Revolution': 'germany-1918', 'The Bavarian Soviet Republic': 'germany-1918', 'The Hungarian Soviet Republic': 'hungary-1919', 'The Hungarian Revolution': 'hungary-1956', 'Thomas Sankara takes power': 'burkina-1983', "The People's War in Nepal": 'nepal-1996',
        'The Declaration of Independence': 'america-1775', 'The Haitian Revolution': 'haiti-1791', 'The First French Republic': 'france-1789', 'The Conspiracy of Equals': 'france-1789', 'The Revolution of 1905': 'russia-1905', 'The Potemkin mutiny': 'russia-1905', 'The Mexican Revolution': 'mexico-1910', 'The Easter Rising': 'ireland-1916',
        'The Finnish Civil War': 'finland-1918', 'The February Revolution': 'russia-1917', 'The Mongolian Revolution': 'mongolia-1921', 'The Spanish Revolution': 'spain-1936', 'The August Revolution': 'vietnam-1945', "The People's Republic of China": 'china-1949', 'The Long March ends': 'china-1949', 'The Nanchang Uprising': 'china-1949',
        'The Bolivian National Revolution': 'bolivia-1952', 'The 14 July Revolution': 'iraq-1958', 'The Cuban Revolution': 'cuba-1953', 'The Bay of Pigs': 'cuba-1953', 'The Zanzibar Revolution': 'zanzibar-1964', 'The Carnation Revolution': 'portugal-1974', 'The Ethiopian Revolution': 'ethiopia-1974', 'The independence of Angola': 'angola-1961',
        'The independence of Mozambique': 'mozambique-1964', 'The Iranian Revolution': 'iran-1978', 'The Sandinista Revolution': 'nicaragua-1979', 'The Grenada Revolution': 'grenada-1979'}

CSS = """
.rv { scroll-margin-top: 104px; display: grid; grid-template-columns: minmax(0, 1fr) 372px; gap: 0 38px; align-items: start; }
.rv-stage { position: relative; aspect-ratio: 4 / 3; max-height: 74vh; width: 100%; } .rv-stage canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
.rv-date { position: absolute; left: 0; top: 0; margin: 0; padding: 2px 14px 6px 0; background: rgba(4,6,7,.82); pointer-events: none; } .rv-date b { display: block; font: 500 clamp(22px, 2.9vw, 44px)/1.05 var(--display, "Invariance Orbit", Invariance Text, monospace); color: #F1E7D2; } .rv-date span { font: 400 18px/1.3 var(--mono); color: #FF5A55; }
.rv button { font: 400 16px/1.25 var(--mono); color: #F1E7D2; background: #0D1012; border: 1px solid rgba(241,231,210,.42); min-height: 44px; padding: 8px 14px; cursor: pointer; } .rv button:hover { background: #F1E7D2; color: #040607; }
.rv-ctl { display: flex; gap: 10px; align-items: center; margin-top: 14px; } .rv-ctl .p { min-width: 92px; } .rv-bar { position: relative; flex: 1; height: 44px; cursor: pointer; touch-action: none; } .rv-bar::before { content: ''; position: absolute; left: 0; right: 0; top: 21px; height: 2px; background: rgba(241,231,210,.3); }
.rv-bar i { position: absolute; top: 14px; width: 4px; height: 16px; margin-left: -2px; background: #F1E7D2; } .rv-bar i.r { background: #FF3038; } .rv-bar i.c { background: #7FB0E6; } .rv-bar i.on { top: 6px; height: 32px; width: 8px; margin-left: -4px; }
.rv-now { min-height: 9.6em; } .rv-now h2 { margin: 0 0 4px !important; font-size: clamp(25px, 2.3vw, 36px) !important; line-height: 1.08 !important; color: #F1E7D2 !important; } .rv-now .yr { margin: 0 0 16px; color: #B9B09E; font-size: 16px; } .rv-now h3 { margin: 0 0 4px; font: 400 18px/1.3 var(--mono); color: #FF5A55; } .rv-now h3.c { color: #8FBCEB; } .rv-now h3.n { color: #F1E7D2; } .rv-now p { margin: 0 0 12px; font-size: 18px; line-height: 1.55; color: #F1E7D2; }
.rv-now .q { color: #B9B09E; font-size: 15.5px; } .rv-key { display: flex; flex-wrap: wrap; gap: 6px 20px; margin: 12px 0 0; padding: 0; list-style: none; font-size: 15px; color: #B9B09E; } .rv-key i { display: inline-block; width: 11px; height: 11px; margin-right: 8px; background: var(--c); }
.rv-pick { grid-column: 1 / -1; margin-top: 40px; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 30px 34px; } .rv-pick h3 { margin: 0 0 8px; font: 400 18px/1.2 var(--mono); color: #F1E7D2; } .rv-pick button, .rv-pick a { display: flex; width: 100%; box-sizing: border-box; justify-content: space-between; gap: 12px; text-align: left; border: 0 !important; border-top: 1px solid rgba(241,231,210,.26) !important; background: none !important; padding: 10px 0; min-height: 44px; color: #F1E7D2; text-decoration: none; font: 400 16px/1.3 var(--mono); }
.rv-pick button span { color: #B9B09E; white-space: nowrap; font-size: 14.5px; } .rv-pick button:hover, .rv-pick a:hover, .rv-pick [aria-current="true"] { color: #FF5A55 !important; }
.rv-all details { border-top: 1px solid rgba(241,231,210,.26); } .rv-all summary { padding: 13px 0; min-height: 44px; box-sizing: border-box; cursor: pointer; font-size: 18px; } .rv-all summary span { color: #B9B09E; font-size: 15px; margin-left: 10px; } .rv-all p, .rv-all li { max-width: 76ch; font-size: 16.5px; line-height: 1.55; } .rv-all ol { padding: 0; list-style: none; } .rv-all li { padding: 6px 0; } .rv-all li b { font-weight: 400; color: #FF5A55; } .rv-txt p { max-width: 74ch; font-size: 17px; line-height: 1.6; }
@media (max-width: 1100px) { .rv { grid-template-columns: minmax(0, 1fr); } .rv-now { margin-top: 20px; } .rv-pick { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 640px) { .rv-stage { width: calc(100% + 2 * var(--pad, 20px)); margin-left: calc(var(--pad, 20px) * -1); } .rv-date { padding-left: var(--pad, 20px); } .rv-pick { grid-template-columns: minmax(0, 1fr); } .rv-ctl { flex-wrap: wrap; } .rv-bar { flex-basis: 100%; order: 5; } .rv-now p { font-size: 17px; } }
"""


def build(page, dm, ABOUT_CSS, _v):
    R = read_all(); M = json.loads((ROOT / 'content/revolution_maps.json').read_text()); n = sum(len(r['events']) for r in R); assert all(r['id'] in M['maps'] for r in R)
    data = dict(w=M['w'], h=M['h'], kind=KIND, revs=[dict(id=r['id'], n=r['title'], y=r['years'], w=r['where'], k=r['kind'], a=r['about'], z=r['after'], q=r['read'], **M['maps'][r['id']], e=[[e['d'], day(e['d']), e['place'], e['at'][0], e['at'][1], e['k'], e['t'], e['f'], e['c']] for e in r['events']]) for r in R])
    (ROOT / 'assets/revolutions.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    pick = ''.join(f'<div><h3>{t}</h3>' + ''.join(f'<button type="button" data-rev="{r["id"]}">{esc(r["title"][4:5].upper() + r["title"][5:] if r["title"].startswith("The ") and len(r["title"]) > 28 else r["title"])}<span>{r["years"]}</span></button>' for r in R if a <= int(r['events'][0]['d'][:4]) <= b) + '</div>' for t, a, b in ERA)
    every = ''.join(f'<details id="t-{r["id"]}"><summary>{esc(r["title"])}<span>{r["years"]}</span></summary><p>{esc(r["about"])}</p><ol>' + ''.join(f'<li><b>{day(e["d"])}, {esc(e["place"])}.</b> {esc(e["t"])}</li>' for e in r['events']) + f'</ol><p>{esc(r["after"])}</p><p>Read more: {esc(r["read"])}.</p></details>' for r in R)
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap"><p class="dk-kick" style="color: #F2C14E">{dm('#F2C14E')}Atlas · Revolutions{dm('#F2C14E')}</p><h1 class="dk-h1">Revolutions</h1>
    <p class="dk-lede">{len(R)} revolutions, from the German peasants of 1524 to the end of Nepal’s monarchy in 2008. Pick one and watch it spread, place by place, on the days it happened.</p><p><a class="dk-btn" href="/atlas/#russia-1917">See them on the globe</a></p></section>
  <section class="dk-sec ab-wrap"><div class="rv" id="rv" data-src="/assets/revolutions.json?v={_v('assets/revolutions.json')}">
      <div><div class="rv-stage"><canvas id="rv-cv" role="img" aria-label="A map on which the events light up one after another. Each one is described beside it."></canvas><p class="rv-date" aria-hidden="true"><b></b><span></span></p></div>
        <div class="rv-ctl"><button type="button" class="p" id="rv-play">Play</button><button type="button" id="rv-prev" aria-label="The event before">←</button><button type="button" id="rv-next" aria-label="The next event">→</button><div class="rv-bar" id="rv-bar" role="slider" tabindex="0" aria-label="Events" aria-valuemin="1" aria-valuemax="1" aria-valuenow="1"></div></div>
        <ul class="rv-key"><li><i style="--c: #FF3038"></i>The revolution</li><li><i style="--c: #7FB0E6"></i>Against it</li><li><i style="--c: #F1E7D2"></i>Neither</li></ul></div>
      <div class="rv-now" id="rv-now" aria-live="polite"></div>
      <div class="rv-pick">{pick}<div><h3>One city, day by day</h3>{''.join(f'<a href="{u}">{esc(t)}</a>' for t, u in CITY)}</div></div></div></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>How far to trust it</h2></div><div class="rv-txt">
    <p>Every dot of light stands where something happened, on the date it happened, as closely as we could place it. Dates follow the modern calendar, so Russia’s October Revolution is in November. The colour around a place shows which side won there last, as far as this telling goes. A massacre or a raid that took no ground sends out a ring and leaves the colour alone. It isn’t a front line, and there are no borders, because today’s would be wrong.</p>
    <p>We’ve included revolutions that broke a ruling class or an empire, or tried to, whoever led them. That takes in liberals, peasants and officers as well as Marxists. Several of them ended in massacres or dictatorship, and we say so. The numbers of dead are historians’ estimates, and they often disagree.</p>
    <p>There are {n} events here. If one of them is wrong, <a href="/about/">tell us</a> and we’ll fix it.</p></div></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>All of it in writing</h2></div><div class="rv-all">{every}</div></section>
</div>"""
    out = page('Revolutions · Atlas · TIA', f'{len(R)} revolutions from 1524 to 2008, each played out on its own map: where it began, how it spread, who fought it and what became of it.', '/atlas/revolutions/', body, css=ABOUT_CSS + CSS, script=False, active='Atlas', scripts=f'<script src="/assets/revolutions.js?v={_v("assets/revolutions.js")}" defer></script>\n')
    d = ROOT / 'atlas/revolutions'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8'); return len(R), n
