"""Atlas: the narrow places (/atlas/narrows/). Oil through the straits and canals, the biggest companies by country, and stoppages. Imported by build_archive.py.
Deliberately coarse: companies and recent strikes are placed by country, and there are no addresses, sites or facilities in the data."""
import html
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
esc = html.escape
EIA = ('US Energy Information Administration, World Oil Transit Chokepoints, 2026', 'https://www.eia.gov/international/content/analysis/special_topics/World_Oil_Transit_Chokepoints')
STEO = ('EIA, Short-Term Energy Outlook, energy security tables, 8 December 2026', 'https://www.eia.gov/outlooks/steo/report/energysecurity/article.php')
F500 = ('Fortune Global 500, 2026', 'https://fortune.com/ranking/global500/2026/explore/')
TIMES = ['2020', '2021', '2022', '2023', '2024', 'Spring 2025', 'Summer 2025', 'Autumn 2025', 'Winter 2026', 'Spring 2026', 'Summer 2026']
QUART = ['the year'] * 5 + ['April to June', 'July to September', 'October to December', 'January to March', 'April to June', 'July to September']
SUPPLY = [94.1, 95.8, 100.6, 102.6, 103.3, 107.9, 108.4, 103.5, 96.2, 101.8, 105.1]
# id, name, where to look, oil in million barrels a day at each time, the sea lane (rough), 1 one way or 0 both ways, and [heading, text] with sources
ROUTES = [
    ('hormuz', 'Strait of Hormuz', [56.5, 26.5], [19.2, 19.7, 21.9, 21.8, 20.7, 21.1, 21.4, 21.6, 15.0, 5.1, 9.1], [[48.9, 29.4], [51.5, 27.4], [54, 25.9], [56.4, 26.5], [57.4, 25.2], [60, 23.4], [64, 20.5], [68, 16.5]], 1,
     [('Who controls it', 'Iran on one side, Oman on the other. It’s the only way out of the Gulf by sea.'),
      ('When it closed', 'War with Iran began at the end of February 2026. Tankers stopped crossing, and on 2 March Qatar shut down the biggest gas export plant in the world. By spring the oil getting through had fallen to about a quarter of what it was. The EIA warns that ship tracking here has been unreliable since the war began, so the 2026 figures may change.'),
      ('When workers stopped it', 'In the autumn of 1978 Iran’s oil workers went on strike against the Shah. Output fell from 5.8 million barrels a day to 1.1 million in November. They ran their own strike committees, and he was gone by the middle of January.')],
     [EIA, STEO, ('Oxford Institute for Energy Studies, The Iran War and Disruption to LNG, March 2026', 'https://oxfordenergy.org/wpcms/wp-content/uploads/2026/03/Comment-The-Iran-War-and-Disruption-to-LNG-.pdf'), ('Resources for the Future, OPEC and the World Oil Market', 'https://www.resources.org/archives/opec-and-the-world-oil-market/'), ('Peyman Jafari, Reasons to Revolt: Iranian Oil Workers in the 1970s, 2013', 'https://dare.uva.nl/id/fa29f460-08e1-4288-ba6d-dd09628ccee0')]),
    ('malacca', 'Strait of Malacca', [101, 3], [22.8, 22.1, 23.0, 24.0, 22.5, 23.9, 23.5, 25.0, 21.4, 16.7, 19.4], [[84, 6], [90, 6], [95.3, 6], [98.5, 4.4], [101.2, 2.6], [103.7, 1.2], [105.5, 3.5], [108.5, 8], [111.5, 13]], 1,
     [('Who controls it', 'Malaysia, Singapore and Indonesia share its shores. More oil goes through here than anywhere else on this map.'),
      ('What 2026 did to it', 'Much of the oil that passes Malacca starts out in the Gulf. When Hormuz shut, traffic here dropped by a third as well, a few thousand kilometres from the war.')],
     [EIA, STEO]),
    ('suez', 'Suez Canal', [32.5, 30], [5.4, 5.2, 7.3, 8.8, 4.8, 5.1, 5.6, 5.9, 5.7, 5.8, 7.1], [[22, 34.4], [27, 33], [31.5, 31.8], [32.4, 30.4], [33, 28.6], [35, 25.5], [37.4, 21.5]], 0,
     [('Who controls it', 'Egypt, through a state authority. A private company owned mostly by French and British shareholders ran it until 26 July 1956, when Nasser announced that Egypt was taking it over.'),
      ('When it closed', 'Britain, France and Israel invaded to get it back, and the canal was shut into the spring of 1957. It closed again in the war of June 1967 and stayed closed for eight years, with fifteen cargo ships stuck inside. In March 2021 one ship, the Ever Given, ran aground and blocked it for six days.'),
      ('Since then', 'Attacks on ships in the Red Sea from November 2023 cut the oil passing through by nearly half. The figure includes the pipeline that runs beside the canal.')],
     [EIA, STEO, ('Royal Australian Navy, The Suez Canal: Its History and Significance, 2021', 'https://seapower.navy.gov.au/node/6985'), ('Atlantic Council, A Lifeline Under Threat', 'https://www.atlanticcouncil.org/in-depth-research-reports/issue-brief/a-lifeline-under-threat-why-the-suez-canals-security-matters-for-the-world/')]),
    ('mandeb', 'Bab el-Mandeb', [43.4, 12.6], [5.7, 6.0, 8.0, 9.3, 4.1, 4.5, 4.7, 5.4, 5.6, 8.1, 6.3], [[38.8, 18.6], [41, 15.4], [43.2, 12.8], [45, 12], [49, 12.6], [53, 13.6]], 0,
     [('Who controls it', 'Yemen on one shore, Djibouti and Eritrea on the other. Its name means the Gate of Tears.'),
      ('When it nearly closed', 'The Houthi movement in Yemen began attacking ships in November 2023, saying it was for Gaza. Oil through the strait fell by more than half the next year as tankers went round Africa.')],
     [EIA, STEO]),
    ('panama', 'Panama Canal', [-79.7, 9.1], [1.7, 1.8, 2.2, 2.2, 2.0, 2.5, 2.8, 2.8, 2.9, 3.2, 3.0], [[-86, 21.5], [-84, 18], [-81, 12.5], [-79.8, 9.4], [-79.5, 8.6], [-80.5, 6.6], [-84, 6]], 0,
     [('Who controls it', 'Panama, since noon on 31 December 1999. Before that the United States ran it and the strip of land around it.'),
      ('Who built it', 'About 56,000 people worked on the American canal between 1904 and 1913, and roughly 5,600 were reported dead of disease and accidents. Most came from the Caribbean. White Americans were paid in gold and everyone else in silver.'),
      ('How it was won back', 'In January 1964 students tried to fly Panama’s flag inside the Canal Zone. More than twenty Panamanians were killed in the days that followed, and Panama broke off relations with Washington. The treaty that gave the canal back was signed thirteen years later.')],
     [EIA, STEO, ('History.com, Panama Canal', 'https://www.history.com/topics/latin-america/panama-canal'), ('The Conversation, Four things you should know about the Panama Canal’s turbulent past', 'https://theconversation.com/four-things-you-should-know-about-the-panama-canals-turbulent-past-61729')]),
    ('turkish', 'Turkish Straits', [28, 40.6], [3.2, 3.3, 3.2, 3.5, 3.6, 3.7, 3.7, 3.7, 3.3, 4.1, 3.4], [[36, 43.9], [32, 42.8], [29.2, 41.3], [28.2, 40.7], [26.3, 40.1], [25.2, 38.6], [24.4, 36.4]], 1,
     [('Who controls it', 'Turkey holds both shores of the Bosphorus and the Dardanelles. The Montreux Convention of 1936 keeps them open to trade and lets Turkey limit warships.'),
      ('What goes through', 'Oil from Russia, Kazakhstan and Azerbaijan, through the middle of a city of more than fifteen million people. Turkey doesn’t allow gas tankers through the Bosphorus because of the danger.')],
     [EIA, STEO]),
    ('danish', 'Danish Straits', [11.5, 55.6], [3.1, 3.1, 4.2, 5.0, 4.9, 4.8, 5.0, 5.0, 4.9, 4.7, 4.5], [[27, 59.8], [22, 58.8], [18.5, 56.2], [13.5, 54.8], [11, 55.4], [11, 57.3], [8.5, 57.9], [4, 57]], 1,
     [('Who controls it', 'Denmark and Sweden. The Danish crown charged ships for passing from the 1420s until 1857, when the other powers paid to end the toll.'),
      ('What goes through', 'Mostly Russian oil. After 2022 it kept coming, but a lot more of it now goes to Asia.'),
      ('When sailors refused', 'Just south of here, at Kiel, sailors ordered out for a last battle in the autumn of 1918 put out the fires in the ships’ boilers. Within days the revolution had reached Berlin.')],
     [EIA, STEO], ('The German revolution, day by day', '/uprisings/german-revolution-1918/')),
    ('cape', 'Cape of Good Hope', [18.5, -35], [7.9, 7.2, 6.1, 6.2, 9.3, 9.4, 9.1, 10.0, 8.3, 9.5, 8.7], [[42, -21], [38, -29], [30, -34.5], [18.5, -36.5], [10, -30], [3, -20], [-4, -8]], 0,
     [('Who controls it', 'Nobody. It’s open sea, and it’s the long way round when the Red Sea is too dangerous.'),
      ('Why it matters', 'When ships stopped using the Red Sea in 2024, oil going round the Cape jumped by half. A narrow place that closes makes every trip longer and dearer.')],
     [EIA, STEO]),
]
# country, where its dots are drawn (the middle of the country), companies in the Global 500
LANDS = [('us', 'United States', [-98, 39], 141), ('cn', 'China, with Hong Kong and Taiwan', [105, 35], 122), ('jp', 'Japan', [138, 37], 40), ('de', 'Germany', [11, 52], 28), ('fr', 'France', [0.5, 46], 24), ('gb', 'Britain', [-2.5, 54.5], 21),
         ('ca', 'Canada', [-106, 56], 14), ('kr', 'South Korea', [127.8, 36], 13), ('ch', 'Switzerland', [8.6, 45.9], 12), ('in', 'India', [79, 22], 10), ('sa', 'Saudi Arabia', [45, 24], 0)]
SEC = lambda t, u: (t, u)
TOP = [('Amazon', 'us', 716.9, 'Jeff Bezos held 8.8% in early 2026 and is still the biggest shareholder. BlackRock has 6.8%.', SEC('Yahoo Finance, Who owns Amazon?, 2026', 'https://finance.yahoo.com/markets/stocks/articles/owns-amazon-top-executives-institutional-145000295.html')),
       ('Walmart', 'us', 713.2, 'One family, the Waltons, holds 44% through a company of its own. No outside shareholder has as much as 5%.', SEC('Walmart, 2026 proxy statement', 'https://stock.walmart.com/2026-proxy-statement')),
       ('State Grid', 'cn', 555.4, 'Owned by the Chinese state.', None), ('UnitedHealth Group', 'us', 447.6, '', None),
       ('Saudi Aramco', 'sa', 445.5, 'The Saudi government holds 81.5% itself, and its wealth fund holds most of the rest. The public has 2.5%.', SEC('Saudi Aramco, Annual Report 2025', 'https://www.aramco.com/-/media/publications/corporate-reports/reports-and-presentations/2025/fy/sections/ara-2025-governance-english.pdf')),
       ('Apple', 'us', 416.2, '', None), ('McKesson', 'us', 403.4, '', None),
       ('Alphabet, which owns Google', 'us', 402.8, 'Two founders, Larry Page and Sergey Brin, have more than half of the votes with far less than half of the shares, because theirs count ten times over.', SEC('SEC filings, read by sec-api.io, December 2026', 'https://sec-api.io/insights/who-holds-alphabet-inc-googl-top-13f-holders-at-q3-2026-vanguard-8-1-founders-52-8-of-votes-sec-filing-analysis')),
       ('CVS Health', 'us', 402.1, '', None), ('China National Petroleum', 'cn', 401.9, 'Owned by the Chinese state.', None)]
# stoppages already in the atlas, by id, and recent ones placed by country
OLD = ['e-1842-the-plug-plot-general-strike', 'e-1877-the-great-railroad-strike', 'e-1889-the-london-dock-strike', 'e-1905-the-revolution-of-1905', 'e-1917-the-february-revolution', 'e-1917-the-s-o-paulo-general-strike', 'e-1919-the-seattle-general-strike',
       'e-1920-the-factory-occupations', 'e-1925-the-canton-hong-kong-strike', 'e-1928-the-bombay-textile-strike', 'e-1968-may-68', 'e-1973-the-durban-strikes', 'e-1980-the-gda-sk-shipyard-strike', 'e-2001-the-argentinazo', 'e-2008-the-mahalla-strike']
NEW = [('iran-1978', 1978, 'The Iranian oil strikes', 'Iran', [53.5, 32.5], 'Oil workers struck against the Shah and cut the country’s output from 5.8 million barrels a day to 1.1 million in November 1978. It’s one of the few times a single strike has moved the price of oil everywhere.', ('Resources for the Future, OPEC and the World Oil Market', 'https://www.resources.org/archives/opec-and-the-world-oil-market/')),
       ('chile-2017', 2017, 'The Escondida strike', 'Chile', [-69.8, -25], 'Miners at the biggest copper mine in the world stayed out for 44 days. The company lost 214,000 tonnes of copper.', ('Industrial Info Resources, October 2026', 'https://www.industrialinfo.com/news/article/bhp-union-avert-strike-at-chiles-escondida-copper-mine--363833')),
       ('china-2022', 2022, 'The iPhone factory protests', 'China', [111, 31], 'Workers at the factory that assembles most of the world’s iPhones marched out over unpaid bonuses and Covid rules, and fought with guards and police. Apple warned that phones would be late.', ('Fortune, 23 November 2022', 'https://fortune.com/2022/11/23/apple-stock-iphone-city-riots-analysts-see-body-blow/')),
       ('us-2024', 2024, 'The American dock strike', 'United States', [-77, 33], 'About 45,000 dockers shut 36 ports from Maine to Texas. After three days the employers offered 62% more over six years.', ('NPR, 3 October 2024', 'https://www.npr.org/2024/10/03/nx-s1-5139450/dockworkers-port-strike-deal')),
       ('korea-2026', 2026, 'The Samsung walkout', 'South Korea', [129, 34.6], 'Around 40,000 workers left their shifts for a rally in April. The union says that one night cost 58% of contract chip output and 18% of memory chips. In May, hours before an 18-day strike, the company agreed to a pay deal.', ('Reuters, 24 April 2026', 'https://www.thestar.com.my/tech/tech-news/2026/04/24/samsung039s-chip-output-dropped-amid-workers039-rally-union-says'))]

CSS = """
.nr { scroll-margin-top: 110px; display: grid; grid-template-columns: minmax(0, 1fr) 392px; gap: 0 34px; align-items: start; }
.nr-stage { position: relative; height: min(66vh, 760px); min-height: 440px; margin-left: calc(var(--pad, 24px) * -1); }
.nr-stage canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; cursor: grab; touch-action: pan-y; } .nr-stage canvas.on { cursor: grabbing; } .nr-stage canvas.hot { cursor: pointer; }
.nr-zoom { position: absolute; right: 0; top: 8px; display: grid; gap: 6px; } .nr-zoom button { width: 44px; height: 44px; font-size: 22px !important; line-height: 1; }
.nr button { font: 400 16px/1.2 var(--mono); color: #F1E7D2; background: #0D1012; border: 1px solid rgba(241,231,210,.42); cursor: pointer; }
.nr-lay { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 14px; } .nr-lay button { min-height: 44px; padding: 8px 14px; display: flex; align-items: center; gap: 10px; }
.nr-lay i { width: 12px; height: 12px; background: var(--c); } .nr-lay .r { border-radius: 50% !important; background: none; border: 3px solid var(--c); } .nr-lay [aria-pressed="false"] { opacity: .5; text-decoration: line-through; }
.nr-time { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; gap: 14px; align-items: center; margin-top: 12px; } .nr-time button { min-height: 44px; min-width: 88px; } .nr-time input { width: 100%; height: 44px; accent-color: #F0232B; } .nr-time output { min-width: 8.2em; font: 400 20px/1.1 var(--mono); color: #F1E7D2; text-align: right; }
.nr-side { min-height: 440px; } .nr-side h2 { margin: 0 0 6px !important; font-size: clamp(26px, 2.5vw, 38px) !important; line-height: 1.05 !important; color: #F1E7D2 !important; } .nr-side h3 { margin: 20px 0 5px; font: 400 17px/1.3 var(--mono); color: #FF5A55; } .nr-side p { margin: 0 0 10px; font-size: 16.5px; line-height: 1.55; color: #DCD2BF; }
.nr-side .big { margin: 14px 0 0; font: 400 clamp(38px, 3.6vw, 54px)/1 var(--mono); color: #FF5A55; } .nr-side .un { margin: 6px 0 0; color: #F1E7D2; }
.nr-bars { display: flex; align-items: flex-end; gap: 4px; height: 92px; margin: 18px 0 4px; } .nr-bars i { flex: 1; background: rgba(240,35,43,.42); min-height: 2px; } .nr-bars i.now { background: #FF5A55; } .nr-ax { display: flex; justify-content: space-between; font: 400 14px/1.3 var(--mono); color: #B9B09E; }
.nr-src { margin: 22px 0 0; padding: 12px 0 0; border-top: 1px solid rgba(241,231,210,.28); list-style: none; } .nr-src li { margin: 0 0 6px; font-size: 14px; line-height: 1.4; color: #B9B09E; } .nr-src a, .nr-side a { color: #F1E7D2; text-decoration: underline; text-underline-offset: 3px; }
.nr-co { margin: 12px 0 0; padding: 0; list-style: none; } .nr-co li { padding: 11px 0; border-top: 1px solid rgba(241,231,210,.24); color: #DCD2BF; font-size: 16px; line-height: 1.5; } .nr-co b { display: flex; justify-content: space-between; gap: 12px; font-weight: 400; color: #F1E7D2; font-size: 18px; } .nr-co small { font-size: 14px; }
.nr-find { grid-column: 1 / -1; margin-top: 34px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 26px 40px; align-items: start; } .nr-find > div { align-content: start; } .nr-find h3 { margin: 0 0 8px; font: 400 18px/1.2 var(--mono); color: #F1E7D2; } .nr-find div { display: grid; } .nr-find button { text-align: left; border: 0 !important; border-top: 1px solid rgba(241,231,210,.26) !important; background: none !important; min-height: 44px; padding: 10px 0; display: flex; justify-content: space-between; gap: 14px; } .nr-find button span { color: #B9B09E; white-space: nowrap; } .nr-find button:hover, .nr-find button[aria-current="true"] { color: #FF5A55 !important; }
.nr-txt { max-width: 74ch; } .nr-txt p, .nr-txt li { font-size: 17px; line-height: 1.6; } .nr-tab { overflow-x: auto; } .nr-tab table { border-collapse: collapse; font: 400 15px/1.3 var(--mono); min-width: 900px; width: 100%; } .nr-tab th, .nr-tab td { padding: 9px 10px 9px 0; border-top: 1px solid rgba(241,231,210,.24); text-align: right; font-weight: 400; } .nr-tab th:first-child { text-align: left; }
@media (max-width: 1000px) { .nr { grid-template-columns: minmax(0, 1fr); } .nr-stage { height: 104vw; min-height: 330px; max-height: 66vh; margin-right: calc(var(--pad, 24px) * -1); } .nr-zoom { right: 12px; } .nr-side { min-height: 0; margin-top: 26px; } .nr-find { grid-template-columns: minmax(0, 1fr); } .nr-time { gap: 10px; } .nr-time output { min-width: 0; font-size: 16px; } }
"""


def build(page, dm, ABOUT_CSS, _v):
    atlas = {x['id']: x for x in json.loads((ROOT / 'archive/atlas.json').read_text(encoding='utf-8'))}
    stops = [dict(id=i, y=atlas[i]['y'], n=atlas[i]['t'], p=atlas[i]['p'], c=[atlas[i]['lon'], atlas[i]['lat']], t=atlas[i]['d'], s=['The atlas', '/atlas/']) for i in OLD]
    stops += [dict(id=i, y=y, n=n, p=p, c=c, t=t, s=list(s)) for i, y, n, p, c, t, s in NEW]
    stops.sort(key=lambda x: x['y'])
    routes = [dict(id=r[0], n=r[1], c=r[2], v=r[3], path=r[4], one=r[5], t=[list(x) for x in r[6]], s=[list(x) for x in r[7]], more=list(r[8]) if len(r) > 8 else None) for r in ROUTES]
    assert all(len(r['v']) == len(TIMES) == len(SUPPLY) for r in routes)
    lands = [dict(id=a, n=b, c=c, k=k, top=[dict(n=x[0], r=x[2], o=x[3], s=list(x[4]) if x[4] else None) for x in TOP if x[1] == a]) for a, b, c, k in LANDS]
    data = json.dumps(dict(times=TIMES, quart=QUART, supply=SUPPLY, routes=routes, lands=lands, stops=stops, f500=list(F500)), ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    src = lambda ss: '<ul class="nr-src">' + ''.join(f'<li><a href="{esc(u)}">{esc(t)}</a></li>' for t, u in ss) + '</ul>'
    table = '<tr><th>Million barrels a day</th>' + ''.join(f'<th scope="col">{t}</th>' for t in TIMES) + '</tr>' + ''.join(f'<tr><th scope="row">{r["n"]}</th>' + ''.join(f'<td>{v:.1f}</td>' for v in r['v']) + '</tr>' for r in routes)
    total = sum(k for *_, k in LANDS)
    btn = lambda k, i, a, b: f'<button type="button" data-go="{k}:{i}">{esc(a)}<span>{esc(str(b))}</span></button>'
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick" style="color: #F2C14E">{dm('#F2C14E')}Atlas · Narrow places{dm('#F2C14E')}</p>
    <h1 class="dk-h1">The narrow places</h1>
    <p class="dk-lede">Most of the oil that moves by sea has to squeeze through a few straits and canals. This shows how much gets through each one, who controls them and what happened when they shut. It also shows where the biggest companies are based, and some of the times workers stopped the whole thing.</p>
  </section>
  <section class="dk-sec ab-wrap">
    <div class="nr" id="nr">
      <div>
        <div class="nr-lay" role="group" aria-label="What to show"><button type="button" data-lay="r" aria-pressed="true"><i style="--c: #F0232B"></i>Oil</button><button type="button" data-lay="l" aria-pressed="true"><i style="--c: #F1E7D2"></i>Companies</button><button type="button" data-lay="s" aria-pressed="true"><i class="r" style="--c: #FF9A2E"></i>Strikes</button></div>
        <div class="nr-stage"><canvas id="nr-cv" role="img" aria-label="A globe you can turn. Everything on it is also in the lists below."></canvas><div class="nr-zoom"><button type="button" data-zoom="1" aria-label="Closer">+</button><button type="button" data-zoom="-1" aria-label="Further away">−</button></div></div>
        <div class="nr-time"><button type="button" id="nr-play" aria-pressed="false">Play</button><input type="range" id="nr-t" min="0" max="{len(TIMES) - 1}" value="{len(TIMES) - 1}" step="1" aria-label="Time"><output id="nr-o" for="nr-t">{TIMES[-1]}</output></div>
      </div>
      <div class="nr-side" id="nr-side" aria-live="polite"></div>
      <div class="nr-find"><div><h3>Straits and canals</h3>{''.join(btn('r', r['id'], r['n'], '') for r in routes)}</div><div><h3>Companies in the Global 500</h3>{''.join(btn('l', l['id'], l['n'], l['k'] or 'Aramco') for l in lands)}</div><div><h3>When workers stopped</h3>{''.join(btn('s', s['id'], s['n'], s['y']) for s in stops)}</div></div>
    </div>
    <script type="application/json" id="nr-data">{data}</script>
  </section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>How to read it</h2></div><div class="nr-txt">
    <p>Every red dot is 25,000 barrels of oil a day, so when a strait empties you can see it. Every pale dot is one company in Fortune’s list of the 500 biggest in the world. The {len(LANDS) - 1} countries drawn have {total} of the 500 between them, and the other {500 - total} are spread over 26 more. Orange rings are strikes, occupations and walkouts.</p>
    <p>The same barrel can pass two or three of these places on one trip, so don’t add them up. The sea lanes are drawn roughly. Companies and recent strikes are placed by country, and there are no addresses or sites here.</p>
    <p>Owners are given where we’ve checked them. For the five hundred biggest American companies, see <a href="/spectre/capital/">the map of capital</a>. For what one stopped industry does to all the others, see <a href="/spectre/chokepoints/">chokepoints</a>. The same straits are modelled in 3D, with ports, plants, mines and headquarters, on <a href="/atlas/infrastructure/">the infrastructure map</a>.</p></div></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>The figures</h2></div><div class="nr-tab" tabindex="0" role="region" aria-label="Oil through each strait and canal"><table>{table}</table></div><div class="nr-txt">{src([EIA, STEO, F500])}</div></section>
</div>"""
    out = page('The narrow places · Atlas · TIA', 'How much oil gets through Hormuz, Malacca, Suez, Panama and the other straits, who controls them, where the biggest companies are based, and when workers stopped them.',
               '/atlas/narrows/', body, css=ABOUT_CSS + CSS, script=False, active='Atlas', scripts=f'<script src="/assets/narrows.js?v={_v("assets/narrows.js")}" defer></script>\n')
    d = ROOT / 'atlas/narrows'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')
