"""Atlas: infrastructure in 3D (/atlas/infrastructure/). A globe with straits, ports, dams, plants, mines, links and headquarters, each with a model you can turn. Imported by build_archive.py.
Kept coarse on purpose, like the narrow places: everything is placed by city or region, and the models are sketches of the kind of place, with no site plans, access, security or addresses.
Straits and their figures come from narrows_page.py, headquarters from infra_hq.py, coastlines from assets/infra/straits.json (tools/infra_straits.py). Thumbnails: tools/infra_thumbs.py."""
import html
import json
from pathlib import Path
import narrows_page as NP
from infra_hq import HQ
ROOT = Path(__file__).resolve().parents[1]
esc = html.escape
KINDS = [('s', 'Straits and canals', '#FF3038'), ('p', 'Ports', '#6FB7D6'), ('e', 'Energy', '#F2C14E'), ('m', 'Making', '#B48CFF'), ('g', 'Mines', '#FF9A2E'), ('l', 'Links and money', '#34CFB0'), ('h', 'Headquarters', '#F1E7D2')]
W = 'https://en.wikipedia.org/wiki/'
# kind, id, name, place, [lon, lat] to the nearest town or so, figure, what it counts, [heading, text], sources
SITES = [
    ('p', 'yangshan', 'Port of Shanghai', 'Yangshan, China', [122, 30.6], '55.1 million', 'containers in 2025, counted as twenty-foot boxes',
     [('What it does', 'It has been the busiest container port in the world for sixteen years running. More than half of the boxes go through Yangshan, a terminal built on islands out at sea and joined to the mainland by a bridge.'),
      ('Who works there', 'In the newest part, hardly anyone. The cranes are run by remote control and the trucks have no drivers.')],
     [('The Maritime Executive, 13 January 2026', 'https://www.maritime-executive.com/article/shanghai-exceeds-55-million-teu-in-container-throughput-for-2025'), ('Shanghai government, 7 January 2026', 'https://english.shanghai.gov.cn/en-Latest-WhatsNew/20260107/981624ec9df14b6a9810893afcf1cad8.html'), ('Pudong government, 31 October 2025', 'https://english.pudong.gov.cn/chinashftz/2025-10/31/c_1137963.htm')]),
    ('p', 'tuas', 'Port of Singapore', 'Tuas, Singapore', [103.6, 1.3], '44.7 million', 'containers in 2025, counted as twenty-foot boxes',
     [('What it does', 'Second only to Shanghai. Most of what lands here is on its way somewhere else and leaves again on another ship.'),
      ('What is being built', 'The whole port is moving to one automated terminal at Tuas. It opened in 2022 and is due to be finished in the 2040s, with room for 65 million boxes a year.')],
     [('Asia News Network, 14 January 2026', 'https://asianews.network/?p=250951'), ('Splash247, Tuas Port passes 25m teu, 2026', 'https://splash247.com/tuas-port-passes-25m-teu-as-berth-expansion-gathers-pace/')]),
    ('p', 'rotterdam', 'Port of Rotterdam', 'Rotterdam, Netherlands', [4.3, 51.9], '428 million', 'tonnes of cargo in 2025',
     [('What it does', 'About three in ten of all the containers in north-west Europe pass through here, along with 101 million tonnes of crude oil a year.'),
      ('When workers stopped it', 'In October 2025 the lashers, who fasten the containers to the ships, went on strike. With two storms in the same month, the container terminals came almost to a standstill.')],
     [('Port of Rotterdam, 26 February 2026', 'https://www.portofrotterdam.com/en/node/5524'), ('Port of Rotterdam, the 2025 container year', 'https://www.portofrotterdam.com/en/news-and-press-releases/between-growth-and-pressure-rotterdams-2025-container-year-under-review')]),
    ('p', 'porthedland', 'Port Hedland', 'Western Australia', [118.6, -20.3], '580 million', 'tonnes in the year to June 2026',
     [('What it does', 'Iron ore comes here by train from the mines of the Pilbara and leaves by ship. Together with its neighbours along the coast it’s the biggest bulk export port in the world, and nearly all of it is iron ore.')],
     [('Port Technology, July 2026', 'https://www.porttechnology.org/news/global-trade/pilbara-ports-surpasses-800-million-tonnes-for-the-first-time/'), ('Daily Cargo News, 29 July 2026', 'https://www.thedcn.com.au/news/pilbara-ports-sets-world-record')]),
    ('e', 'threegorges', 'Three Gorges Dam', 'Yichang, China', [111, 30.8], '22.5 GW', 'of electric power at full output, the most of any power station',
     [('Who controls it', 'The Chinese state, through a listed company, China Yangtze Power.'),
      ('What it cost', 'About 1.3 million people were moved to make way for the reservoir. The wall is 2,335 metres long and 181 metres high.')],
     [('US Geological Survey', 'https://usgs.gov/special-topics/water-science-school/science/three-gorges-dam-worlds-largest-hydroelectric-plant'), ('Wikipedia, Three Gorges Dam', W + 'Three_Gorges_Dam')]),
    ('e', 'itaipu', 'Itaipu Dam', 'Brazil and Paraguay', [-54.6, -25.4], '14 GW', 'from twenty turbines',
     [('Who controls it', 'The two governments own it together, under a treaty signed in 1973, when both countries were dictatorships.'),
      ('Who gets the power', 'Brazil took 92% of everything it made up to 2020. Paraguay took the rest.'),
      ('What it cost', 'Ten thousand families lost their homes to the reservoir.')],
     [('Engineering and Technology History Wiki', 'https://ethw.org/Milestones:Itaipu_Hydroelectric_Power_Plant%2C_1975-1984'), ('Wikipedia, Itaipu Dam', W + 'Itaipu_Dam')]),
    ('e', 'raslaffan', 'Ras Laffan', 'Qatar', [51.5, 25.9], '77 million', 'tonnes of liquid gas a year, before the war',
     [('What it does', 'It’s the biggest gas export plant in the world. Everything it sells leaves by ship through the Strait of Hormuz.'),
      ('When it stopped', 'It was hit during the war with Iran and shut on 2 March 2026. By the middle of December most of it was running again. The damaged part, about a sixth of the whole, isn’t expected back before 2029.')],
     [('Yahoo Finance, 15 December 2026', 'https://finance.yahoo.com/energy/articles/satellite-data-suggest-11-qatars-165213405.html'), ('Egypt Oil & Gas, 16 December 2026', 'https://egyptoil-gas.com/news/qatar-restarts-most-operational-lng-trains-at-ras-laffan-amid-rising-shipments/'), ('The National, 5 December 2026', 'https://www.thenationalnews.com/business/energy/2026/12/05/qatarenergys-damaged-facilities-to-be-back-online-ahead-of-schedule-energy-minister-says/')]),
    ('e', 'jamnagar', 'Jamnagar refinery', 'Gujarat, India', [70, 22.4], '1.4 million', 'barrels of oil a day',
     [('What it does', 'It’s the biggest oil refinery on one site anywhere, built in two halves in 1999 and 2008. Much of what it makes is sold abroad.'),
      ('Who controls it', 'Reliance Industries, the company run by Mukesh Ambani.')],
     [('Business Today, 21 October 2026', 'https://www.businesstoday.in/latest/economy/story/rubio-visits-jamnagar-what-makes-reliances-oil-refining-complex-the-worlds-largest-562781-2026-10-21'), ('Dawn, The world’s biggest refinery', 'https://www.dawn.com/news/214434')]),
    ('e', 'bhadla', 'Bhadla Solar Park', 'Rajasthan, India', [71.9, 27.5], '2.2 GW', 'from about ten million panels',
     [('What it does', 'It covers 56 square kilometres of the Thar desert. For a while it was the biggest solar park in the world.'),
      ('Who works there', 'Robots clean the dust off many of the panels, which saves water and needs fewer people.')],
     [('Wikipedia, Bhadla Solar Park', W + 'Bhadla_Solar_Park'), ('SolarSquare, Bhadla Solar Park', 'https://www.solarsquare.in/blog/bhadla-solar-park/')]),
    ('e', 'hornsea', 'Hornsea 2 wind farm', 'North Sea, off Yorkshire', [1.7, 53.9], '1.3 GW', 'from 165 turbines',
     [('What it does', 'It stands 89 kilometres out at sea and covers more than half the area of New York City. When it opened in August 2022 it was the biggest offshore wind farm in the world.'),
      ('Who controls it', 'Ørsted, a Danish energy company, runs it.')],
     [('CNBC, 1 September 2022', 'https://www.cnbc.com/amp/2022/09/01/huge-offshore-wind-farm-hornsea-2-is-fully-operational-orsted-says.html'), ('Pacific Northwest National Laboratory', 'https://tethys.pnnl.gov/wind-project-sites/hornsea-2-offshore-wind-farm')]),
    ('m', 'tsmc', 'TSMC', 'Hsinchu, Taiwan', [121, 24.8], '17 million', 'wafers a year, the most it could make in 2025',
     [('What it does', 'It makes chips designed by other companies: 534 of them in 2025. All six of its biggest plants are in Taiwan.'),
      ('Why it matters', 'Phones, cars and data centres everywhere wait on what comes out of one island.')],
     [('TSMC, About TSMC', 'https://www.tsmc.com/english/aboutTSMC/index.htm')]),
    ('m', 'asml', 'ASML', 'Veldhoven, Netherlands', [5.4, 51.4], '1', 'company in the world makes the machines for the most advanced chips',
     [('What it does', 'The machines print circuits with extreme ultraviolet light. The newest cost about 400 million dollars each. TSMC, Samsung and Intel all buy them.'),
      ('The model', 'The machine on the lawn is drawn at three times its size.')],
     [('CNBC on High NA, May 2025', 'https://www.nbcwashington.com/news/business/money-report/exclusive-look-at-the-making-of-high-na-asmls-new-400-million-chipmaking-colossus/3919541/?amp=1'), ('Reuters, 14 September 2026', 'https://www.ksl.com/article/51623584/analysis-asml-extends-chipmaking-dominance-as-customers-embrace-high-na')]),
    ('m', 'zhengzhou', 'The iPhone factory', 'Zhengzhou, China', [113.7, 34.7], 'Most', 'of the world’s iPhones are put together here',
     [('Who controls it', 'Foxconn, a Taiwanese company that builds for Apple.'),
      ('When workers stopped it', 'In November 2022 they marched out over unpaid bonuses and Covid rules, and fought with guards and police. Apple warned that phones would be late.')],
     [('Fortune, 23 November 2022', 'https://fortune.com/2022/11/23/apple-stock-iphone-city-riots-analysts-see-body-blow/')]),
    ('m', 'ulsan', 'Ulsan shipyard', 'Ulsan, South Korea', [129.4, 35.5], '50', 'big ships in a normal year, from ten docks',
     [('Who controls it', 'HD Hyundai Heavy Industries.'),
      ('What it costs', 'Six people had died at the company’s sites in 2026 by the start of September, four of them in this yard.'),
      ('When workers stopped it', 'They struck in 2025 and again from September 2026. In October the head of the union branch climbed a crane and stayed there. That summer about 200 migrant workers joined the union together.')],
     [('The Maritime Executive, September 2026', 'https://maritime-executive.com/article/partial-strikes-begin-at-hd-hyundai-s-ulsan-yard-as-contract-talks-stall'), ('Baird Maritime, October 2026', 'https://www.bairdmaritime.com/amp/story/shipbuilding/hyundai-heavy-industries-ulsan-strike'), ('The Korea Times, 16 July 2026', 'https://www.koreatimes.co.kr/southkorea/society/20260716/foreign-workers-flex-rare-collective-clout-at-hd-hyundai-over-unfair-contract'), ('ShipUniverse, October 2026', 'https://www.shipuniverse.com/?p=23747')]),
    ('g', 'escondida', 'Escondida', 'Atacama, Chile', [-69.1, -24.3], '1.26 million', 'tonnes of copper in the year to June 2026',
     [('What it does', 'It’s the biggest copper mine in the world. Each tonne of rock has less copper in it than the year before, so more has to be dug.'),
      ('Who controls it', 'BHP runs it and owns it together with Rio Tinto.'),
      ('When workers stopped it', 'In 2017 the miners stayed out for 44 days and the company lost 214,000 tonnes of copper.')],
     [('Mining.com, July 2026', 'https://www.mining.com/?p=1210616'), ('Industrial Info Resources, October 2026', 'https://www.industrialinfo.com/news/article/bhp-union-avert-strike-at-chiles-escondida-copper-mine--363833')]),
    ('g', 'kolwezi', 'Kolwezi', 'Lualaba, DR Congo', [25.5, -10.7], '73%', 'of the world’s cobalt was mined in Congo in 2025',
     [('What it does', 'Cobalt goes into the batteries of phones and cars. Kolwezi is a city built on top of it, where big companies and people digging by hand work the same ground.'),
      ('What it costs', 'Amnesty International has reported people being forced out of their homes so that the mines could grow.')],
     [('Rio Times, from US Geological Survey figures, 16 October 2026', 'https://www.riotimesonline.com/africa-critical-minerals-who-holds-what-2026/'), ('Mining.com on the Amnesty report', 'https://www.mining.com/cobalt-copper-mining-in-drc-fuelling-forced-evictions-report/'), ('Global Voices, 29 January 2026', 'https://globalvoices.org/2026/01/29/tensions-high-in-drc-the-global-cobalt-capital-between-artisanal-miners-and-industrial-mining-companies/')]),
    ('l', 'channeltunnel', 'Channel Tunnel', 'England and France', [1.5, 51], '38 km', 'under the sea, out of 50 in all',
     [('What it is', 'Two tunnels for trains and a smaller one between them for repairs and escape. It opened in May 1994, and no other tunnel runs so far under the sea.'),
      ('Who built it', 'About 13,000 people at the busiest time. Ten were killed, most of them in the first months.'),
      ('Who controls it', 'Getlink, a private company.')],
     [('Getlink', 'https://www.getlinkgroup.com/en/our-group/eurotunnel/eurotunnel-remarkable-for-30-years/'), ('Industry Europe', 'https://issuu.com/industryeurope/docs/v24-5/s/14537784'), ('LeShuttle, building the tunnel', 'https://eurotunnel.com/uk/build/the-channel-tunnel/')]),
    ('l', 'hzmb', 'Hong Kong–Zhuhai–Macau Bridge', 'Pearl River Delta, China', [113.8, 22.3], '55 km', 'of bridge, tunnel and road',
     [('What it is', 'The road dives into a tunnel 6.7 kilometres long between two artificial islands, so that ships can pass over it. It cost about 20 billion dollars and opened in 2018.'),
      ('Who built it', 'At least 18 workers died on it, officials said, and hundreds were injured.'),
      ('Who can use it', 'Private cars needed a special licence, and only 10,000 were on offer in Hong Kong when it opened.')],
     [('RNZ, 24 October 2018', 'https://www.rnz.co.nz/news/world/369308/world-s-longest-sea-crossing-hong-kong-zuhai-bridge-opens'), ('SBS, October 2018', 'https://www.sbs.com.au/news/yawn-cams-dolphins-and-political-connections-china-opens-world-s-longest-bridge')]),
    ('l', 'ashburn', 'Data Center Alley', 'Loudoun County, Virginia, US', [-77.5, 39], '245', 'data centres built or being built in one county',
     [('What it does', 'More computers are packed into this county than anywhere else on earth, in 58 million square feet of sheds. Another 114 have been approved.'),
      ('What people say', 'You’ll often read that 70% of the world’s internet traffic passes through here. The county’s own study couldn’t show that it’s true.')],
     [('Loudoun County, data centre dashboard', 'https://www.loudoun.gov/6439/Data-Centers-Data-Center-Dashboard'), ('Space Daily on the 70% claim', 'https://spacedaily.com/k-one-county-in-northern-virginia-holds-more-than-300-data-centres-and-is-routinely-said-to-carry-around-70-percent-of-the-worlds-internet-traffic-the-local-utility-now-has-more-requests-for-power-tha/')]),
    ('l', 'nyse', 'New York Stock Exchange', 'New York, US', [-74, 40.7], '$40 trillion', 'and more, the price of the companies listed here in March 2025',
     [('What it does', 'Shares in more than 2,000 companies are bought and sold here. Those companies employ about 43 million people.'),
      ('The building', 'George B. Post designed it, and it opened in 1903.')],
     [('InvestmentNews, New York Stock Exchange', 'https://www.investmentnews.com/companies/new-york-stock-exchange/263367?page=1'), ('NYSE, history', 'https://www.nyse.com/history-of-nyse?os=os')]),
]
CSS = """
.if { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0 34px; align-items: start; scroll-margin-top: 110px; }
.if .nr-lay { grid-column: 1 / -1; } .if .nr-stage { position: sticky; top: 90px; height: min(74vh, 780px); }
.if-mod { position: relative; height: min(50vh, 520px); min-height: 330px; background: radial-gradient(closest-side, rgba(241,231,210,.10), transparent); } .if-mod canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; cursor: grab; touch-action: pan-y; }
.if-mod img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; } .if-mod.on img { visibility: hidden; } .if-tag { position: absolute; left: 0; top: 0; pointer-events: none; font: 400 14px/1.2 var(--mono); color: #FFF6E4; background: rgba(4,6,7,.72); padding: 2px 6px; white-space: nowrap; }
.if-row { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 20px; } .if-row button { min-height: 44px; min-width: 44px; padding: 8px 14px; }
.if-dl { margin: 16px 0 0; } .if-dl div { display: flex; justify-content: space-between; gap: 16px; padding: 9px 0; border-top: 1px solid rgba(241,231,210,.24); font-size: 16px; } .if-dl dt { color: #B9B09E; } .if-dl dd { margin: 0; text-align: right; color: #F1E7D2; }
.if .nr-side .pl { margin: 0 0 4px; font: 400 15px/1.3 var(--mono); color: #B9B09E; }
.if-list { margin-top: 56px; } .if-list h3 { margin: 30px 0 12px; font: 400 20px/1.2 var(--mono); color: #F1E7D2; display: flex; align-items: center; gap: 10px; } .if-list h3 i { width: 12px; height: 12px; background: var(--c); }
.if-g { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 16px 14px; } .if-g a { display: block; color: #F1E7D2; font: 400 15px/1.3 var(--mono); } .if-g img { width: 100%; aspect-ratio: 1; height: auto; background: #0D1012; border: 1px solid rgba(241,231,210,.18); margin-bottom: 7px; } .if-g span { display: block; color: #B9B09E; font-size: 14px; } .if-g a:hover img, .if-g a[aria-current] img { border-color: #FF5A55; } .if-g a[aria-current] { color: #FF5A55; }
@media (max-width: 1000px) { .if { grid-template-columns: minmax(0, 1fr); } .if .nr-stage { position: relative; top: 0; height: 96vw; max-height: 56vh; } .if-mod { height: 80vw; min-height: 280px; max-height: 54vh; } .if-g { grid-template-columns: repeat(auto-fill, minmax(128px, 1fr)); } }
"""


def places():
    now, out = NP.TIMES[-1], []
    for r in NP.ROUTES:
        out.append(dict(k='s', id=r[0], n=r[1], p='', c=r[2], big=f'{r[3][-1]:.1f} million', un=f'barrels of oil a day, {now}', t=[list(x) for x in r[6]], s=[list(x) for x in r[7]], one=r[5]))
    for k, i, n, p, c, big, un, t, s in SITES:
        out.append(dict(k=k, id=i, n=n, p=p, c=c, big=big, un=un, t=[list(x) for x in t], s=[list(x) for x in s]))
    for i, co, b, city, country, c, h, f, y, arch, q, note in HQ:
        about = 'about ' if i in ('infosys', 'tata') else ''
        out.append(dict(k='h', id=i, n=co, b=b, p=city if city == country else f'{city}, {country}', c=c, big=f'{about}{h:g} m'.capitalize(), un='tall', t=[['', note]],
                        d=[['Floors', f], ['Finished', str(y) if y else 'Not checked'], ['Architect', arch if arch != 'Not confirmed' else 'Not checked'], ['Model', {'close': 'Close to the real shape', 'simplified': 'Simplified', 'representative': 'Only a rough idea'}[q]]], s=[]))
    assert len({x['id'] for x in out}) == len(out)
    return out


def build(page, dm, ABOUT_CSS, _v):
    P = places(); n = len(P)
    libs = [f'/assets/{f}?v={_v("assets/" + f)}' for f in ('vendor/three-r147.min.js', 'vendor/three-orbit-r147.js', 'infra/kit.js', 'infra/hq-americas.js', 'infra/hq-world.js', 'infra/sites.js')]
    data = json.dumps(dict(places=P, kinds=[list(k) for k in KINDS], libs=libs, straits=f'/assets/infra/straits.json?v={_v("assets/infra/straits.json")}'), ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    lay = ''.join(f'<button type="button" data-lay="{k}" aria-pressed="true"><i style="--c: {c}"></i>{t}</button>' for k, t, c in KINDS)
    card = lambda x: f'<a href="#{x["id"]}"><img src="/assets/infra/thumbs/{x["id"]}.webp" alt="" width="300" height="300" loading="lazy" decoding="async">{esc(x["n"])}<span>{esc(x.get("b") or x["p"] or x["big"] + " barrels a day")}</span></a>'
    lists = ''.join(f'<h3 style="--c: {c}"><i></i>{t}</h3><div class="if-g">' + ''.join(card(x) for x in P if x['k'] == k) + '</div>' for k, t, c in KINDS)
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick" style="color: #F2C14E">{dm('#F2C14E')}Atlas · Infrastructure{dm('#F2C14E')}</p>
    <h1 class="dk-h1">What the world economy runs on</h1>
    <p class="dk-lede">Straits, ports, dams, chip plants, mines and the offices they answer to. There are {n} places on the globe, each with a 3D model you can turn round. For many of them you can also read who controls them, what they cost the people who built them, and what happened when they stopped.</p>
  </section>
  <section class="dk-sec ab-wrap">
    <div class="nr if" id="if">
      <div class="nr-lay" role="group" aria-label="What to show">{lay}</div>
      <div class="nr-stage"><canvas id="if-cv" role="img" aria-label="A globe you can turn. Everything on it is also in the lists below."></canvas><div class="nr-zoom"><button type="button" data-zoom="1" aria-label="Closer">+</button><button type="button" data-zoom="-1" aria-label="Further away">−</button></div></div>
      <div class="nr-side"><div class="if-mod" id="if-mod"><img id="if-img" src="/assets/infra/thumbs/hormuz.webp" alt="" width="300" height="300"></div>
        <div class="if-row"><button type="button" id="if-prev">Previous</button><button type="button" id="if-next">Next</button><button type="button" id="if-in" aria-label="Bring the model closer">+</button><button type="button" id="if-out" aria-label="Move the model away">−</button><button type="button" id="if-night" aria-pressed="false">Night</button></div>
        <div id="if-txt" aria-live="polite"></div></div>
    </div>
    <div class="if-list">{lists}</div>
    <script type="application/json" id="if-data">{data}</script>
  </section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>How to read it</h2></div><div class="nr-txt">
    <p>This is a choice of places, not a ranking. The straits are cut from real coastlines, raised so you can see them, and the ship lanes and tankers on them are drawn roughly. The white bar is 100 kilometres.</p>
    <p>The ports, dams, plants and mines are sketches of the kind of place each one is, not plans of it. The 50 headquarters are shaped after the real buildings. Their heights, floors and dates are approximate and we haven’t checked every one yet.</p>
    <p>Everything is marked by town or region, and there are no addresses, layouts or security details here. For the oil in the straits year by year, see <a href="/atlas/narrows/">the narrow places</a>. For what the five hundred biggest American companies make, see <a href="/spectre/capital/">the map of capital</a>.</p>
    <p>Land and coastlines: Natural Earth, public domain. 3D drawing: three.js, MIT licence.</p></div></section>
</div>"""
    out = page('Infrastructure in 3D · Atlas · TIA', f'{n} places the world economy runs on, from the Strait of Hormuz to Shanghai’s port, the chip plants, the mines and the headquarters, each as a 3D model you can turn.',
               '/atlas/infrastructure/', body, css=ABOUT_CSS + NP.CSS + CSS, script=False, active='Atlas', scripts=f'<script src="/assets/infra.js?v={_v("assets/infra.js")}" defer></script>\n')
    d = ROOT / 'atlas/infrastructure'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')
